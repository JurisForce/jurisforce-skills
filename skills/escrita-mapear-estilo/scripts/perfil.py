#!/usr/bin/env python3
"""Perfis de estilo versionados: salvar, listar, mostrar, comparar, ativar, apagar. Inclui o filtro de saída.

Onde fica: $ESTILO_JURIDICO_HOME ou ~/.estilo-juridico
  <apelido>/
    ATIVO                 -> "v0003"
    CHANGELOG.md          -> uma linha por versão (data, origem, resumo da mudança; sem texto do advogado)
    v0003/perfil.json     -> perfil saneado (forma e tom, nunca conteúdo)
    v0003/perfil.md       -> o mesmo perfil em texto, para a skill aplicadora ler
    v0003/metricas.json   -> métricas do metricas.py
    v0003/fontes.json     -> de onde veio: tipo de fonte, quantidade, período. Nada de caminho de arquivo nem texto
    v0003/consentimento.json -> quem consentiu, quando, quais fontes, qual escopo

Uso:
  python -I perfil.py sanear perfil_bruto.json                    # só testa o filtro; imprime avisos
  python -I perfil.py salvar --apelido A --perfil p.json --metricas m.json --fontes f.json --consentimento c.json [--nota "..."]
  python -I perfil.py listar
  python -I perfil.py mostrar --apelido A [--versao v0002]        # imprime perfil.md
  python -I perfil.py diff --apelido A --de v0001 --para v0002
  python -I perfil.py ativar --apelido A --versao v0002
  python -I perfil.py apagar --apelido A [--versao v0002] --confirmo   # apaga de verdade, sem lixeira
  python -I perfil.py limpar-trabalho ARQUIVO...                  # apaga os .jsonl de trabalho
"""
from __future__ import annotations

import argparse
import datetime as dt
import difflib
import json
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from metricas import VERSAO as METRICAS_VERSAO  # noqa: E402

ESQUEMA = 1
_RE_PASTA_SINCRONIZADA = re.compile(r"onedrive|icloud|dropbox|google ?drive|mega(sync)?\b|box sync", re.I)
PESSOAS = ["primeira_singular", "primeira_plural", "terceira", "impessoal", "misto"]
TAMANHOS = ["curtos", "medios", "longos"]
REGISTROS = ["peca", "peca-inicial", "peca-defesa", "peca-recurso", "parecer", "email", "conversa"]

# ── Filtro de saída (mesma regra do perfil de estilo do MCP da JurisForce) ───────────────────────────────

_RE_JULGADO = re.compile(r"\b(REsp|AREsp|AgRg|AgInt|EDcl|EREsp|HC|RHC|RE|ARE|AI|MS|RMS|ADI|ADC|ADO|ADPF|Rcl|Pet|Inq|AP|RR|AIRR|ED|Ag)\b\.?\s*(n[º°o.]*\s*)?\d")
_RE_RELATOR = re.compile(r"\b(Rel\.?|Relator[a]?|Min\.?|Ministr[oa]|Des\.?|Desembargador[a]?|Ju[ií]z[a]?|Dr\.?|Dra\.?)\s+(?!(?:Federal|Substitut[oa]|Titular|Presidente|Relator[a]?|Auxiliar|Eleitoral|Estadual|Corregedor[a]?|Convocad[oa]|Vice)\b)[A-ZÀ-Ý][a-zà-ÿ]")
_RE_MARCADOR = re.compile(r"\[[^\]\n]{2,60}\]")
_RE_CAIXA = re.compile(r"\b[A-ZÀ-Ý]{3,}\s+(?:(?:D[AEO]S?|E)\s+)?[A-ZÀ-Ý]{3,}\b")
_RE_WEB = re.compile(r"@|https?://|www\.", re.I)
_RE_ASPAS = re.compile(r"[\"“”«»]([^\"“”«»]{0,2000})[\"“”«»]")


