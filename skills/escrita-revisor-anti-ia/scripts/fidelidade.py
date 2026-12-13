#!/usr/bin/env python3
"""Confere se a reescrita manteve os dados do original. Reescrever estilo não pode mexer em fato.

Uso:
  python -I fidelidade.py ORIGINAL.txt REESCRITA.txt [--json]
  python -I fidelidade.py BRIEFING.txt RASCUNHO.txt --modo redigir   # texto novo contra os fatos dados

Âncoras conferidas: valores (R$), percentuais e índices (IPCA, SELIC...), prazos, datas, número CNJ, artigos
(inclusive "arts. 186 e 927"), leis, referências aos autos (Doc., fls., Id., evento), julgados (REsp, HC, Súmula,
Tema...), nomes em versal (partes) e trechos entre aspas.
No modo redigir, o que SUMIU do briefing é só aviso (texto novo não precisa repetir tudo), e artigo novo é NOVO
(confira), não bloqueio; julgado e processo novos continuam BLOQUEIO.
- SUMIU: estava no original e não está na reescrita (pode ser corte legítimo; confira).
- NOVO: apareceu na reescrita sem estar no original. Julgado ou lei NOVO é BLOQUEIO: a IA não pode
  acrescentar fonte que o advogado não deu.
Saída com código 2 quando há BLOQUEIO, para dar para usar em script.
"""
from __future__ import annotations

import argparse
import json
import re
import sys

ANCORAS = {
    "valor": r"R\$\s*[\d.]+(?:,\d{2})?",
    "data": r"\b\d{1,2}/\d{1,2}/\d{2,4}\b|\b\d{1,2}º?\s+de\s+[a-zç]+\s+de\s+\d{4}\b",
    "processo": r"\b\d{7}-?\d{2}\.?\d{4}\.?\d\.?\d{2}\.?\d{4}\b",
    "artigo": r"\barts?\.\s*[\d.]+(?:º|°)?(?:\s*,\s*(?:§\s*\d+º?|[IVXLC]+|inciso\s+[IVXLC]+|caput))*(?:\s*(?:,|e)\s*[\d.]+(?:º|°)?)*",
    "percentual": r"\b\d+(?:,\d+)?\s*%|\b(?:IPCA(?:-E)?|IGP-?M|INPC|SELIC|CDI|TR)\b",
    "prazo": r"\b\d+\s*(?:\([a-zç ]+\)\s*)?(?:dias?(?:\s+úteis|\s+corridos)?|meses|mês|anos?|horas?)\b",
    "nome_versal": r"\b[A-ZÀ-Ý]{3,}(?:\s+(?:D[AEO]S?\s+|E\s+)?[A-ZÀ-Ý]{3,}){1,5}\b",
    "lei": r"\bLei\s+(?:Complementar\s+)?(?:n[º°.]?\s*)?[\d.]+(?:/\d{2,4})?",
    "autos": r"\b(?:Docs?\.|fls?\.|Id\.|evento|ID)\s*[\d.]+(?:\s*(?:a|e|-)\s*[\d.]+)?",
    "julgado": r"\b(?:REsp|AREsp|AgInt|AgRg|EDcl|HC|RHC|RE|ARE|MS|RMS|ADI|ADPF|Rcl|RR|AIRR|Súmula(?:\s+Vinculante)?|Tema)\s*(?:n[º°.]?\s*)?[\d.]+(?:/[A-Z]{2})?",
    "aspas": r"[\"“][^\"”]{12,300}[\"”]",
}
BLOQUEIA_SE_NOVO = {"julgado", "lei", "processo"}
BLOQUEIA_SE_NOVO_REDIGIR = {"julgado", "processo"}
# Versal que é título ou fórmula, não nome de parte
_VERSAL_OK = re.compile(r"^(?:D[OA]S?|EXCELENT|SENHOR|DOUTOR|JUIZ|VARA|COMARCA|TRIBUNAL|AÇÃO|RECURSO|AGRAVO|CONTESTAÇÃO|"
                        r"PEDIDOS?|FATOS?|DIREITO|MÉRITO|PRELIMINAR|RAZÕES|SÍNTESE|TUTELA|TERMOS|PEDE|NESTES|EMBARGOS|APELAÇÃO)")


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("“", '"').replace("”", '"').replace("°", "º")).strip().lower()


def ancoras(texto: str) -> dict[str, set[str]]:
    out = {}
    for k, rx in ANCORAS.items():
        flags = 0 if k == "nome_versal" else re.I
        achados = {_norm(m.group(0)) for m in re.finditer(rx, texto, flags=flags)}
        if k == "nome_versal":
            achados = {x for x in achados if not _VERSAL_OK.match(x.upper())}
        out[k] = achados
    return out


def conferir(original: str, reescrita: str, modo: str = "reescrever") -> dict:
    a, b = ancoras(original), ancoras(reescrita)
    sumiu = {k: sorted(a[k] - b[k]) for k in a if a[k] - b[k]}
    novo = {k: sorted(b[k] - a[k]) for k in b if b[k] - a[k]}
    regra = BLOQUEIA_SE_NOVO_REDIGIR if modo == "redigir" else BLOQUEIA_SE_NOVO
    bloqueio = {k: v for k, v in novo.items() if k in regra}
    ok = not novo and (modo == "redigir" or not sumiu)
    return {"modo": modo, "sumiu": sumiu, "novo": novo, "bloqueio": bloqueio, "ok": ok}


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("original")
    ap.add_argument("reescrita")
    ap.add_argument("--modo", default="reescrever", choices=["reescrever", "redigir"])
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    def ler(p: str) -> str:
        with open(p, encoding="utf-8") as fh:
            return fh.read()

    r = conferir(ler(a.original), ler(a.reescrita), a.modo)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        if r["ok"]:
            print("Fidelidade ok: nenhum dado sumiu ou apareceu.")
        for k, v in r["sumiu"].items():
            print(f"SUMIU {k}: {'; '.join(v)}")
        for k, v in r["novo"].items():
            print(f"{'BLOQUEIO' if k in r['bloqueio'] else 'NOVO'} {k}: {'; '.join(v)}")
    return 2 if r["bloqueio"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
