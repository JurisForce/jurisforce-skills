#!/usr/bin/env python3
"""Compara o rascunho que a IA entregou com a versão que o advogado assinou e resume o que ele mudou.

Uso:
  python -I diff_edicoes.py RASCUNHO.txt FINAL.txt [--json]
  python -I diff_edicoes.py --pares PASTA      # PASTA com pares NOME.rascunho.txt / NOME.final.txt

Saída: sinais de estilo, já anonimizados:
- trocas curtas (até 6 palavras de cada lado) que se repetem: "X" -> "Y";
- expressões que o advogado sempre corta e as que ele sempre acrescenta;
- quanto as frases encolheram ou cresceram; pontuação que entrou ou saiu.
Mudança de FATO, número ou pedido não é estilo: troca com número ou marcador é ignorada.
"""
from __future__ import annotations

import argparse
import collections
import difflib
import glob
import json
import os
import re
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from estilo_comum import anonimizar, frases, palavras  # noqa: E402

_TOK = re.compile(r"\w+|[^\w\s]", re.U)


def _tokens(t: str) -> list[str]:
    return _TOK.findall(t)


def _ignora(trecho: str) -> bool:
    return bool(re.search(r"\d|\[[A-Z]+\]", trecho))


def sinais_de_par(rascunho: str, final: str) -> dict:
    r, f = anonimizar(rascunho), anonimizar(final)
    a, b = _tokens(r), _tokens(f)
    trocas, cortes, acrescimos = [], [], []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        de, para = " ".join(a[i1:i2]), " ".join(b[j1:j2])
        if _ignora(de) or _ignora(para):
            continue
        if op == "replace" and (i2 - i1) <= 6 and (j2 - j1) <= 6:
            trocas.append(f"{de} -> {para}")
        elif op == "delete" and (i2 - i1) <= 8:
            cortes.append(de)
        elif op == "insert" and (j2 - j1) <= 8:
            acrescimos.append(para)

    def media(t: str) -> float:
        v = [len(palavras(x)) for x in frases(t) if palavras(x)]
        return round(statistics.mean(v), 1) if v else 0.0

    def pont(t: str) -> dict:
        n = max(1, len(palavras(t)))
        return {k: round(1000 * len(re.findall(rx, t)) / n, 1) for k, rx in
                {"travessao": "—", "ponto_e_virgula": ";", "dois_pontos": ":", "negrito": r"\*\*", "parenteses": r"\("}.items()}

    return {"trocas": trocas, "cortes": cortes, "acrescimos": acrescimos,
            "frase_media": {"rascunho": media(r), "final": media(f)},
            "pontuacao_por_mil": {"rascunho": pont(r), "final": pont(f)},
            "semelhanca": round(difflib.SequenceMatcher(a=a, b=b, autojunk=False).ratio(), 2)}


def consolidar(pares: list[dict]) -> dict:
    c = {k: collections.Counter() for k in ("trocas", "cortes", "acrescimos")}
    for p in pares:
        for k in c:
            c[k].update(set(p[k]))
    minimo = 2 if len(pares) > 1 else 1
    return {
        "pares": len(pares),
        "trocas_recorrentes": [f"{t} ({n}x)" for t, n in c["trocas"].most_common(30) if n >= minimo],
        "cortes_recorrentes": [f"{t} ({n}x)" for t, n in c["cortes"].most_common(30) if n >= minimo],
        "acrescimos_recorrentes": [f"{t} ({n}x)" for t, n in c["acrescimos"].most_common(30) if n >= minimo],
        "frase_media": {"rascunho": round(statistics.mean(p["frase_media"]["rascunho"] for p in pares), 1),
                        "final": round(statistics.mean(p["frase_media"]["final"] for p in pares), 1)},
        "semelhanca_media": round(statistics.mean(p["semelhanca"] for p in pares), 2),
        "pontuacao_por_mil_final_menos_rascunho": {
            k: round(statistics.mean(p["pontuacao_por_mil"]["final"][k] - p["pontuacao_por_mil"]["rascunho"][k] for p in pares), 1)
            for k in pares[0]["pontuacao_por_mil"]["final"]},
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rascunho", nargs="?")
    ap.add_argument("final", nargs="?")
    ap.add_argument("--pares")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    ler = lambda p: open(p, encoding="utf-8").read()
    if a.pares:
        pares = []
        for r in sorted(glob.glob(os.path.join(a.pares, "*.rascunho.txt"))):
            f = r.replace(".rascunho.txt", ".final.txt")
            if os.path.exists(f):
                pares.append(sinais_de_par(ler(r), ler(f)))
        if not pares:
            ap.error("nenhum par NOME.rascunho.txt / NOME.final.txt")
    elif a.rascunho and a.final:
        pares = [sinais_de_par(ler(a.rascunho), ler(a.final))]
    else:
        ap.error("informe RASCUNHO e FINAL, ou --pares PASTA")
    print(json.dumps(consolidar(pares), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
