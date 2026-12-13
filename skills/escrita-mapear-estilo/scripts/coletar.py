#!/usr/bin/env python3
"""Coleta o que o PRÓPRIO advogado escreveu, anonimiza na hora e grava só a versão anonimizada.

Uso (rode com `python -I`):
  python -I coletar.py --fonte claude-code [--caminho DIR] [--projeto TRECHO] [--desde AAAA-MM-DD] --saida trabalho.jsonl
  python -I coletar.py --fonte claude-export --caminho conversations.json --saida trabalho.jsonl
  python -I coletar.py --fonte chatgpt-export --caminho conversations.json --saida trabalho.jsonl
  python -I coletar.py --fonte codex [--caminho DIR] --saida trabalho.jsonl
  python -I coletar.py --fonte arquivos --caminho PASTA_OU_ARQUIVO [--registro peca|email|parecer] --saida trabalho.jsonl
  Acrescente --resumo para só contar (não grava nada).

Regras de minimização (não mude sem rever a skill):
- Só mensagens do humano. Resposta de IA, saída de ferramenta, subagente e prompt automático ficam de fora.
- Tira bloco colado (<pasted_content>, citação com ">", bloco de código, lembrete de sistema), porque costuma ser
  texto de terceiro (decisão, petição da outra parte, e-mail do cliente).
- Mensagem que parece texto de juízo ou tribunal (ementa, acórdão, sentença, "Vistos") é descartada inteira.
- O texto é anonimizado ANTES de ir para o disco. O texto bruto nunca é gravado.
- Arquivo de saída é de trabalho: apague depois de gerar o perfil (`perfil.py limpar-trabalho`).
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import hashlib
import json
import os
import re
import sys
import zipfile
from pathlib import Path
from typing import Iterator
from xml.etree import ElementTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from estilo_comum import anonimizar, normalizar, palavras  # noqa: E402

MIN_PALAVRAS = 12
REGISTROS = ["peca", "peca-inicial", "peca-defesa", "peca-recurso", "parecer", "email", "conversa"]

_RE_TAGS_REMOVER = re.compile(
    r"<(system-reminder|pasted_content[^>]*|command-[a-z-]+|local-command-[a-z-]+|task-notification|ide_[a-z_]+|"
    r"untrusted-[a-z-]+|side-sessions-event|ci-monitor-event)[^>]*>.*?</\1\s*>",
    re.S | re.I,
)
_RE_TAG_SOLTA = re.compile(r"</?[a-z][a-z0-9_-]*(?:\s[^>]*)?>", re.I)
_RE_CODIGO = re.compile(r"```.*?```", re.S)
_RE_CITACAO = re.compile(r"(?m)^\s*>.*$")
_PREFIXOS_AUTOMATICOS = (
    "Background (from the session", "Task (from the session", "Caveat:", "This session is being continued",
    "[Request interrupted", "<", "Base directory for this skill", "Stored handoff",
)
_RE_TEXTO_DE_JUIZO = re.compile(
    r"\b(?:EMENTA|AC[ÓO]RD[ÃA]O|SENTEN[ÇC]A|DECIS[ÃA]O MONOCR[ÁA]TICA|ACORDAM|Vistos\b|[ÉE] o relat[óo]rio|"
    r"Decido\b|Julgo (?:procedente|improcedente|extint)|P\.\s?R\.\s?I\.)"
)


_RE_JURIDICO = re.compile(
    r"\b(?:pe[çc]a|peti[çc][ãa]o|inicial|contesta[çc][ãa]o|r[ée]plica|recurso|agravo|apela[çc][ãa]o|embargos|parecer|"
    r"cliente|prazo|juiz|ju[íi]za|ju[íi]zo|tribunal|vara|processo|a[çc][ãa]o|tutela|liminar|audi[êe]ncia|contrato|"
    r"senten[çc]a|ac[óo]rd[ãa]o|cl[áa]usula|art\.|artigo|lei|jurisprud[êe]ncia|s[úu]mula|autor[a]?|r[ée]u|r[ée]|"
    r"notifica[çc][ãa]o|procura[çc][ãa]o|honor[áa]rios|minuta|cita[çc][ãa]o|intima[çc][ãa]o|OAB|advog)",
    re.I,
)


def eh_juridico(texto: str) -> bool:
    return len(_RE_JURIDICO.findall(texto)) >= 2


def tirar_transcricoes(texto: str) -> str:
    """Numa peça, tira o que não é voz do autor: citação longa entre aspas, ementa e trecho de decisão transcrito."""
    fica = []
    for p in re.split(r"\n\s*\n", texto):
        q = p.strip()
        if q[:1] in "\"“«" and len(palavras(q)) > 25:
            continue
        if _RE_TEXTO_DE_JUIZO.search(q[:200]) and len(palavras(q)) > 25:
            continue
        fica.append(p)
    return "\n\n".join(fica)


def limpar_mensagem(texto: str) -> str | None:
    """Devolve só o que o humano digitou, ou None se a mensagem deve sair inteira."""
    t = normalizar(texto).strip()
    if not t or t.startswith(_PREFIXOS_AUTOMATICOS):
        return None
    t = _RE_TAGS_REMOVER.sub(" ", t)
    t = _RE_CODIGO.sub(" ", t)
    t = _RE_CITACAO.sub(" ", t)
    t = _RE_TAG_SOLTA.sub(" ", t)
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n{3,}", "\n\n", t).strip()
    if len(palavras(t)) < MIN_PALAVRAS:
        return None
    if len(_RE_TEXTO_DE_JUIZO.findall(t)) >= 2:
        return None
    return t


def _data_ok(ts: str | None, desde: dt.date | None) -> bool:
    if not desde or not ts:
        return True
    try:
        return dt.date.fromisoformat(str(ts)[:10]) >= desde
    except ValueError:
        return True


def _abrir(caminho: str):
    # Caminho longo no Windows
    p = os.path.abspath(caminho)
    if os.name == "nt" and not p.startswith("\\\\?\\"):
        p = "\\\\?\\" + p
    return open(p, encoding="utf-8", errors="ignore")


# ── Fontes ─────────────────────────────────────────────────────────────────────────────────────────────

def fonte_claude_code(base: str, projeto: str | None, desde: dt.date | None) -> Iterator[tuple[str, str]]:
    for f in glob.glob(os.path.join(base, "*", "*.jsonl")):
        if projeto and projeto.lower() not in f.lower():
            continue
        try:
            fh = _abrir(f)
        except OSError:
            continue
        with fh:
            for linha in fh:
                try:
                    o = json.loads(linha)
                except ValueError:
                    continue
                if o.get("type") != "user" or o.get("isSidechain") or o.get("isMeta"):
                    continue
                if o.get("promptSource") == "system" or o.get("toolUseResult") is not None:
                    continue
                if not _data_ok(o.get("timestamp"), desde):
                    continue
                c = (o.get("message") or {}).get("content")
                if isinstance(c, list):
                    if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c):
                        continue
                    c = "\n".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
                if isinstance(c, str):
                    yield "conversa", c


def fonte_claude_export(arquivo: str, desde: dt.date | None) -> Iterator[tuple[str, str]]:
    with _abrir(arquivo) as fh:
        dados = json.load(fh)
    for conv in dados if isinstance(dados, list) else []:
        for m in conv.get("chat_messages", []):
            if m.get("sender") != "human" or not _data_ok(m.get("created_at"), desde):
                continue
            texto = m.get("text") or "\n".join(
                b.get("text", "") for b in m.get("content", []) if isinstance(b, dict) and b.get("type") == "text"
            )
            yield "conversa", texto


def fonte_chatgpt_export(arquivo: str, desde: dt.date | None) -> Iterator[tuple[str, str]]:
    with _abrir(arquivo) as fh:
        dados = json.load(fh)
    for conv in dados if isinstance(dados, list) else []:
        for no in (conv.get("mapping") or {}).values():
            msg = (no or {}).get("message") or {}
            if (msg.get("author") or {}).get("role") != "user":
                continue
            ts = msg.get("create_time")
            if desde and isinstance(ts, (int, float)) and dt.date.fromtimestamp(ts) < desde:
                continue
            partes = (msg.get("content") or {}).get("parts") or []
            yield "conversa", "\n".join(p for p in partes if isinstance(p, str))


def fonte_codex(base: str, desde: dt.date | None) -> Iterator[tuple[str, str]]:
    for f in glob.glob(os.path.join(base, "**", "*.jsonl"), recursive=True):
        with _abrir(f) as fh:
            for linha in fh:
                try:
                    o = json.loads(linha)
                except ValueError:
                    continue
                p = o.get("payload") or {}
                if p.get("type") != "message" or p.get("role") != "user" or not _data_ok(o.get("timestamp"), desde):
                    continue
                yield "conversa", "\n".join(b.get("text", "") for b in p.get("content", []) if isinstance(b, dict))


_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def texto_docx(caminho: str) -> str:
    """Texto do DOCX preservando o que importa para o estilo: negrito vira **...**, lista automática vira "- "."""
    with zipfile.ZipFile(caminho) as z:
        raiz = ElementTree.fromstring(z.read("word/document.xml"))
    pars = []
    for p in raiz.iter(_W + "p"):
        partes = []
        for r in p.iter(_W + "r"):
            t = "".join(x.text or "" for x in r.iter(_W + "t"))
            if not t:
                continue
            rpr = r.find(_W + "rPr")
            b = rpr.find(_W + "b") if rpr is not None else None
            negrito = b is not None and b.get(_W + "val") not in ("0", "false")
            partes.append(f"**{t.strip()}** " if negrito and t.strip() else t)
        linha = re.sub(r"\*\*\s*\*\*", "", "".join(partes)).strip()
        ppr = p.find(_W + "pPr")
        if linha and ppr is not None and ppr.find(_W + "numPr") is not None:
            linha = "- " + linha
        pars.append(linha)
    return "\n\n".join(x for x in pars if x.strip())


def fonte_arquivos(caminho: str, registro: str) -> Iterator[tuple[str, str]]:
    alvos = [caminho] if os.path.isfile(caminho) else sorted(
        f for ext in ("*.txt", "*.md", "*.docx") for f in glob.glob(os.path.join(caminho, "**", ext), recursive=True)
    )
    for f in alvos:
        try:
            if f.lower().endswith(".docx"):
                texto = texto_docx(f)
            else:
                with _abrir(f) as fh:
                    texto = fh.read()
        except (OSError, KeyError, zipfile.BadZipFile, ElementTree.ParseError):
            print(f"aviso: não consegui ler um arquivo ({Path(f).suffix})", file=sys.stderr)
            continue
        yield registro, tirar_transcricoes(texto)


# ── Execução ───────────────────────────────────────────────────────────────────────────────────────────

def coletar(args: argparse.Namespace) -> list[dict]:
    desde = dt.date.fromisoformat(args.desde) if args.desde else None
    casa = os.path.expanduser("~")
    if args.fonte == "claude-code":
        brutos = fonte_claude_code(args.caminho or os.path.join(casa, ".claude", "projects"), args.projeto, desde)
    elif args.fonte == "claude-export":
        brutos = fonte_claude_export(args.caminho, desde)
    elif args.fonte == "chatgpt-export":
        brutos = fonte_chatgpt_export(args.caminho, desde)
    elif args.fonte == "codex":
        brutos = fonte_codex(args.caminho or os.path.join(casa, ".codex", "sessions"), desde)
    else:
        brutos = fonte_arquivos(args.caminho, args.registro)

    vistos: set[str] = set()
    saida = []
    descartadas = 0
    fora_do_tema = 0
    for registro, bruto in brutos:
        limpo = limpar_mensagem(bruto) if registro == "conversa" else normalizar(bruto).strip()
        if not limpo or len(palavras(limpo)) < MIN_PALAVRAS:
            descartadas += 1
            continue
        if registro == "conversa" and not args.todas and not eh_juridico(limpo):
            fora_do_tema += 1
            continue
        h = hashlib.sha256(re.sub(r"\s+", " ", limpo).encode("utf-8")).hexdigest()
        if h in vistos:  # mensagem repetida (reenvio, retomada)
            continue
        vistos.add(h)
        anon = anonimizar(limpo)
        saida.append({"fonte": args.fonte, "registro": registro, "texto": anon, "palavras": len(palavras(anon))})
        if args.max and len(saida) >= args.max:
            break
    print(json.dumps({"fonte": args.fonte, "aproveitadas": len(saida), "descartadas": descartadas,
                      "fora_do_tema_juridico": fora_do_tema,
                      "palavras": sum(r["palavras"] for r in saida)}, ensure_ascii=False))
    return saida


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fonte", required=True, choices=["claude-code", "claude-export", "chatgpt-export", "codex", "arquivos"])
    ap.add_argument("--caminho")
    ap.add_argument("--projeto", help="só pastas de projeto cujo nome contém este trecho (claude-code)")
    ap.add_argument("--desde", help="AAAA-MM-DD")
    ap.add_argument("--registro", default="peca", choices=REGISTROS,
                    help="tipo do texto; peca-inicial, peca-defesa e peca-recurso separam subgêneros")
    ap.add_argument("--todas", action="store_true", help="conversas: não filtra por tema jurídico")
    ap.add_argument("--max", type=int, default=3000)
    ap.add_argument("--saida")
    ap.add_argument("--anexar", action="store_true", help="acrescenta à saída em vez de sobrescrever")
    ap.add_argument("--resumo", action="store_true", help="só conta; não grava nada")
    ap.add_argument("--holdout", type=int, default=0,
                    help="separa N textos (escolha estável) em <saida>.holdout.jsonl; eles não entram em métrica nem amostra "
                         "e servem para avaliar o perfil depois")
    args = ap.parse_args(argv)
    if args.fonte in ("claude-export", "chatgpt-export", "arquivos") and not args.caminho:
        ap.error("--caminho é obrigatório para esta fonte")
    registros = coletar(args)
    if args.resumo:
        return 0
    if not args.saida:
        ap.error("--saida é obrigatório (ou use --resumo)")
    reserva: list[dict] = []
    if args.holdout > 0:
        if len(registros) < args.holdout * 3:
            print(f"aviso: poucos textos ({len(registros)}) para separar {args.holdout} no holdout; nada separado.",
                  file=sys.stderr)
        else:
            def chave(r: dict) -> str:
                return hashlib.sha256(r["texto"].encode("utf-8")).hexdigest()
            escolhidos = {id(r) for r in sorted(registros, key=chave)[:args.holdout]}
            reserva = [r for r in registros if id(r) in escolhidos]
            registros = [r for r in registros if id(r) not in escolhidos]
    with open(args.saida, "a" if args.anexar else "w", encoding="utf-8", newline="\n") as fh:
        for r in registros:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    if reserva:
        with open(args.saida + ".holdout.jsonl", "a" if args.anexar else "w", encoding="utf-8", newline="\n") as fh:
            for r in reserva:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(json.dumps({"holdout": len(reserva), "arquivo": os.path.basename(args.saida) + ".holdout.jsonl"},
                         ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
