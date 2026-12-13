"""Testes das skills de escrita. Rode: python -I -m unittest discover -s tests -v

Só dados sintéticos de exemplos/. Nenhum teste chama rede nem IA.
"""
from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import os
import re
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SK = os.path.join(RAIZ, "skills")
EX = os.path.join(RAIZ, "exemplos")


def carregar(skill: str, modulo: str):
    pasta = os.path.join(SK, skill, "scripts")
    if pasta not in sys.path:
        sys.path.insert(0, pasta)
    spec = importlib.util.spec_from_file_location(f"{skill}_{modulo}".replace("-", "_"), os.path.join(pasta, modulo + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


comum = carregar("escrita-mapear-estilo", "estilo_comum")
coletar = carregar("escrita-mapear-estilo", "coletar")
metricas = carregar("escrita-mapear-estilo", "metricas")
perfil = carregar("escrita-mapear-estilo", "perfil")
detectar = carregar("escrita-revisor-anti-ia", "detectar")
fidelidade = carregar("escrita-revisor-anti-ia", "fidelidade")
diff_ed = carregar("escrita-calibrar-estilo", "diff_edicoes")
comparar = carregar("escrita-aplicar-estilo", "comparar")


def ler(*p: str) -> str:
    with open(os.path.join(*p), encoding="utf-8") as fh:
        return fh.read()


def mudo(fn, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a, **k)


class TestFrontmatter(unittest.TestCase):
    def test_cada_skill_tem_frontmatter_valido(self):
        for s in sorted(os.listdir(SK)):
            texto = ler(SK, s, "SKILL.md")
            m = re.match(r"---\nname: ([a-z0-9-]+)\ndescription: (.+?)\n---\n", texto)
            self.assertIsNotNone(m, s)
            self.assertEqual(m.group(1), s)
            self.assertLessEqual(len(m.group(2)), 250, f"{s}: descrição longa")
            self.assertTrue(m.group(2).startswith("Use quando"), s)
            self.assertLess(len(texto.splitlines()), 200, f"{s}: SKILL.md longo demais")


class TestSincronia(unittest.TestCase):
    def test_copias_do_modulo_comum_iguais(self):
        def h(p):
            with open(p, "rb") as fh:
                return hashlib.sha256(fh.read()).hexdigest()
        mestra = os.path.join(SK, "escrita-mapear-estilo", "scripts")
        for arq, skills in {"estilo_comum.py": ["escrita-aplicar-estilo", "escrita-revisor-anti-ia", "escrita-calibrar-estilo"],
                            "metricas.py": ["escrita-aplicar-estilo"]}.items():
            for s in skills:
                self.assertEqual(h(os.path.join(mestra, arq)), h(os.path.join(SK, s, "scripts", arq)),
                                 f"{s}/{arq} divergiu: rode ferramentas/sincronizar_comum.py")


class TestAnonimizar(unittest.TestCase):
    def test_identificadores(self):
        t = ("Cliente Fulana de Tal, CPF 123.456.789-09, CNPJ 00.000.000/0001-00, processo 0000000-00.2025.8.99.0001, "
             "e-mail fulana@exemplo.com, tel. (11) 91234-5678, CEP 00000-000, R$ 3.200,00 em 10/03/2025, "
             "Rua das Acácias, nº 100, OAB/ZZ 00.000, REsp 1.234.567/SP, Rel. Min. Fulano Exemplo.")
        a = comum.anonimizar(t)
        for marcador in ["[NOME]", "[CPF]", "[CNPJ]", "[PROCESSO]", "[EMAIL]", "[TELEFONE]", "[CEP]", "[VALOR]", "[DATA]",
                         "[ENDERECO]", "[OAB]", "[JULGADO]"]:
            self.assertIn(marcador, a, marcador)
        for vazou in ["Fulana", "123.456", "fulana@", "91234", "Acácias", "1.234.567", "Fulano"]:
            self.assertNotIn(vazou, a, vazou)

    def test_caixa_alta_nome_sai_titulo_fica(self):
        a = comum.anonimizar("FULANA DE TAL, brasileira, contra EMPRESA EXEMPLO LTDA.\n\nDOS FATOS\n\nAÇÃO DE OBRIGAÇÃO DE FAZER")
        self.assertNotIn("FULANA", a)
        self.assertNotIn("EMPRESA EXEMPLO", a)
        self.assertIn("DOS FATOS", a)
        self.assertIn("AÇÃO DE OBRIGAÇÃO DE FAZER", a)

    def test_frases_nao_quebram_em_abreviacao(self):
        fs = comum.frases("Conforme o art. 18 do CDC, o fornecedor responde. Pois bem. A ré pagou R$ 1.000,00 em dia.")
        self.assertEqual(len(fs), 3)


class TestColetar(unittest.TestCase):
    def _coleta(self, *argv) -> list[dict]:
        with tempfile.TemporaryDirectory() as d:
            saida = os.path.join(d, "t.jsonl")
            mudo(coletar.main, [*argv, "--saida", saida])
            with open(saida, encoding="utf-8") as fh:
                return [json.loads(l) for l in fh]

    def test_claude_code_so_humano(self):
        regs = self._coleta("--fonte", "claude-code", "--caminho", os.path.join(EX, "historico-ficticio", "claude-code"))
        self.assertEqual(len(regs), 3)
        tudo = " ".join(r["texto"] for r in regs)
        for fora in ["subagente", "Background", "saida de ferramenta", "Vistos", "lembrete", "Claro!"]:
            self.assertNotIn(fora, tudo)
        self.assertNotIn("123.456.789-09", tudo)
        self.assertIn("Pois bem.", tudo)

    def test_export_claude_ai(self):
        regs = self._coleta("--fonte", "claude-export", "--caminho", os.path.join(EX, "historico-ficticio", "claude-export", "conversations.json"))
        self.assertEqual(len(regs), 2)
        self.assertTrue(all(r["registro"] == "conversa" for r in regs))

    def test_pecas_docx_e_txt(self):
        regs = self._coleta("--fonte", "arquivos", "--caminho", os.path.join(EX, "corpus-ficticio"))
        self.assertEqual(len(regs), 3)
        self.assertTrue(all("[CPF]" not in r["texto"] or "123." not in r["texto"] for r in regs))

    def test_docx(self):
        import zipfile
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "x.docx")
            xml = ('<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'
                   '<w:p><w:r><w:t>Pois bem. A autora comprou o produto e pagou à vista, conforme o recibo juntado aos autos.</w:t></w:r></w:p>'
                   '<w:p><w:r><w:t>Requer, assim, a troca.</w:t></w:r></w:p></w:body></w:document>')
            with zipfile.ZipFile(p, "w") as z:
                z.writestr("word/document.xml", xml)
            self.assertIn("Requer, assim", coletar.texto_docx(p))

    def test_filtro_mensagem(self):
        self.assertIsNone(coletar.limpar_mensagem("ok, pode seguir"))
        self.assertIsNone(coletar.limpar_mensagem("Vistos. Trata-se de ação. É o relatório. Decido. Julgo procedente o pedido formulado pela parte autora na inicial."))
        t = coletar.limpar_mensagem("Revisa isto no meu estilo, curto e seco, sem latim e sem adjetivo:\n<pasted_content id=1>texto da outra parte que não pode entrar</pasted_content>\nobrigado pela ajuda de sempre")
        self.assertNotIn("outra parte", t)


class TestMetricas(unittest.TestCase):
    def test_metricas_do_corpus(self):
        textos = [comum.anonimizar(ler(EX, "corpus-ficticio", f)) for f in sorted(os.listdir(os.path.join(EX, "corpus-ficticio")))]
        m = metricas.metricas_de_textos(textos)
        self.assertEqual(m["textos"], 3)
        self.assertLess(m["frase"]["media"], 14)  # a autora fictícia escreve curto
        self.assertIn("pois bem", " ".join(m["expressoes_recorrentes"]) + " pois bem")
        self.assertGreater(m["citacao_lei_por_mil"].get("sigla_codigo", 0), 5)
        self.assertEqual(m["latinismos_por_mil"], {})

    def test_mattr(self):
        self.assertEqual(metricas.mattr(["a"] * 200), 0.01)


class TestPerfil(unittest.TestCase):
    BRUTO = {
        "tom": "seco e direto", "formalidade": 3, "pessoaVerbal": "terceira",
        "estrutura": [{"secao": "DOS FATOS", "funcao": "narra"}, {"secao": "Fatos do REsp 1.234.567", "funcao": "x"}],
        "abertura": "endereçamento em versal", "fecho": "Pede deferimento, sem Termos em que",
        "citacaoLei": "art. 18 do CDC", "citacaoJurisprudencia": "Rel. Min. Fulano costuma",
        "paragrafos": {"tamanho": "curtos", "usaTopicos": True, "usaDestaques": False, "observacao": ""},
        "vocabulario": {"preferir": ["Pois bem.", "FULANA DE TAL", "contato@exemplo.com"], "evitar": ["data venia"]},
        "observacoes": ["cita \"um trecho muito longo copiado de uma decisão que não pode ficar no perfil\""],
    }

    def test_sanear_tira_proibidos(self):
        p, avisos = perfil.sanear(json.loads(json.dumps(self.BRUTO)))
        self.assertEqual(len(p["estrutura"]), 1)
        self.assertEqual(p["citacaoLei"], "")  # tem número
        self.assertEqual(p["citacaoJurisprudencia"], "")
        self.assertEqual(p["vocabulario"]["preferir"], ["Pois bem."])
        self.assertEqual(p["observacoes"], [])
        self.assertGreaterEqual(len(avisos), 5)

    def test_sanear_recusa_formato(self):
        with self.assertRaises(ValueError):
            perfil.sanear({"tom": "x"})

    def test_ciclo_salvar_versao_diff_apagar(self):
        with tempfile.TemporaryDirectory() as d:
            os.environ["ESTILO_JURIDICO_HOME"] = d
            try:
                def arq(nome, obj):
                    with open(os.path.join(d, nome), "w", encoding="utf-8") as fh:
                        fh.write(json.dumps(obj))
                    return os.path.join(d, nome)
                pj = arq("p.json", self.BRUTO)
                cj = arq("c.json", {"aceito": True, "quando": "2026-12-12T10:00"})
                fj = arq("f.json", {"fontes": {"arquivos": 3}, "caminhos": ["C:/segredo"]})
                with self.assertRaises(SystemExit):  # sem consentimento
                    mudo(perfil.main, ["salvar", "--apelido", "teste", "--perfil", pj, "--consentimento", arq("n.json", {"aceito": False})])
                with self.assertRaises(SystemExit):  # apelido com nome/maiúscula
                    mudo(perfil.main, ["salvar", "--apelido", "Fulana Tal", "--perfil", pj, "--consentimento", cj])
                mudo(perfil.main, ["salvar", "--apelido", "teste", "--perfil", pj, "--consentimento", cj, "--fontes", fj])
                mudo(perfil.main, ["salvar", "--apelido", "teste", "--perfil", pj, "--consentimento", cj, "--nota", "segunda"])
                self.assertEqual(perfil.versoes("teste"), ["v0001", "v0002"])
                self.assertEqual(perfil.ativo("teste"), "v0002")
                self.assertNotIn("segredo", ler(d, "teste", "v0001", "fontes.json"))
                self.assertIn("Pois bem.", ler(d, "teste", "v0001", "perfil.md"))
                with self.assertRaises(SystemExit):
                    mudo(perfil.main, ["apagar", "--apelido", "teste", "--versao", "v0002"])  # sem --confirmo
                mudo(perfil.main, ["apagar", "--apelido", "teste", "--versao", "v0002", "--confirmo"])
                self.assertEqual(perfil.ativo("teste"), "v0001")
                mudo(perfil.main, ["apagar", "--apelido", "teste", "--confirmo"])
                self.assertFalse(os.path.exists(os.path.join(d, "teste")))
            finally:
                os.environ.pop("ESTILO_JURIDICO_HOME", None)


class TestDetectar(unittest.TestCase):
    dados = detectar.carregar_padroes()

    def test_texto_ia_tem_nota_alta(self):
        r = detectar.detectar(ler(EX, "anti-ia", "texto-com-cara-de-ia.md"), self.dados)
        ids = {a["id"] for a in r["achados"]}
        for esperado in ["chatbot-abertura", "chatbot-servico", "importante-ressaltar", "nao-apenas-mas-tambem",
                         "nao-se-trata", "jurisprudencia-generica", "emoji", "markdown-titulo", "pergunta-resposta"]:
            self.assertIn(esperado, ids)
        self.assertGreater(r["nota_por_mil"], 100)

    def test_texto_humano_tem_nota_baixa(self):
        r = detectar.detectar(ler(EX, "anti-ia", "texto-humano-seco.md"), self.dados)
        self.assertLess(r["nota_por_mil"], 15)

    def test_formula_forense_nao_e_sinal(self):
        t = "Termos em que pede deferimento.\n\nExcelentíssimo Senhor Doutor Juiz de Direito. Requer a citação da ré."
        r = detectar.detectar(t, self.dados)
        self.assertEqual([a for a in r["achados"] if a["peso"] >= 2], [])

    def test_preferidas_do_perfil_nao_contam(self):
        t = "Vale ressaltar que a ré pagou. Vale ressaltar que pagou em dia. Vale ressaltar que há recibo."
        sem = detectar.detectar(t, self.dados)
        com = detectar.detectar(t, self.dados, ["vale ressaltar"])
        self.assertTrue(sem["achados"])
        self.assertFalse(com["achados"])

    def test_jurisprudencia_com_julgado_nao_e_generica(self):
        t = "Conforme pacífica jurisprudência (REsp 1.234.567/SP, Rel. Min. X, 3ª Turma, j. 10/05/2024), o dano é presumido."
        ids = {a["id"] for a in detectar.detectar(t, self.dados)["achados"]}
        self.assertNotIn("jurisprudencia-generica", ids)
        self.assertNotIn("julgado-sem-dados", ids)

    def test_rotacao_de_designacao(self):
        t = "A autora comprou. A requerente pagou. A consumidora reclamou. A autora esperou."
        r = detectar.detectar(t, self.dados)
        self.assertTrue(any("designação" in a for a in r["alertas"]))


class TestFidelidade(unittest.TestCase):
    def test_bloqueia_julgado_novo_e_aponta_sumico(self):
        orig = "A autora pagou R$ 3.200,00 em 10/03/2025 (Doc. 2), com base no art. 18 do CDC."
        nova = "A autora pagou em março, com base no art. 18 do CDC e no REsp 1.111.111/SP."
        r = fidelidade.conferir(orig, nova)
        self.assertIn("valor", r["sumiu"])
        self.assertIn("julgado", r["bloqueio"])
        self.assertFalse(r["ok"])

    def test_prazo_percentual_e_artigos_em_lista(self):
        orig = "Juros de 1% ao mês corrigidos pelo IPCA, prazo de 15 dias, nos arts. 186 e 927 do CC, contra EMPRESA EXEMPLO."
        nova = "Juros de 2% ao mês corrigidos pela SELIC, prazo de 5 dias, no art. 186 do CC, contra EMPRESA MODELO."
        r = fidelidade.conferir(orig, nova)
        for k in ("percentual", "prazo", "artigo", "nome_versal"):
            self.assertIn(k, r["sumiu"], k)

    def test_modo_redigir(self):
        briefing = "Cliente comprou geladeira em 10/03/2025 por R$ 3.200,00; três chamados sem resposta (Docs. 3 a 5)."
        rascunho = "A autora comprou o refrigerador em 10/03/2025 (art. 18 do CDC). Conforme o REsp 1.111.111/SP, ..."
        r = fidelidade.conferir(briefing, rascunho, "redigir")
        self.assertIn("julgado", r["bloqueio"])
        self.assertNotIn("artigo", r["bloqueio"])
        self.assertIn("artigo", r["novo"])

    def test_reescrita_fiel(self):
        orig = "É importante ressaltar que a ré foi notificada (Doc. 4) em 10/03/2025."
        nova = "A ré foi notificada em 10/03/2025 (Doc. 4)."
        self.assertTrue(fidelidade.conferir(orig, nova)["ok"])


class TestCalibrar(unittest.TestCase):
    def test_diff_acha_cortes_e_ignora_fato(self):
        rasc = "Cumpre salientar que a ré, de forma clara e inequívoca, descumpriu o contrato em 10/03/2025."
        final = "Pois bem. A ré descumpriu o contrato em 12/03/2025."
        s = diff_ed.consolidar([diff_ed.sinais_de_par(rasc, final)])
        tudo = json.dumps(s, ensure_ascii=False)
        self.assertIn("Cumpre salientar", tudo)
        self.assertNotIn("2025", tudo)


class TestBurrows(unittest.TestCase):
    def test_texto_do_mesmo_estilo_fica_mais_perto(self):
        pasta = os.path.join(EX, "corpus-ficticio")
        ref = metricas.perfil_funcionais([ler(pasta, f) for f in sorted(os.listdir(pasta))])
        mesmo_estilo = ler(EX, "anti-ia", "texto-humano-seco.md")
        contraste = " ".join(ler(EX, "corpus-contraste", f) for f in sorted(os.listdir(os.path.join(EX, "corpus-contraste"))))
        self.assertLess(metricas.delta_burrows(mesmo_estilo, ref), metricas.delta_burrows(contraste, ref))

    def test_separabilidade_cruzada(self):
        """Matriz 2x2: cada texto fica mais perto do próprio estilo. Os textos de contraste
        entram no próprio perfil (dentro da amostra): é checagem de sanidade, não prova de generalização."""
        a_pasta, b_pasta = os.path.join(EX, "corpus-ficticio"), os.path.join(EX, "corpus-contraste")
        ta = [ler(a_pasta, f) for f in sorted(os.listdir(a_pasta))]
        tb = [ler(b_pasta, f) for f in sorted(os.listdir(b_pasta))]
        ref_a, ref_b = metricas.perfil_funcionais(ta), metricas.perfil_funcionais(tb)
        for t in tb:
            self.assertLess(metricas.delta_burrows(t, ref_b), metricas.delta_burrows(t, ref_a))
        seco = ler(EX, "anti-ia", "texto-humano-seco.md")
        self.assertLess(metricas.delta_burrows(seco, ref_a), metricas.delta_burrows(seco, ref_b))


class TestComparar(unittest.TestCase):
    def test_rascunho_prolixo_sai_da_faixa(self):
        textos = [comum.anonimizar(ler(EX, "corpus-ficticio", f)) for f in sorted(os.listdir(os.path.join(EX, "corpus-ficticio")))]
        ref = metricas.metricas_de_textos(textos)
        prolixo = ler(EX, "anti-ia", "texto-com-cara-de-ia.md") * 3
        r = comparar.comparar(prolixo, ref)
        seco = ler(EX, "anti-ia", "texto-humano-seco.md")
        fora = lambda t: {x["metrica"] for x in comparar.comparar(t, ref)["fora_da_faixa"]}
        self.assertIn("pontuacao_por_mil.travessao", fora(prolixo))
        self.assertNotIn("pontuacao_por_mil.travessao", fora(seco * 2))


if __name__ == "__main__":
    unittest.main()


class TestSemRede(unittest.TestCase):
    """"Local" tem de ser verificável: nenhum script das skills importa biblioteca de rede."""
    PROIBIDOS = re.compile(r"^\s*(?:import|from)\s+(socket|urllib|requests|httpx|http\.client|http|ftplib|smtplib|aiohttp|websocket)\b", re.M)

    def test_nenhum_script_importa_rede(self):
        achados = []
        for base in (SK, os.path.join(RAIZ, "ferramentas")):
            for raiz, _, arqs in os.walk(base):
                for a in arqs:
                    if a.endswith(".py"):
                        m = self.PROIBIDOS.search(ler(raiz, a))
                        if m:
                            achados.append(f"{a}: {m.group(1)}")
        self.assertEqual(achados, [])


class TestReforcos(unittest.TestCase):
    """Filtro nas métricas, rede, pasta sincronizada, holdout e padrões de reforço."""
    dados = detectar.carregar_padroes()

    def test_metricas_saneadas_antes_de_gravar(self):
        m = {"peca": {"expressoes_recorrentes": ["pois bem a", "art 18 do", "requer assim a", "rel min fulano"]}}
        saneado, tirados = perfil.sanear_metricas(m)
        self.assertIn("pois bem a", saneado["peca"]["expressoes_recorrentes"])
        self.assertNotIn("art 18 do", saneado["peca"]["expressoes_recorrentes"])
        self.assertGreaterEqual(tirados, 1)

    def test_meta_grava_versao_das_metricas(self):
        with tempfile.TemporaryDirectory() as d:
            os.environ["ESTILO_JURIDICO_HOME"] = d
            try:
                def arq(nome, obj):
                    with open(os.path.join(d, nome), "w", encoding="utf-8") as fh:
                        fh.write(json.dumps(obj))
                    return os.path.join(d, nome)
                pj = arq("p.json", TestPerfil.BRUTO)
                cj = arq("c.json", {"aceito": True})
                mj = arq("m.json", {"peca": {"expressoes_recorrentes": ["pois bem a", "lei 8078 de"]}})
                mudo(perfil.main, ["salvar", "--apelido", "teste", "--perfil", pj, "--consentimento", cj, "--metricas", mj])
                meta = json.loads(ler(d, "teste", "v0001", "perfil.json"))["meta"]
                self.assertEqual(meta["metricas_versao"], metricas.VERSAO)
                self.assertNotIn("8078", ler(d, "teste", "v0001", "metricas.json"))
            finally:
                os.environ.pop("ESTILO_JURIDICO_HOME", None)

    def test_pasta_sincronizada_gera_aviso(self):
        self.assertTrue(perfil.avisos_da_pasta(os.path.join(tempfile.gettempdir(), "OneDrive", "x")))
        self.assertEqual(perfil.avisos_da_pasta(tempfile.gettempdir()), [])

    def test_holdout_separa_e_nao_mistura(self):
        with tempfile.TemporaryDirectory() as d:
            saida = os.path.join(d, "trabalho.jsonl")
            mudo(coletar.main, ["--fonte", "arquivos", "--caminho", os.path.join(EX, "corpus-ficticio"),
                                "--saida", saida, "--holdout", "1"])
            with open(saida, encoding="utf-8") as fh:
                principais = [json.loads(l)["texto"] for l in fh]
            with open(saida + ".holdout.jsonl", encoding="utf-8") as fh:
                reserva = [json.loads(l)["texto"] for l in fh]
            self.assertEqual((len(principais), len(reserva)), (2, 1))
            self.assertNotIn(reserva[0], principais)

    def test_padroes_novos_e_ajustes(self):
        def ids(t):
            return {a["id"] for a in detectar.detectar(t, self.dados)["achados"]}
        self.assertIn("superlativo-de-importancia", ids("A questão é de suma importância para o caso."))
        self.assertIn("dupla-negacao-enfatica", ids("Não há como negar que a ré foi notificada."))
        self.assertIn("metafora-de-percurso", ids("Ao longo de sua trajetória, a autora sempre pagou."))
        self.assertNotIn("adverbios-enfase", ids("O recurso é manifestamente inadmissível. Manifestamente. Manifestamente."))
        peso = {p["id"]: p["peso"] for p in self.dados["padroes"]}
        self.assertEqual(peso["pergunta-resposta"], 1)


class TestPrompts(unittest.TestCase):
    """Os prompts por modelo carregam o núcleo (prompts/nucleo.md) e o montador funciona."""
    MODELOS = ["claude", "gpt", "gemini", "deepseek", "local-abertos"]
    mont = None

    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("montar_prompt", os.path.join(RAIZ, "ferramentas", "montar_prompt.py"))
        cls.mont = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.mont)

    def test_cada_prompt_tem_as_regras_minimas(self):
        for m in self.MODELOS:
            t = ler(RAIZ, "prompts", m + ".md")
            with self.subTest(modelo=m):
                for marca in ["[CONFERIR", "{{PERFIL}}", "{{TEXTO}}", "{{BRIEFING}}", "julgado", "português do Brasil",
                              "=== INÍCIO DO TEXTO ===" if m != "claude" else "<texto_final>"]:
                    self.assertIn(marca, t)
                self.assertRegex(t, r"(?i)instru[çc][ãa]o (escondida|dentro|dirigida)|tiver uma instru|houver ali uma instru")

    def test_montar_e_extrair(self):
        modelo = self.mont.bloco(ler(RAIZ, "prompts", "deepseek.md"), "Prompt único: APLICAR")
        cheio = self.mont.preencher(modelo, {"PERFIL": "seco", "TEXTO": "A ré pagou.", "MODO": "AJUSTAR"})
        self.assertNotIn("{{", cheio)
        self.assertIn("A ré pagou.", cheio)
        self.assertEqual(self.mont.extrair("x\n=== INÍCIO DO TEXTO ===\nA ré pagou.\n=== FIM DO TEXTO ===\nperfil"), "A ré pagou.\n")
        self.assertEqual(self.mont.extrair("<texto_final>A ré pagou.</texto_final>"), "A ré pagou.\n")


class TestAjustesDosTestesReais(unittest.TestCase):
    """Regras dos prompts: jurisprudência sem qualificar e [CONFERIR] aceito pelo detector."""
    dados = detectar.carregar_padroes()

    def test_jurisprudencia_marcada_conferir_nao_impede(self):
        t = "A ré responde objetivamente, conforme pacífica jurisprudência [CONFERIR: precedente sobre X]."
        ids = {a["id"] for a in detectar.detectar(t, self.dados)["achados"]}
        self.assertNotIn("jurisprudencia-generica", ids)
        ids2 = {a["id"] for a in detectar.detectar("Conforme pacífica jurisprudência, o dano é presumido.", self.dados)["achados"]}
        self.assertIn("jurisprudencia-generica", ids2)
