"""Funções comuns das skills de escrita (só biblioteca padrão do Python 3.9+).

Este arquivo é copiado igual em cada skill que precisa dele, para a skill funcionar instalada sozinha.
A cópia-mestra fica em skills/escrita-mapear-estilo/scripts/estilo_comum.py; `ferramentas/sincronizar_comum.py`
espalha as cópias e `tests/test_sincronia.py` falha se alguma divergir.

O que tem aqui:
- `anonimizar(texto)`: troca identificadores por marcadores ([CPF], [NOME], [PROCESSO]...). É heurística:
  reduz o risco, não zera. Nome incomum no meio de frase pode passar.
- `frases`, `paragrafos`, `palavras`: cortes simples de texto em PT-BR.
"""
from __future__ import annotations

import re
import sys
import unicodedata

# Console do Windows (cp1252) quebra com acento e seta; `python -I` ignora PYTHONIOENCODING.
for _fluxo in (sys.stdout, sys.stderr):
    try:
        _fluxo.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

# ── Anonimização ────────────────────────────────────────────────────────────────────────────────────────

_MAI = "A-ZÀ-ÖØ-Ý"
_MIN = "a-zß-öø-ÿ"

_REGRAS: list[tuple[str, re.Pattern[str]]] = [
    ("[EMAIL]", re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")),
    ("[URL]", re.compile(r"\bhttps?://\S+|\bwww\.\S+", re.I)),
    # Número CNJ: NNNNNNN-DD.AAAA.J.TR.OOOO
    ("[PROCESSO]", re.compile(r"\b\d{7}-?\d{2}\.?\d{4}\.?\d\.?\d{2}\.?\d{4}\b")),
    ("[CNPJ]", re.compile(r"\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}\b")),
    ("[CPF]", re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b|\b\d{11}\b")),
    ("[OAB]", re.compile(r"\bOAB\s*[/-]?\s*[A-Z]{2}\s*(?:n[º°o.]*\s*)?\d[\d.]*\b|\bOAB\s*(?:n[º°o.]*\s*)?\d[\d.]*\s*/?\s*[A-Z]{2}\b", re.I)),
    ("[RG]", re.compile(r"\bRG\s*(?:n[º°o.]*\s*)?[\d.\-xX]{5,}\b", re.I)),
    ("[CEP]", re.compile(r"\b\d{5}-\d{3}\b")),
    ("[TELEFONE]", re.compile(r"(?:\+?55\s*)?\(?\b\d{2}\)?\s*9?\d{4}[-\s]?\d{4}\b")),
    ("[VALOR]", re.compile(r"R\$\s*[\d.]+(?:,\d{2})?")),
    ("[DATA]", re.compile(r"\b\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}\b|\b\d{1,2}º?\s+de\s+(?:janeiro|fevereiro|março|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)\s+de\s+\d{4}\b", re.I)),
    # Identificador de julgado: REsp 1.234.567/SP, HC nº 123, Tema 1.234, Súmula 7
    ("[JULGADO]", re.compile(r"\b(?:REsp|AREsp|AgRg|AgInt|EDcl|EREsp|HC|RHC|RE|ARE|AI|MS|RMS|ADI|ADC|ADO|ADPF|Rcl|RR|AIRR|Ap(?:elação)?(?:\s+Cível)?|AgIn|Tema|Súmula(?:\s+Vinculante)?)\s*(?:n[º°o.]*\s*)?\d[\d.]*(?:/[A-Z]{2})?", re.I)),
    # Razão social: "Construtora Horizonte Ltda.", "Banco Alfa S.A."
    ("[EMPRESA]", re.compile(rf"\b(?:[{_MAI}][\w&.-]*[ \t]+){{1,5}}(?:Ltda|LTDA|S\.?A|S/A|EIRELI|ME|EPP|SLU)\b\.?")),
    # Endereço: Rua/Av./Alameda ... nº 123 (ou sem número, até a vírgula)
    ("[ENDERECO]", re.compile(rf"\b(?:Rua|R\.|Avenida|Av\.|Alameda|Al\.|Travessa|Rodovia|Estrada|Praça)\s+[{_MAI}{_MIN}0-9 .'-]{{2,60}}?(?:,?\s*(?:n[º°o.]*\s*)?\d+[A-Za-z]?\b|(?=,))")),
]

# Nome depois de tratamento ou papel processual: "Dra. Maria Souza", "autor João da Silva", "Cliente Fulana"
_GATILHO_NOME = r"(?i:(?:Dr|Dra|Sr|Sra|Srta|Exmo|Exma|Min|Des|Rel)\.?|Doutor[a]?|Senhor[a]?|Ministr[oa]|Desembargador[a]?|Relator[a]?|Ju[ií]z[a]?|autor[a]?|r[ée]u|r[ée]|requerente|requerid[oa]|exequente|executad[oa]|agravante|agravad[oa]|apelante|apelad[oa]|reclamante|reclamad[oa]|cliente|advogad[oa]|testemunha)"
_NOME = rf"[{_MAI}][{_MIN}]+(?:[ \t]+(?:d[aeo]s?[ \t]+|e[ \t]+)?[{_MAI}][{_MIN}]+){{0,5}}"
_RE_NOME_APOS = re.compile(rf"\b({_GATILHO_NOME}(?:[ \t]+{_GATILHO_NOME})*)([ \t]+)({_NOME})")
# Duas ou mais palavras em CAIXA ALTA na mesma linha (qualificação de parte, nome de empresa)
_RE_CAIXA_ALTA = re.compile(rf"\b[{_MAI}]{{2,}}\.?(?:[ \t]+(?:D[AEO]S?[ \t]+|E[ \t]+)?[{_MAI}]{{2,}}\.?){{1,8}}")
# Se a sequência em caixa alta tem uma destas palavras, é título, endereçamento ou nome de peça: fica.
_PALAVRAS_DE_PECA = set("""EXCELENTÍSSIMO EXCELENTÍSSIMA SENHOR SENHORA DOUTOR DOUTORA JUIZ JUÍZA DESEMBARGADOR DESEMBARGADORA
MINISTRO MINISTRA PRESIDENTE VARA CÍVEL CRIMINAL FEDERAL TRABALHO JUIZADO COMARCA TRIBUNAL JUSTIÇA SUPERIOR SUPREMO FORO
REGIONAL CENTRAL AÇÃO RECURSO APELAÇÃO AGRAVO EMBARGOS CONTESTAÇÃO RÉPLICA CONTRARRAZÕES RAZÕES PETIÇÃO INICIAL
MANDADO SEGURANÇA HABEAS CORPUS EXECUÇÃO CUMPRIMENTO SENTENÇA FATOS FATO DIREITO PEDIDOS PEDIDO MÉRITO PRELIMINAR
PRELIMINARES SÍNTESE TUTELA URGÊNCIA PROVAS COMPETÊNCIA GRATUIDADE CAUSA VALOR CONCLUSÃO TEMPESTIVIDADE CABIMENTO
FUNDAMENTOS FUNDAMENTAÇÃO REQUERIMENTOS DECISÃO AGRAVADA REFORMA OBRIGAÇÃO FAZER COBRANÇA INDENIZAÇÃO DANOS MORAIS
MATERIAIS DESPEJO ALIMENTOS DIVÓRCIO INVENTÁRIO USUCAPIÃO TERMOS DEFERIMENTO NESTES INSTRUMENTO DECLARAÇÃO
ESPECIAL EXTRAORDINÁRIO ORDINÁRIO PROCESSO CPC CDC CLT""".split())


def _sub_caixa_alta(m: re.Match[str]) -> str:
    trecho = m.group(0)
    if any(w.strip(".") in _PALAVRAS_DE_PECA for w in trecho.split()):
        return trecho
    return "[NOME]"


# Palavras que aparecem com inicial maiúscula em texto jurídico sem ser nome de pessoa ou empresa.
LEXICO_MAIUSCULO = set("""Código Civil Processo Penal Defesa Consumidor Constituição Federal República Lei Leis Decreto Súmula
Superior Supremo Tribunal Tribunais Justiça Ministério Público Pública Fazenda Estado Estados União Município Municípios
Poder Judiciário Legislativo Executivo Vara Varas Cível Cíveis Criminal Comarca Juízo Juiz Juíza Juizado Especial
Desembargador Desembargadora Relator Relatora Ministro Ministra Turma Câmara Seção Plenário Órgão Regional Trabalho
Eleitoral Militar Receita Central Brasil Nacional Instituto Seguro Social Previdência Excelência Vossa Senhor Senhora
Doutor Doutora Excelentíssimo Excelentíssima Direito Direitos Civis Tributário Tributária Consolidação Leis Estatuto
Advocacia Ordem Advogados Conselho Secretaria Cartório Registro Imóveis Tabelionato Notas Protesto Títulos Junta Comercial
Defensoria Procuradoria Geral Autor Autora Réu Ré Requerente Requerido Requerida Doc Docs Id Anexo Tema Temas Recurso
Especial Extraordinário Agravo Instrumento Apelação Embargos Declaração Mandado Segurança Habeas Corpus Ação Ações Termos
Pede Deferimento Nestes Fatos Pedidos Mérito Preliminar Síntese Tutela Urgência Provas Valor Causa Dos Das Do Da De
Janeiro Fevereiro Março Abril Maio Junho Julho Agosto Setembro Outubro Novembro Dezembro""".split())
_RE_TITLE = re.compile(rf"(?<![{_MAI}{_MIN}])([{_MAI}][{_MIN}]+(?:[ \t]+(?:d[aeo]s?[ \t]+|e[ \t]+)?[{_MAI}][{_MIN}]+)+)")
_RE_INICIO_FRASE = re.compile(r"(?:^|[.!?:;]\s+|\n\s*|[\"“(]\s*)$")


def _sub_title(m: re.Match[str], texto: str) -> str:
    seq = m.group(1)
    ws = [w for w in re.split(r"[ \t]+", seq) if w[:1].isupper()]
    inicio = bool(_RE_INICIO_FRASE.search(texto[max(0, m.start() - 3):m.start()])) or m.start() == 0
    resto = ws[1:] if inicio else ws
    if all(w in LEXICO_MAIUSCULO for w in resto):
        return seq
    if inicio:
        return seq.split()[0] + " [NOME]"
    return "[NOME]"


def _sub_nome_apos(m: re.Match[str]) -> str:
    nome = [w for w in m.group(3).split() if w[:1].isupper()]
    if all(w in LEXICO_MAIUSCULO for w in nome):  # "Doutor Juiz de Direito" não é nome
        return m.group(0)
    return f"{m.group(1)}{m.group(2)}[NOME]"


def anonimizar(texto: str) -> str:
    """Troca identificadores por marcadores. Ordem importa: números antes de nomes."""
    out = texto
    for marcador, regex in _REGRAS:
        out = regex.sub(marcador, out)
    out = _RE_NOME_APOS.sub(_sub_nome_apos, out)
    out = _RE_CAIXA_ALTA.sub(_sub_caixa_alta, out)
    out = _RE_TITLE.sub(lambda m: _sub_title(m, out), out)
    return out


def possiveis_nomes(texto: str) -> list[str]:
    """Palavra com inicial maiúscula no meio da frase, fora do léxico jurídico: pode ser nome que escapou."""
    achados = []
    for m in re.finditer(rf"(?<=[{_MIN},;] )[{_MAI}][{_MIN}]{{2,}}", texto):
        if m.group(0) not in LEXICO_MAIUSCULO:
            achados.append(m.group(0))
    return achados


# ── Cortes de texto ─────────────────────────────────────────────────────────────────────────────────────

_ABREV = ["art", "arts", "inc", "incs", "al", "fls", "fl", "nº", "n", "dr", "dra", "sr", "sra", "exmo", "exma",
          "min", "des", "rel", "p", "pp", "ex", "etc", "cf", "c.c", "c/c", "v.g", "i.e", "e.g", "id", "doc", "docs",
          "cap", "par", "parág", "tít", "ed", "vol", "j", "ap", "proc", "cpc", "cc", "cf"]
_RE_ABREV = re.compile(r"\b(" + "|".join(re.escape(a) for a in _ABREV) + r")\.", re.I)
_SENTINELA = "⁣"


def normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFC", texto).replace("\r\n", "\n").replace("\r", "\n")
    return re.sub(r"[ \t ]+", " ", texto)


def paragrafos(texto: str) -> list[str]:
    return [p.strip() for p in re.split(r"\n\s*\n|\n(?=\s*[-•*]\s)", normalizar(texto)) if p.strip()]


def frases(texto: str) -> list[str]:
    t = _RE_ABREV.sub(lambda m: m.group(1) + _SENTINELA, normalizar(texto))
    t = re.sub(r"(\d)\.(\d)", r"\1" + _SENTINELA + r"\2", t)
    partes = re.split(r"(?<=[.!?])\s+(?=[\"“(\[]?[A-ZÀ-Ý0-9])|\n+", t)
    return [p.replace(_SENTINELA, ".").strip() for p in partes if len(p.strip()) > 1]


_RE_PALAVRA = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ]+(?:[-'][A-Za-zÀ-ÖØ-öø-ÿ]+)*")


def palavras(texto: str) -> list[str]:
    return _RE_PALAVRA.findall(texto)


def sem_acento(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