def motivo_proibido(valor: str, regra: str = "geral") -> str | None:
    if re.search(r"\d", valor):
        return "número"
    if _RE_JULGADO.search(valor):
        return "identificador de julgado"
    if _RE_RELATOR.search(valor):
        return "nome de relator, juiz ou advogado"
    if _RE_MARCADOR.search(valor):
        return "dado anonimizado"
    if _RE_WEB.search(valor):
        return "e-mail ou endereço da internet"
    if regra == "geral" and _RE_CAIXA.search(valor):
        return "nome em caixa alta"
    for m in _RE_ASPAS.finditer(valor):
        if len(m.group(1).split()) > 8:
            return "trecho copiado entre aspas"
    if regra == "geral" and len(valor.split()) > 60:
        return "texto longo demais (parece trecho copiado)"
    return None


def sanear_metricas(metricas: dict | None) -> tuple[dict | None, int]:
    """Passa as expressões recorrentes (trigramas) pelo mesmo filtro do perfil. Devolve (métricas, quantas saíram)."""
    if not metricas:
        return metricas, 0
    tirados = 0
    for reg in metricas.values():
        if isinstance(reg, dict) and isinstance(reg.get("expressoes_recorrentes"), list):
            fica = [e for e in reg["expressoes_recorrentes"] if not motivo_proibido(str(e))]
            tirados += len(reg["expressoes_recorrentes"]) - len(fica)
            reg["expressoes_recorrentes"] = fica
    return metricas, tirados


def sanear(bruto: dict) -> tuple[dict, list[str]]:
    """Valida o formato e tira o que é proibido. Lança ValueError (sem conteúdo) se não fechar."""
    avisos: list[str] = []
    obrig = ["tom", "formalidade", "pessoaVerbal", "estrutura", "abertura", "fecho", "citacaoLei",
             "citacaoJurisprudencia", "paragrafos", "vocabulario", "observacoes"]
    faltam = [k for k in obrig if k not in bruto]
    if faltam:
        raise ValueError(f"perfil fora do formato (faltam: {', '.join(faltam)})")
    if not isinstance(bruto["formalidade"], int) or not 1 <= bruto["formalidade"] <= 5:
        raise ValueError("perfil fora do formato (formalidade)")
    if bruto["pessoaVerbal"] not in PESSOAS:
        raise ValueError("perfil fora do formato (pessoaVerbal)")

    def campo(nome: str, v, regra: str = "geral", teto: int = 400) -> str:
        v = str(v or "").strip()[:teto]
        m = motivo_proibido(v, regra) if v else None
        if m:
            avisos.append(f"{nome}: retirado ({m})")
            return ""
        return v

    def lista(nome: str, itens, teto_itens: int, teto: int = 80) -> list[str]:
        itens = [str(x).strip()[:teto] for x in (itens or []) if str(x).strip()][:teto_itens]
        fica = [x for x in itens if not motivo_proibido(x)]
        if len(fica) < len(itens):
            avisos.append(f"{nome}: {len(itens) - len(fica)} item(ns) retirado(s)")
        return fica

    par = bruto.get("paragrafos") or {}
    voc = bruto.get("vocabulario") or {}
    estrutura = []
    for s in (bruto.get("estrutura") or [])[:15]:
        sec, fun = str(s.get("secao", "")).strip()[:80], str(s.get("funcao", "")).strip()[:200]
        if motivo_proibido(sec, "secao") or motivo_proibido(fun):
            avisos.append("estrutura: seção retirada")
            continue
        estrutura.append({"secao": sec, "funcao": fun})
    registros = {}
    for reg, desc in (bruto.get("registros") or {}).items():
        if reg in REGISTROS:
            v = campo(f"registros.{reg}", desc)
            if v:
                registros[reg] = v
    perfil = {
        "tom": campo("tom", bruto["tom"], teto=300),
        "formalidade": bruto["formalidade"],
        "pessoaVerbal": bruto["pessoaVerbal"],
        "estrutura": estrutura,
        "abertura": campo("abertura", bruto["abertura"]),
        "fecho": campo("fecho", bruto["fecho"]),
        "citacaoLei": campo("citacaoLei", bruto["citacaoLei"]),
        "citacaoJurisprudencia": campo("citacaoJurisprudencia", bruto["citacaoJurisprudencia"]),
        "paragrafos": {
            "tamanho": par.get("tamanho") if par.get("tamanho") in TAMANHOS else "medios",
            "usaTopicos": bool(par.get("usaTopicos")),
            "usaDestaques": bool(par.get("usaDestaques")),
            "observacao": campo("paragrafos.observacao", par.get("observacao", ""), teto=200),
        },
        "vocabulario": {"preferir": lista("vocabulario.preferir", voc.get("preferir"), 25),
                        "evitar": lista("vocabulario.evitar", voc.get("evitar"), 25)},
        "registros": registros,
        "observacoes": lista("observacoes", bruto.get("observacoes"), 10, 200),
        "naoFazer": lista("naoFazer", bruto.get("naoFazer"), 10, 200),
    }
    if not perfil["tom"] or not perfil["estrutura"]:
        raise ValueError("o perfil não descreve o estilo (tom ou estrutura vazios depois do filtro)")
    return perfil, avisos


