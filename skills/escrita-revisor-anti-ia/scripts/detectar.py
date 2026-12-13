#!/usr/bin/env python3
"""Aponta marcas de "cara de IA" e de juridiquês vazio num texto em PT-BR. Não reescreve nada.

Uso:
  python -I detectar.py TEXTO.md [--perfil ~/.estilo-juridico/<apelido>/v0001/perfil.json] [--json]

- Lê os padrões de ../references/padroes.json.
- Se receber o perfil de estilo do autor, NÃO aponta o que está em vocabulario.preferir (é a voz dele).
- Também mede ritmo: variação do tamanho das frases, travessão, negrito, tópicos e tríades por mil palavras.
- Nota final: pontos por mil palavras (soma dos pesos). Serve para comparar versões do mesmo texto,
  não para "passar em detector". O objetivo é texto melhor e com a voz do autor.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import statistics
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from estilo_comum import frases, palavras, paragrafos, sem_acento  # noqa: E402

PADROES = os.path.join(AQUI, "..", "references", "padroes.json")
# Rotação de sinônimos para a mesma parte (variação "elegante" de IA). Sem acento, minúsculas.
DESIGNACOES = [
    ["a autora", "a requerente", "a demandante", "a consumidora", "a parte autora", "a postulante", "a exequente", "a reclamante"],
    ["o autor", "o requerente", "o demandante", "o consumidor", "o postulante", "o exequente", "o reclamante"],
    ["a re", "a requerida", "a demandada", "a fornecedora", "a parte re", "a empresa re", "a executada", "a reclamada"],
    ["o reu", "o requerido", "o demandado", "o fornecedor", "o executado", "o reclamado"],
    ["os autores", "os requerentes", "os demandantes", "os consumidores"],
    ["as res", "os reus", "as requeridas", "os requeridos", "as demandadas", "os demandados"],
    ["a agravante", "a recorrente", "a apelante", "a embargante"],
    ["o agravante", "o recorrente", "o apelante", "o embargante"],
    ["a agravada", "a recorrida", "a apelada", "a embargada"],
    ["o agravado", "o recorrido", "o apelado", "o embargado"],
]
# Citação literal (entre aspas, longa) e linha citada com ">": o revisor não mexe nem conta como estilo do autor.
_RE_CITACAO = re.compile(r"[\"“][^\"”]{40,2000}[\"”]|^\s*>.*$", re.M)
# Blocos do relatório: o que impede protocolar, o que é marca de estilo.
CATEGORIAS_QA = {"chatbot", "juridico"}
_RE_TRIADE =re.compile(r"\b[\wÀ-ÿ-]+(?: [\wÀ-ÿ-]+){0,2}, [\wÀ-ÿ-]+(?: [\wÀ-ÿ-]+){0,2},? e [\wÀ-ÿ-]+(?: [\wÀ-ÿ-]+){0,2}\b")


def carregar_padroes(caminho: str = PADROES) -> dict:
    with open(caminho, encoding="utf-8") as fh:
        dados = json.load(fh)
    for p in dados["padroes"]:
        p["_rx"] = re.compile(p["regex"], re.I | re.M)
    return dados


def _arquivo_perfil(caminho: str) -> str:
    return os.path.join(caminho, "perfil.json") if os.path.isdir(caminho) else caminho


def preferidas_do_perfil(caminho: str | None) -> list[str]:
    if not caminho:
        return []
    with open(_arquivo_perfil(caminho), encoding="utf-8") as fh:
        dados = json.load(fh)
    perfil = dados.get("perfil", dados)
    return [_norm(x) for x in perfil.get("vocabulario", {}).get("preferir", []) if _norm(x)]


def _norm(s: str) -> str:
    return re.sub(r"[^\w ]+", "", sem_acento(s.lower())).strip()


def eh_preferida(trecho: str, preferidas: list[str]) -> bool:
    """Igualdade normalizada, ou o trecho está dentro de uma expressão preferida. Palavra solta do perfil não libera
    um achado maior que a contém."""
    t = _norm(trecho)
    return any(t == p or re.search(r"\b" + re.escape(t) + r"\b", p) for p in preferidas if t)


def mascarar_citacoes(texto: str) -> str:
    """Troca citação literal por espaços do mesmo tamanho: as linhas continuam batendo."""
    return _RE_CITACAO.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), texto)


def calibrar_limites(dados: dict, caminho: str | None, registro: str = "peca") -> dict:
    """Tetos de ritmo ajustados ao autor: se ele usa muito tópico ou travessão, isso não é sinal de IA nele."""
    if not caminho:
        return dados
    pasta = caminho if os.path.isdir(caminho) else os.path.dirname(caminho)
    arq = os.path.join(pasta, "metricas.json")
    if not os.path.exists(arq):
        return dados
    with open(arq, encoding="utf-8") as fh:
        todas = json.load(fh)
    m = todas.get(registro) or next(iter(todas.values()), {})
    lim = dict(dados["metricas"])
    pares = {"travessao_por_mil_max": ("pontuacao_por_mil", "travessao"),
             "negrito_por_mil_max": ("paragrafo", "negrito_por_mil"),
             "topicos_por_mil_max": ("paragrafo", "topicos_por_mil")}
    pisos = lim.get("pisos_com_perfil", {})
    for teto, (grupo, chave) in pares.items():
        autor = (m.get(grupo) or {}).get(chave)
        if isinstance(autor, (int, float)):
            # nos dois sentidos: quem nunca usa travessão tem teto baixo; quem usa muito, teto alto
            lim[teto] = max(pisos.get(teto, 0.0), round(autor * 1.5, 2))
    var = (m.get("frase") or {}).get("variacao")
    if isinstance(var, (int, float)) and var > 0:
        lim["variacao_frase_min"] = min(lim["variacao_frase_min"], round(var * 0.7, 2))
    return {**dados, "metricas": lim}


def linha_de(texto: str, pos: int) -> int:
    return texto.count("\n", 0, pos) + 1


def detectar(texto: str, dados: dict, preferidas: list[str] | None = None) -> dict:
    preferidas = preferidas or []
    original, texto = texto, mascarar_citacoes(texto)
    achados = []
    for p in dados["padroes"]:
        for m in p["_rx"].finditer(texto):
            trecho = m.group(0).strip()
            if eh_preferida(trecho, preferidas):
                continue
            achados.append({"id": p["id"], "categoria": p["categoria"], "peso": p["peso"], "linha": linha_de(texto, m.start()),
                            "trecho": trecho[:80], "sugestao": p["sugestao"]})
    n = max(1, len(palavras(texto)))
    tam = [len(palavras(f)) for f in frases(texto) if palavras(f)]
    variacao = round(statistics.pstdev(tam) / statistics.mean(tam), 2) if len(tam) >= 8 else None
    lim = dados["metricas"]
    ritmo = {
        "palavras": n,
        "frases": len(tam),
        "variacao_frase": variacao,
        "travessao_por_mil": round(1000 * len(re.findall(r"—", texto)) / n, 2),
        "negrito_por_mil": round(1000 * len(re.findall(r"\*\*[^*]+\*\*", texto)) / n, 2),
        "topicos_por_mil": round(1000 * sum(1 for l in texto.splitlines() if re.match(r"\s*(?:[-•*]|\d+[.)])\s", l)) / n, 2),
        "triades_por_mil": round(1000 * len(_RE_TRIADE.findall(texto)) / n, 2),
        "alem_disso_por_mil": round(1000 * len(re.findall(r"(?:^|\n|\. )(?:Além disso|Ademais|Adicionalmente|Outrossim),", texto)) / n, 2),
    }
    alertas = []
    if variacao is not None and variacao < lim["variacao_frase_min"]:
        alertas.append(f"frases de tamanho parecido demais (variação {variacao}; humano costuma passar de {lim['variacao_frase_min']}). Alterne frase curta e longa.")
    for chave, teto in (("travessao_por_mil", "travessao_por_mil_max"), ("negrito_por_mil", "negrito_por_mil_max"),
                        ("topicos_por_mil", "topicos_por_mil_max"), ("triades_por_mil", "triades_por_mil_max"),
                        ("alem_disso_por_mil", "alem_disso_por_mil_max")):
        if ritmo[chave] > lim[teto]:
            alertas.append(f"{chave.replace('_', ' ')} = {ritmo[chave]} (teto {lim[teto]})")
    longos = [x for x in tam if x > lim.get("periodo_max_palavras", 60)]
    if longos:
        alertas.append(f"{len(longos)} período(s) com mais de {lim.get('periodo_max_palavras', 60)} palavras. Quebre.")
    baixo = sem_acento(texto.lower())
    for grupo in DESIGNACOES:
        usadas = [d for d in grupo if re.search(r"\b" + d + r"\b", baixo)]
        if len(usadas) > lim.get("designacoes_parte_max", 2):
            alertas.append(f"a mesma parte aparece com {len(usadas)} nomes ({', '.join(usadas)}). Use uma designação só.")
    # padrões de peso 1 só contam quando repetem
    conta: dict[str, int] = {}
    for a in achados:
        conta[a["id"]] = conta.get(a["id"], 0) + 1
    contam = [a for a in achados if a["peso"] > 1 or conta[a["id"]] >= 3]
    pontos = sum(a["peso"] for a in contam) + 2 * len(alertas)
    qa = [a for a in contam if a["categoria"] in CATEGORIAS_QA and a["peso"] >= 2]
    return {"nota_por_mil": round(1000 * pontos / n, 1), "achados": achados, "ritmo": ritmo, "alertas": alertas,
            "impede_protocolar": len(qa), "marcas_de_estilo": len(contam) - len(qa),
            "citacoes_ignoradas": len(_RE_CITACAO.findall(original)), "paragrafos": len(paragrafos(texto))}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("arquivo")
    ap.add_argument("--perfil", help="pasta da versão do perfil (ou perfil.json)")
    ap.add_argument("--registro", default="peca")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    with open(a.arquivo, encoding="utf-8") as fh:
        texto = fh.read()
    r = detectar(texto, calibrar_limites(carregar_padroes(), a.perfil, a.registro), preferidas_do_perfil(a.perfil))
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return 0
    print(f"Impede protocolar: {r['impede_protocolar']} | marcas de estilo: {r['marcas_de_estilo']} | "
          f"alertas de ritmo: {len(r['alertas'])} | {r['ritmo']['palavras']} palavras")
    print(f"(índice para comparar versões do mesmo texto, não é nota de detector: {r['nota_por_mil']} por mil)")
    for al in r["alertas"]:
        print(f"RITMO: {al}")
    for x in sorted(r["achados"], key=lambda x: (-x["peso"], x["linha"])):
        print(f"L{x['linha']} [{x['categoria']}/{x['id']}, peso {x['peso']}] “{x['trecho']}” → {x['sugestao']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
