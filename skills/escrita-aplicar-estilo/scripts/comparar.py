#!/usr/bin/env python3
"""Compara um rascunho com os números do perfil de estilo e diz o que está fora da faixa.

Uso:
  python -I comparar.py RASCUNHO.txt --perfil ~/.estilo-juridico/<apelido>/<versao> [--registro peca] [--json]

Compara: frase média e variação, frases por parágrafo, ponto e vírgula, travessão, dois-pontos, parênteses,
tópicos e negrito por mil palavras. Tolerância: 30% ou 1,0 por mil (o que for maior).
Também dá a distância nas palavras funcionais (Burrows' Delta simplificado) quando o perfil tem 2+ textos.
Rascunho curto (menos de 150 palavras) só recebe aviso: número de texto curto engana.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from metricas import delta_burrows, metricas_de_textos  # noqa: E402


def _get(d: dict, caminho: str) -> float | None:
    for parte in caminho.split("."):
        if not isinstance(d, dict) or parte not in d:
            return None
        d = d[parte]
    return d if isinstance(d, (int, float)) else None


CHAVES = ["frase.media", "frase.variacao", "paragrafo.frases_media", "paragrafo.topicos_por_mil", "paragrafo.negrito_por_mil",
          "pontuacao_por_mil.ponto_e_virgula", "pontuacao_por_mil.travessao", "pontuacao_por_mil.dois_pontos",
          "pontuacao_por_mil.parenteses"]


def comparar(texto: str, ref: dict) -> dict:
    m = metricas_de_textos([texto])
    fora = []
    for k in CHAVES:
        alvo, atual = _get(ref, k), _get(m, k)
        if alvo is None or atual is None:
            continue
        tol = max(abs(alvo) * 0.3, 1.0 if "por_mil" in k else 0.0, 0.08 if k == "frase.variacao" else 0.0,
                  0.5 if k == "paragrafo.frases_media" else 0.0)
        if abs(atual - alvo) > tol:
            fora.append({"metrica": k, "perfil": alvo, "rascunho": atual,
                         "direcao": "baixar" if atual > alvo else "subir"})
    delta = delta_burrows(texto, ref.get("funcionais") or {})
    return {"palavras": m["palavras"], "curto": m["palavras"] < 150, "fora_da_faixa": fora, "delta_funcionais": delta}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("arquivo")
    ap.add_argument("--perfil", required=True, help="pasta da versão do perfil (com metricas.json)")
    ap.add_argument("--registro", default="peca")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    with open(os.path.join(a.perfil, "metricas.json"), encoding="utf-8") as fh:
        todas = json.load(fh)
    ref = todas.get(a.registro) or next(iter(todas.values()), {})
    with open(a.arquivo, encoding="utf-8") as fh:
        r = comparar(fh.read(), ref)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return 0
    if r["curto"]:
        print("Aviso: texto curto; os números servem só de pista.")
    if r["delta_funcionais"] is not None:
        print(f"Distância nas palavras funcionais (Burrows simplificado): {r['delta_funcionais']} "
              "(menor = mais perto; use para comparar versões, não como nota absoluta)")
    if not r["fora_da_faixa"]:
        print("Dentro da faixa do perfil.")
    for x in r["fora_da_faixa"]:
        print(f"{x['metrica']}: perfil {x['perfil']}, rascunho {x['rascunho']} → {x['direcao']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