# ── Render em Markdown ─────────────────────────────────────────────────────────────────────────────────

def render_md(perfil: dict, meta: dict, metricas: dict | None) -> str:
    L = [f"# Perfil de estilo — {meta['apelido']} ({meta['versao']})", "",
         f"Criado em {meta['criado_em']}. Esquema {ESQUEMA}. Só forma e tom: fatos, pedidos, leis e jurisprudência vêm do caso.", "",
         "## Voz", f"- Tom: {perfil['tom']}", f"- Formalidade (1 a 5): {perfil['formalidade']}",
         f"- Pessoa verbal: {perfil['pessoaVerbal']}", ""]
    if perfil.get("registros"):
        L.append("## Registros (como muda conforme o tipo de texto)")
        L += [f"- {k}: {v}" for k, v in perfil["registros"].items()] + [""]
    L.append("## Estrutura da peça (na ordem)")
    L += [f"{i}. {s['secao']} — {s['funcao']}" for i, s in enumerate(perfil["estrutura"], 1)] + [""]
    L += ["## Abertura e fecho", f"- Abre: {perfil['abertura']}", f"- Fecha: {perfil['fecho']}", "",
          "## Citação", f"- Lei: {perfil['citacaoLei']}", f"- Jurisprudência: {perfil['citacaoJurisprudencia']}", "",
          "## Parágrafos", f"- Tamanho: {perfil['paragrafos']['tamanho']}; tópicos: {'sim' if perfil['paragrafos']['usaTopicos'] else 'não'}; "
          f"destaques: {'sim' if perfil['paragrafos']['usaDestaques'] else 'não'}"]
    if perfil["paragrafos"]["observacao"]:
        L.append(f"- {perfil['paragrafos']['observacao']}")
    L += ["", "## Vocabulário", "- Prefere: " + ("; ".join(perfil["vocabulario"]["preferir"]) or "—"),
          "- Evita: " + ("; ".join(perfil["vocabulario"]["evitar"]) or "—"), ""]
    if perfil["observacoes"]:
        L += ["## Outras marcas"] + [f"- {o}" for o in perfil["observacoes"]] + [""]
    if perfil.get("naoFazer"):
        L += ["## Nunca faz"] + [f"- {o}" for o in perfil["naoFazer"]] + [""]
    if metricas:
        L.append("## Números de referência (do metricas.py)")
        for reg, m in metricas.items():
            if isinstance(m, dict) and "frase" in m:
                f = m["frase"]
                L.append(f"- {reg}: {m['textos']} textos, {m['palavras']} palavras; frase média {f['media']} "
                         f"(p10 {f['p10']}, p90 {f['p90']}, variação {f['variacao']}); MATTR {m['mattr']}; "
                         f"ponto e vírgula {m['pontuacao_por_mil']['ponto_e_virgula']}/mil; travessão {m['pontuacao_por_mil']['travessao']}/mil")
        L.append("")
    return "\n".join(L)


