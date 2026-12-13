#!/usr/bin/env python3
"""Monta um prompt de prompts/<modelo>.md com as variáveis preenchidas, e extrai o texto da resposta.

Uso:
  python -I ferramentas/montar_prompt.py montar prompts/deepseek.md "Prompt único: APLICAR" \
      --var PERFIL=perfil.md --var TEXTO=texto.txt --valor MODO=REESCREVER --valor REGISTRO=peca [--saida prompt.txt]
  python -I ferramentas/montar_prompt.py extrair resposta.txt [--saida texto.txt]

`montar` pega o primeiro bloco ```text depois do título (## ...) que contém o trecho dado.
--var NOME=arquivo lê o conteúdo do arquivo; --valor NOME=texto usa o texto. Variável sem valor vira vazio.
`extrair` devolve o que está entre "=== INÍCIO DO TEXTO ===" e "=== FIM DO TEXTO ===" ou dentro de <texto_final>.
Nada aqui acessa rede.
"""
from __future__ import annotations

import argparse
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")


def bloco(md: str, titulo: str) -> str:
    partes = re.split(r"(?m)^## ", md)
    for p in partes[1:]:
        cab = p.splitlines()[0]
        if titulo.lower() in cab.lower():
            m = re.search(r"```text\n(.*?)\n```", p, re.S)
            if m:
                return m.group(1)
    raise SystemExit(f"bloco não achado: {titulo}")


def preencher(modelo: str, valores: dict[str, str]) -> str:
    return re.sub(r"\{\{([A-Z_]+)\}\}", lambda m: valores.get(m.group(1), ""), modelo)


def extrair(resposta: str) -> str:
    m = re.search(r"=== IN[ÍI]CIO DO TEXTO ===\s*\n(.*?)\n\s*=== FIM DO TEXTO ===", resposta, re.S)
    if not m:
        m = re.search(r"<texto_final>\s*(.*?)\s*</texto_final>", resposta, re.S)
    if not m:
        raise SystemExit("delimitadores não achados na resposta")
    return m.group(1).strip() + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("montar")
    s.add_argument("arquivo_md"); s.add_argument("titulo")
    s.add_argument("--var", action="append", default=[]); s.add_argument("--valor", action="append", default=[])
    s.add_argument("--saida")
    s = sub.add_parser("extrair"); s.add_argument("resposta"); s.add_argument("--saida")
    a = ap.parse_args(argv)
    if a.cmd == "montar":
        with open(a.arquivo_md, encoding="utf-8") as fh:
            modelo = bloco(fh.read(), a.titulo)
        valores: dict[str, str] = {}
        for item in a.var:
            nome, _, caminho = item.partition("=")
            with open(caminho, encoding="utf-8") as fh:
                valores[nome] = fh.read().strip()
        for item in a.valor:
            nome, _, texto = item.partition("=")
            valores[nome] = texto
        out = preencher(modelo, valores)
    else:
        with open(a.resposta, encoding="utf-8") as fh:
            out = extrair(fh.read())
    if a.saida:
        with open(a.saida, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(out)
    else:
        print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
