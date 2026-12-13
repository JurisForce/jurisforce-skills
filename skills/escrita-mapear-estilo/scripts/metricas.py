#!/usr/bin/env python3
"""Métricas de estilo (estilometria simples) calculadas localmente, sem IA.

Uso:
  python -I metricas.py trabalho.jsonl --saida metricas.json        # por registro (peca, conversa, email...)
  python -I metricas.py --texto arquivo.txt                          # um texto solto (usado pelo avaliador)

O que mede (por registro):
- frases: média, desvio, p10/p50/p90 e variação (desvio/média: texto humano varia mais que texto de IA);
- parágrafos: frases por parágrafo; uso de tópicos e de negrito;
- vocabulário: MATTR (riqueza lexical em janela de 100 palavras);
- pontuação por mil palavras: travessão, ponto e vírgula, dois-pontos, parênteses, exclamação, reticências;
- marcas jurídicas: pronome de tratamento, latinismo, forma de citar lei, pessoa verbal;
- expressões recorrentes: trigramas que aparecem em 2+ textos (sem marcadores, nomes ou números).
Nada aqui guarda frase inteira: só contagens e expressões curtas.
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import os
import re
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from estilo_comum import frases, palavras, paragrafos, sem_acento  # noqa: E402

VERSAO = 2  # muda quando o cálculo muda; o perfil grava em meta.metricas_versao para o diff não comparar coisas diferentes

STOP = set(sem_acento(w) for w in (
    "a o as os um uma uns umas de do da dos das em no na nos nas por pelo pela pelos pelas para pra com sem sob "
    "que se e ou mas como mais menos muito ja nao sim ao aos à às é ser foi são está estao isso isto esse essa este "
    "esta aquele aquela lhe lhes me te nos vos seu sua seus suas meu minha nosso nossa ele ela eles elas eu voce tu "
    "quando onde qual quais quem cujo cuja também so so ate até entre sobre apos após havia ha há tem ter sido"
).split())

# Palavras funcionais (sem acento): resistem à troca de assunto e marcam o autor (estilometria de Burrows).
FUNCIONAIS = ("de a o que e do da em um para com nao uma os no se na por mais as dos como mas ao ele das a seu sua ou "
              "quando muito nos ja eu tambem so pelo pela ate isso ela entre depois sem mesmo aos seus quem nas me esse "
              "eles voce essa num nem suas meu minha numa pelos elas qual nos lhe deles essas esses pelas este dele "
              "tu te vos lhes meus minhas teu tua teus tuas nosso nossa nossos nossas dela delas esta estes estas aquele "
              "aquela aqueles aquelas isto aquilo assim pois portanto ainda logo porem contudo todavia entao onde cujo cuja").split()
FUNCIONAIS = list(dict.fromkeys(FUNCIONAIS))


def freq_funcionais(tokens: list[str]) -> dict[str, float]:
    total = len(tokens) or 1
    c = collections.Counter(t for t in tokens if t in set(FUNCIONAIS))
    return {w: round(1000 * c[w] / total, 3) for w in FUNCIONAIS}


def perfil_funcionais(textos: list[str]) -> dict:
    """Frequência das palavras funcionais no corpus inteiro do autor (por mil palavras)."""
    tokens = [sem_acento(w.lower()) for t in textos for w in palavras(t)]
    if len(tokens) < 100:
        return {}
    return {"palavras": len(tokens), "media_por_mil": freq_funcionais(tokens)}


def delta_burrows(texto: str, ref: dict, topo: int = 25) -> float | None:
    """Distância nas palavras funcionais mais usadas pelo autor, inspirada no Delta de Burrows.

    O Delta clássico divide pelo desvio entre textos do autor, que é instável com poucos textos curtos (testamos:
    não separa estilos abaixo de ~1.000 palavras). Aqui o desvio é o ruído esperado de contagem (Poisson) para o
    tamanho do rascunho. Menor = mais perto; perto de 1 = diferença do tamanho do acaso. Serve para comparar
    versões e perfis entre si, não como nota absoluta."""
    if not ref or not ref.get("media_por_mil"):
        return None
    media = ref["media_por_mil"]
    toks = [sem_acento(w.lower()) for w in palavras(texto)]
    if len(toks) < 50:
        return None
    v = freq_funcionais(toks)
    usadas = sorted(media, key=lambda w: -media[w])[:topo]
    return round(statistics.mean(abs(v[w] - media[w]) / math.sqrt(1000 * max(media[w], 1.0) / len(toks)) for w in usadas), 2)


CONECTIVOS = [
    "ademais", "outrossim", "destarte", "dessarte", "portanto", "contudo", "todavia", "entretanto", "no entanto",
    "assim", "nesse sentido", "neste sentido", "com efeito", "por conseguinte", "isto posto", "diante do exposto",
    "ante o exposto", "pelo exposto", "dessa forma", "desse modo", "logo", "ainda", "além disso", "por fim",
    "inclusive", "ou seja", "isto é", "de fato", "à evidência", "data venia", "com a devida vênia",
]
LATINISMOS = ["data venia", "in casu", "ex vi", "ad cautelam", "in verbis", "fumus boni iuris", "periculum in mora",
              "ipsis litteris", "ex officio", "ab initio", "inaudita altera pars", "mutatis mutandis", "sub judice",
              "a quo", "ad quem", "erga omnes", "inter partes", "venire contra factum proprium", "ultra petita",
              "extra petita", "citra petita", "lato sensu", "stricto sensu", "habeas corpus", "pacta sunt servanda"]
TRATAMENTO = {"vossa excelencia": r"\bvossa excel[eê]ncia\b", "v. exa.": r"\bv\.\s?exa?\.", "mm. juizo": r"\bmm\.?\s?ju[ií]zo\b",
              "douto juizo": r"\bdouto ju[ií]zo\b", "nobre julgador": r"\bnobre julgador", "e. tribunal": r"\be\.\s?tribunal\b"}
CITA_LEI = {
    "art_da_lei": r"\bart(?:igo)?s?\.?\s*\S+\s+d[ao]\s+(?:Lei|Código|CPC|CC|CF|CDC|CLT|Constitui)",
    "lei_art": r"\bLei\s+(?:n[º°.]?\s*)?\S+,\s*art",
    "sigla_codigo": r"\bd[oa]\s+(?:CPC|CC|CDC|CLT|CTN|CP|CPP|CF|ECA)\b",
    "codigo_por_extenso": r"\bd[oa]\s+Código\s+(?:de\s+Processo|Civil|de\s+Defesa|Tributário|Penal)",
    "caput_paragrafo": r"\bcaput\b|§\s*\S+",
}
PESSOA = {
    "primeira_singular": r"\b(?:eu|requeiro|entendo|peço|sustento|defendo)\b",
    "primeira_plural": r"\b(?:nós|requeremos|entendemos|pedimos|sustentamos)\b",
    "terceira_parte": r"\b(?:o autor|a autora|o requerente|a requerente|a ré|o réu|a parte autora|a reclamante|o reclamante|a exequente|o exequente)\b",
    "impessoal": r"\b(?:requer-se|pugna-se|cumpre|impõe-se|verifica-se|observa-se|nota-se)\b",
}


def _por_mil(n: int, total: int) -> float:
    return round(1000 * n / total, 2) if total else 0.0


def mattr(tokens: list[str], janela: int = 100) -> float:
    if len(tokens) < janela:
        return round(len(set(tokens)) / len(tokens), 3) if tokens else 0.0
    cont = collections.Counter(tokens[:janela])
    soma = len(cont)
    for i in range(janela, len(tokens)):
        cont[tokens[i]] += 1
        saiu = tokens[i - janela]
        cont[saiu] -= 1
        if cont[saiu] == 0:
            del cont[saiu]
        soma += len(cont)
    return round(soma / (len(tokens) - janela + 1) / janela, 3)


def _percentil(v: list[int], p: float) -> float:
    if not v:
        return 0.0
    s = sorted(v)
    k = (len(s) - 1) * p
    lo, hi = math.floor(k), math.ceil(k)
    return float(s[lo] if lo == hi else s[lo] + (s[hi] - s[lo]) * (k - lo))


def eh_prosa(paragrafo: str) -> bool:
    """Título, endereçamento, assinatura e linha solta não entram na medida de frase."""
    ws = palavras(paragrafo)
    if len(ws) < 4:
        return False
    maiusc = sum(1 for w in ws if w.isupper() and len(w) > 1)
    if maiusc / len(ws) > 0.6:
        return False
    return bool(re.search(r"[.!?;:)]\s*$", paragrafo.strip()))


def metricas_de_textos(textos: list[str]) -> dict:
    tam_frases: list[int] = []
    frases_por_par: list[int] = []
    todo = "\n\n".join(textos)
    tokens = [sem_acento(w.lower()) for w in palavras(todo)]
    total = len(tokens)
    for t in textos:
        for p in paragrafos(t):
            if not eh_prosa(p):
                continue
            fs = frases(p)
            frases_por_par.append(len(fs))
            tam_frases.extend(len(palavras(f)) for f in fs if palavras(f))
    media = statistics.mean(tam_frases) if tam_frases else 0.0
    dp = statistics.pstdev(tam_frases) if len(tam_frases) > 1 else 0.0
    baixo = sem_acento(todo.lower())

    def conta(rx: str) -> int:
        return len(re.findall(rx, todo, flags=re.I))

    linhas = todo.splitlines()
    topicos = sum(1 for l in linhas if re.match(r"\s*(?:[-•*]|\d+[.)]|[a-z]\))\s", l))
    return {
        "textos": len(textos),
        "palavras": total,
        "frase": {
            "media": round(media, 1), "desvio": round(dp, 1), "variacao": round(dp / media, 2) if media else 0.0,
            "p10": _percentil(tam_frases, .1), "p50": _percentil(tam_frases, .5), "p90": _percentil(tam_frases, .9),
        },
        "paragrafo": {"frases_media": round(statistics.mean(frases_por_par), 1) if frases_por_par else 0.0,
                      "topicos_por_mil": _por_mil(topicos, total),
                      "negrito_por_mil": _por_mil(len(re.findall(r"\*\*[^*]+\*\*", todo)), total)},
        "mattr": mattr(tokens),
        "pontuacao_por_mil": {
            "travessao": _por_mil(conta(r"—|\s–\s"), total), "ponto_e_virgula": _por_mil(conta(r";"), total),
            "dois_pontos": _por_mil(conta(r":"), total), "parenteses": _por_mil(conta(r"\("), total),
            "exclamacao": _por_mil(conta(r"!"), total), "reticencias": _por_mil(conta(r"\.\.\.|…"), total),
            "aspas": _por_mil(conta(r"[\"“”]") // 2, total),
        },
        "conectivos_por_mil": {c: _por_mil(len(re.findall(r"\b" + re.escape(sem_acento(c)) + r"\b", baixo)), total)
                               for c in CONECTIVOS if re.search(r"\b" + re.escape(sem_acento(c)) + r"\b", baixo)},
        "latinismos_por_mil": {c: _por_mil(baixo.count(sem_acento(c)), total) for c in LATINISMOS if sem_acento(c) in baixo},
        "tratamento_por_mil": {k: _por_mil(conta(rx), total) for k, rx in TRATAMENTO.items() if conta(rx)},
        "citacao_lei_por_mil": {k: _por_mil(conta(rx), total) for k, rx in CITA_LEI.items() if conta(rx)},
        "pessoa_verbal_por_mil": {k: _por_mil(conta(rx), total) for k, rx in PESSOA.items()},
        "funcionais": perfil_funcionais(textos),
        "expressoes_recorrentes": expressoes(textos),
    }


def expressoes(textos: list[str], minimo_textos: int = 2, topo: int = 30) -> list[str]:
    """Trigramas que aparecem em pelo menos `minimo_textos` textos. Sem marcadores nem só palavras vazias."""
    em_quantos: collections.Counter[str] = collections.Counter()
    for t in textos:
        limpo = re.sub(r"\[[A-Z]+\]", " | ", t)
        vistos = set()
        for trecho in re.split(r"[|.;:!?\n()\"“”]", limpo):
            ws = [w.lower() for w in palavras(trecho)]
            for i in range(len(ws) - 2):
                tri = ws[i:i + 3]
                if all(sem_acento(w) in STOP for w in tri) or any(len(w) < 2 for w in tri):
                    continue
                if sem_acento(tri[0]) in STOP and sem_acento(tri[2]) in STOP:
                    continue
                vistos.add(" ".join(tri))
        em_quantos.update(vistos)
    minimo = minimo_textos if len(textos) >= minimo_textos else 1
    return [e for e, n in em_quantos.most_common(topo * 3) if n >= minimo][:topo]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entrada", nargs="?", help="trabalho.jsonl do coletar.py")
    ap.add_argument("--texto", help="arquivo de texto solto")
    ap.add_argument("--saida")
    a = ap.parse_args(argv)
    if a.texto:
        with open(a.texto, encoding="utf-8") as fh:
            res = metricas_de_textos([fh.read()])
    elif a.entrada:
        por_reg: dict[str, list[str]] = collections.defaultdict(list)
        with open(a.entrada, encoding="utf-8") as fh:
            for linha in fh:
                r = json.loads(linha)
                por_reg[r["registro"]].append(r["texto"])
        res = {reg: metricas_de_textos(ts) for reg, ts in sorted(por_reg.items())}
    else:
        ap.error("informe o trabalho.jsonl ou --texto")
    out = json.dumps(res, ensure_ascii=False, indent=2)
    if a.saida:
        with open(a.saida, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(out + "\n")
    else:
        print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