# ── Armazenamento ──────────────────────────────────────────────────────────────────────────────────────

def casa() -> str:
    return os.environ.get("ESTILO_JURIDICO_HOME") or os.path.join(os.path.expanduser("~"), ".estilo-juridico")


def avisos_da_pasta(caminho: str) -> list[str]:
    """Restringe a pasta ao dono (onde o sistema deixa) e avisa se ela parece sincronizada com nuvem."""
    avisos = []
    try:
        os.chmod(caminho, 0o700)
    except OSError:
        pass
    if _RE_PASTA_SINCRONIZADA.search(os.path.abspath(caminho)):
        avisos.append("a pasta dos perfis parece sincronizada com nuvem (OneDrive, iCloud, Dropbox ou Drive). "
                      "Mova com ESTILO_JURIDICO_HOME se o perfil não deve sair da máquina.")
    return avisos


def _apelido_ok(a: str) -> str:
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,40}", a):
        raise SystemExit("apelido: use minúsculas, números e hífen (ex.: pecas-civeis). Não use o nome da pessoa.")
    return a


def versoes(apelido: str) -> list[str]:
    d = os.path.join(casa(), apelido)
    return sorted(v for v in os.listdir(d) if re.fullmatch(r"v\d{4}", v)) if os.path.isdir(d) else []


def ativo(apelido: str) -> str | None:
    f = os.path.join(casa(), apelido, "ATIVO")
    if not os.path.exists(f):
        return None
    with open(f, encoding="utf-8") as fh:
        return fh.read().strip()


def _ler(caminho: str | None) -> dict | None:
    if not caminho:
        return None
    with open(caminho, encoding="utf-8") as fh:
        return json.load(fh)


def _gravar(caminho: str, conteudo: str) -> None:
    with open(caminho, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(conteudo)


def salvar(a: argparse.Namespace) -> int:
    apelido = _apelido_ok(a.apelido)
    consent = _ler(a.consentimento)
    if not consent or not consent.get("aceito"):
        raise SystemExit("sem consentimento registrado (consentimento.json com \"aceito\": true). Nada foi salvo.")
    perfil, avisos = sanear(_ler(a.perfil))
    vs = versoes(apelido)
    nova = f"v{(int(vs[-1][1:]) + 1 if vs else 1):04d}"
    d = os.path.join(casa(), apelido, nova)
    os.makedirs(d)
    avisos += avisos_da_pasta(casa())
    meta = {"apelido": apelido, "versao": nova, "criado_em": dt.datetime.now().isoformat(timespec="seconds"),
            "esquema": ESQUEMA, "metricas_versao": METRICAS_VERSAO}
    metricas, tirados = sanear_metricas(_ler(a.metricas))
    if tirados:
        avisos.append(f"métricas: {tirados} expressão(ões) recorrente(s) tirada(s) pelo filtro")
    _gravar(os.path.join(d, "perfil.json"), json.dumps({"meta": meta, "perfil": perfil}, ensure_ascii=False, indent=2) + "\n")
    _gravar(os.path.join(d, "perfil.md"), render_md(perfil, meta, metricas))
    if metricas:
        _gravar(os.path.join(d, "metricas.json"), json.dumps(metricas, ensure_ascii=False, indent=2) + "\n")
    fontes = _ler(a.fontes) or {}
    fontes.pop("caminhos", None)
    _gravar(os.path.join(d, "fontes.json"), json.dumps(fontes, ensure_ascii=False, indent=2) + "\n")
    _gravar(os.path.join(d, "consentimento.json"), json.dumps(consent, ensure_ascii=False, indent=2) + "\n")
    _gravar(os.path.join(casa(), apelido, "ATIVO"), nova + "\n")
    nota = (a.nota or "").replace("\n", " ")[:200]
    with open(os.path.join(casa(), apelido, "CHANGELOG.md"), "a", encoding="utf-8", newline="\n") as fh:
        fh.write(f"- {nova} ({meta['criado_em'][:10]}): {nota or 'nova versão'}; avisos do filtro: {len(avisos)}\n")
    print(json.dumps({"salvo": d, "ativo": nova, "avisos": avisos}, ensure_ascii=False, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sanear"); s.add_argument("arquivo")
    s = sub.add_parser("salvar")
    for x in ("--apelido", "--perfil", "--consentimento"):
        s.add_argument(x, required=True)
    s.add_argument("--metricas"); s.add_argument("--fontes"); s.add_argument("--nota")
    sub.add_parser("listar")
    s = sub.add_parser("mostrar"); s.add_argument("--apelido", required=True); s.add_argument("--versao")
    s = sub.add_parser("diff"); s.add_argument("--apelido", required=True); s.add_argument("--de", required=True); s.add_argument("--para", required=True)
    s = sub.add_parser("ativar"); s.add_argument("--apelido", required=True); s.add_argument("--versao", required=True)
    s = sub.add_parser("apagar"); s.add_argument("--apelido", required=True); s.add_argument("--versao"); s.add_argument("--confirmo", action="store_true")
    s = sub.add_parser("limpar-trabalho"); s.add_argument("arquivos", nargs="+")
    a = ap.parse_args(argv)

    if a.cmd == "sanear":
        perfil, avisos = sanear(_ler(a.arquivo))
        print(json.dumps({"avisos": avisos, "perfil": perfil}, ensure_ascii=False, indent=2))
    elif a.cmd == "salvar":
        return salvar(a)
    elif a.cmd == "listar":
        base = casa()
        for ap_ in sorted(os.listdir(base)) if os.path.isdir(base) else []:
            if os.path.isdir(os.path.join(base, ap_)):
                print(f"{ap_}: ativo={ativo(ap_)} versões={','.join(versoes(ap_))}")
    elif a.cmd == "mostrar":
        v = a.versao or ativo(a.apelido)
        if not v:
            raise SystemExit("nenhum perfil com esse apelido")
        with open(os.path.join(casa(), a.apelido, v, "perfil.md"), encoding="utf-8") as fh:
            print(fh.read())
    elif a.cmd == "diff":
        def ler(v: str) -> list[str]:
            with open(os.path.join(casa(), a.apelido, v, "perfil.md"), encoding="utf-8") as fh:
                return fh.read().splitlines()

        def mv(v: str):
            f = os.path.join(casa(), a.apelido, v, "perfil.json")
            return (_ler(f) or {}).get("meta", {}).get("metricas_versao") if os.path.exists(f) else None
        if mv(a.de) != mv(a.para):
            print(f"# aviso: as métricas foram calculadas por versões diferentes ({mv(a.de)} e {mv(a.para)}); "
                  "a diferença de números pode ser do cálculo, não do estilo.")
        sys.stdout.writelines(l + "\n" for l in difflib.unified_diff(ler(a.de), ler(a.para), a.de, a.para, lineterm=""))
    elif a.cmd == "ativar":
        if a.versao not in versoes(a.apelido):
            raise SystemExit("versão inexistente")
        _gravar(os.path.join(casa(), a.apelido, "ATIVO"), a.versao + "\n")
        print(f"ativo: {a.versao}")
    elif a.cmd == "apagar":
        if not a.confirmo:
            raise SystemExit("apagar é definitivo. Repita com --confirmo depois de a pessoa confirmar.")
        alvo = os.path.join(casa(), a.apelido, a.versao) if a.versao else os.path.join(casa(), a.apelido)
        if not os.path.isdir(alvo):
            raise SystemExit("nada a apagar")
        shutil.rmtree(alvo)
        if a.versao and ativo(a.apelido) == a.versao:
            resto = versoes(a.apelido)
            f = os.path.join(casa(), a.apelido, "ATIVO")
            _gravar(f, resto[-1] + "\n") if resto else os.remove(f)
        print(f"apagado: {a.apelido}{'/' + a.versao if a.versao else ''}")
    elif a.cmd == "limpar-trabalho":
        for f in a.arquivos:
            if f.endswith(".jsonl") and os.path.exists(f):
                os.remove(f)
                print(f"apagado: {os.path.basename(f)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
