# Pesquisa: repositórios abertos de humanização de texto, voz e estilometria

Levantamento feito em 12/12/2026, só leitura, via `gh api` (README, LICENSE, árvore de arquivos e SKILL.md lidos pela API, sem clonar nada) e API da Wikipédia. Estrelas e datas são as que a API do GitHub devolveu nesse dia; os números de estrelas são aproximados e alguns parecem altos para a idade do repositório, então use-os só como ordem de grandeza.

Objetivo do levantamento: subsidiar um repo próprio de skills (formato SKILL.md) para advogados brasileiros, com três peças: mapeador de estilo a partir do histórico de peças, aplicador de estilo e revisor anti-IA em PT-BR. O foco é qualidade e voz do autor. Promessa de "passar em detector de IA" está fora do escopo e conta como ponto negativo.

Legenda de licença:
- **MIT / Apache-2.0**: compatível com reuso em repo nosso sob MIT ou Apache-2.0, desde que se mantenha o aviso de copyright e a licença do trecho copiado (Apache-2.0 também exige manter o NOTICE).
- **Sem LICENSE**: todos os direitos reservados. Mesmo quando o README diz "MIT" em texto, sem arquivo de licença o reuso é juridicamente duvidoso. Tratar como **só ideia**.
- **CC BY-SA 4.0** (Wikipédia): copyleft. Copiar texto obriga a licenciar o derivado sob CC BY-SA. **Só ideia**, reescrita com palavras nossas.
- **AGPL-3.0**: copyleft forte, alcança inclusive uso em rede. Incompatível com distribuir nosso código sob MIT/Apache. **Só ideia** e citação acadêmica.

---

## 1. Tabela geral

| # | Repositório / fonte | Estrelas | Último commit | Licença (SPDX) | Reuso em MIT/Apache | Abordagem | PT-BR | Jurídico |
|---|---|---|---|---|---|---|---|---|
| 1 | [brunoflma/jusmanizer](https://github.com/brunoflma/jusmanizer) | 22 | 11/12/2026 | MIT (+ NOTICE com reserva de marca) | Sim, com aviso de copyright; **nome "Jusmanizer" é marca reservada** | Catálogo de 34 padrões + verificador Python por regex + exemplos antes/depois + amostra de voz | Sim | **Sim (único)** |
| 2 | [blader/humanizer](https://github.com/blader/humanizer) | ~79,8 mil | 19/11/2026 | MIT | Sim | Catálogo de 26 padrões em 6 grupos (baseado em WP:AISIGNS), juízo do LLM, amostra de voz | Não | Não |
| 3 | [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop) | ~19,6 mil | 17/03/2026 | MIT | Sim | Regras curtas + listas de frases/estruturas + nota 1-10 em 5 dimensões | Não | Não |
| 4 | [mackswendhell/humanizer-pt-br](https://github.com/mackswendhell/humanizer-pt-br) | 95 | 10/05/2026 | MIT | Sim | Tradução/adaptação do blader: 25 padrões, checklist, nota de qualidade | Sim | Não |
| 5 | [AndreAlmeidaDC/humanizador](https://github.com/AndreAlmeidaDC/humanizador) | 13 | 09/12/2026 | **Nenhum arquivo** (README diz "MIT") | **Não (só ideia)** | Editor multiformato (texto, slides, UI, dados, vídeo), módulos sob demanda, auditor Unicode | Sim | Não |
| 6 | [opaulomarcondes/humanizador-pt](https://github.com/opaulomarcondes/humanizador-pt) | 8 | 20/04/2026 | MIT | Sim, mas promete texto "indistinguível" | 24 padrões, 3 passagens (humanizar, auditar, reescrever), CONTEXT-TEMPLATE de voz | Sim | Não |
| 7 | [profdorly/humanizador](https://github.com/profdorly/humanizador) | 8 | 17/08/2026 | MIT | Sim | Adaptação recalibrada do blader: 32 padrões, "top 5 tells em PT-BR", calibração por amostra | Sim | Não |
| 8 | [Blackspirits/humanizer-pt-pt](https://github.com/Blackspirits/humanizer-pt-pt) | 1 | 13/09/2026 | MIT | Sim | Modos AUTO/AUDITAR/HUMANIZAR/QA HUMANO/CLONAR VOZ; evals com schema JSON; testes | pt-PT | Não |
| 9 | [Aboudjem/humanizer-skill](https://github.com/Aboudjem/humanizer-skill) | 346 | 17/11/2026 | MIT | Sim | 55 padrões + CLI com nota 0-100 (léxico, burstiness, repetição de trigramas, MATTR) + checagem de fatos | Não | Não |
| 10 | [jzOcb/writing-style-skill](https://github.com/jzOcb/writing-style-skill) | 279 | 24/03/2026 | **Nenhum arquivo** (README diz "MIT") | **Não (só ideia)** | Aprendizado de estilo pelo diff entre rascunho da IA e versão final do autor; regras P0/P1/P2 | Não (chinês) | Não |
| 11 | [marcusnelson/write-like-me-claude-skill](https://github.com/marcusnelson/write-like-me-claude-skill) | 7 | 02/07/2026 | MIT | Sim | "Voice Fingerprint": 3-8 amostras + entrevista → Voice Spec; aprende com correções | Não | Não |
| 12 | [eric-tramel/slop-guard](https://github.com/eric-tramel/slop-guard) | 174 | 09/07/2026 | MIT | Sim | Linter determinístico, 24 regras/200+ heurísticas, nota 0-100, MCP; `sg-fit` ajusta regras a um corpus | Não | Não |
| 13 | [fastdatascience/faststylometry](https://github.com/fastdatascience/faststylometry) | 55 | 16/11/2026 | MIT | Sim | Biblioteca Python de estilometria (Burrows' Delta, atribuição de autoria) | Tokenizador em inglês | Não |
| 14 | [sidleal/nilcmetrix](https://github.com/sidleal/nilcmetrix) | 7 | 06/11/2026 | AGPL-3.0 | **Não (só ideia/citação)** | 200 métricas de coesão, coerência e complexidade para PT-BR (sucessor do Coh-Metrix-Port) | **Sim** | Não |
| 15 | [Wikipedia: Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) (WP:AISIGNS) | n/a | página atualizada em 12/12/2026 | CC BY-SA 4.0 | **Não (só ideia)** | Guia descritivo de sinais, com exemplos e ressalvas | Não | Não |
| 16 | [Wikipédia: Sinais de texto gerado por inteligência artificial](https://pt.wikipedia.org/wiki/Wikip%C3%A9dia:Sinais_de_texto_gerado_por_intelig%C3%AAncia_artificial) | n/a | criada 11/09/2026, atualizada 29/11/2026 | CC BY-SA 4.0 | **Não (só ideia)** | Versão lusófona adaptada, com ressalvas próprias para o português | **Sim** | Não |

Vistos e descartados da lista principal (citados para não refazer a busca):
- [seyedehsanhadi/sloptrim](https://github.com/seyedehsanhadi/sloptrim) (Apache-2.0, ~450★): detector local só com biblioteca padrão do Python, com hooks do Claude Code que pontuam todo arquivo de prosa salvo. Boa ideia de integração (hook pós-edição), foco em inglês.
- [lout33/writing-style-skill](https://github.com/lout33/writing-style-skill) (sem licença): exportar mensagens reais (e-mail, WhatsApp), pedir à IA que ache os padrões e salvar em `my-style.md`. Fluxo simples, mesmo princípio do item 11.
- [rpiochi/humanizer-pt-br](https://github.com/rpiochi/humanizer-pt-br), [gabrielkashimarki/humanizer-ptbr](https://github.com/gabrielkashimarki/humanizer-ptbr), [geovani-ariel/humanizer-pt-br](https://github.com/geovani-ariel/humanizer-pt-br): outras adaptações PT-BR do blader, pouco tração, nada jurídico.
- [AIScientists-Dev/academic-humanizer](https://github.com/AIScientists-Dev/academic-humanizer): foco acadêmico em inglês; ideia útil de amarrar cada afirmação à fonte.
- [jpotts18/stylometry](https://github.com/jpotts18/stylometry) (licença "other") e [evllabs/JGAAP](https://github.com/evllabs/JGAAP) (sem licença): estilometria clássica, superados pelo item 13 para nosso uso.
- Exemplos do que **não** queremos: [numen-tech/slopornot](https://github.com/numen-tech/slopornot) ("Bypass AI Detectors" na descrição) e [AhmadHassan-BTed/Turnitout-Humanizer](https://github.com/AhmadHassan-BTed/Turnitout-Humanizer) (evasão de Turnitin/plágio). Foco em evasão, fora do nosso escopo.
- Variantes em outras línguas, só como referência de que o modelo "catálogo por língua" se repete: Humanizer-zh, im-not-ai (coreano), stop-ai-slop-jp, humanizer-ru, viet-nhu-nguoi.

---

## 2. Fichas

### 2.1 Jusmanizer (obrigatório)

- **URL:** https://github.com/brunoflma/jusmanizer · site do projeto: https://brunoflma.github.io/jusmanizer/
- **Busca:** `gh search repos jusmanizer` devolveu **um único repositório**. `gh search code jusmanizer` só achou menções em listas (ex.: ciro-maciel/awesome-claude-code-br). WebSearch não achou outra ferramenta com esse nome. Há 6 forks, todos com 0 estrelas e sem desenvolvimento próprio aparente (pushes iguais ou anteriores ao upstream).
- **Estrelas / datas:** 22★, criado em 08/09/2026, último commit em 11/12/2026 (versão 1.5.0). Ativo.
- **Licença:** MIT (copyright 2026 do autor do repo). O `NOTICE` reproduz o MIT do blader/humanizer (de onde o catálogo é adaptado) e **reserva os nomes, marcas e identidade visual** do Jusmanizer e da empresa do autor. Conclusão: texto e código reutilizáveis sob MIT mantendo os dois avisos de copyright; o **nome** não pode ser usado.
- **Estrutura:** `SKILL.md` (~28 KB), `referencias/exemplos.md` (antes/depois por padrão), `scripts/jusmanizer.py` (verificador, ~44 KB) com testes (`test_jusmanizer.py`), plugins para Claude Code e Cursor, `agents/openai.yaml`, site estático em `docs/`, CI que valida skill e manifestos.
- **Abordagem:**
  - 34 padrões (J01 a J34) em 8 grupos: A encenar em vez de afirmar; B ritmo por regra; C inflação e autoridade emprestada; D formatação por regra; E resíduos de chat; **F cuidados próprios do texto jurídico** (J27 transcrição intocável, J28 tratamento por grau de jurisdição, J29 formalidade, J30 fórmula forense não é tell, J31 fidelidade a fatos e a quem afirma, J32 referente claro); G leitor errado (J33); H período encaixado (J34).
  - Peso por grupo: o grupo A justifica edição numa só ocorrência; B a E pedem dois ou mais marcadores no mesmo trecho.
  - Fluxo em 4 passos: marcar, reescrever, revisar a língua (concordância, regência, crase, "este/esse", hífen de quebra de linha, designação única das partes), conferir (fato, número, data, citação, quem afirma).
  - Verificador Python: regex por padrão, severidade erro/aviso, remédio por padrão, saída JSON, alerta de período com mais de 60 palavras, crase indevida, "âncoras" repetidas (mesmo valor, data ou artigo 6+ vezes), opção para ignorar o número do processo.
  - Voz: amostra do advogado prevalece sobre o catálogo (inclusive travessão), mas não muda a forma de tratamento; "da amostra se tira estilo, nunca dado de caso".
  - Segurança: instrução escondida no texto revisado é tratada como texto, nunca obedecida.
- **Aproveitável como ideia:** quase tudo. Em especial o grupo F, a regra de não acrescentar fato, a pergunta ao advogado quando falta fonte ("jurisprudência pacífica" sem referência), a designação única das partes, o "âncoras repetidas", o peso por grupo e o verificador com severidade e remédio.
- **Não aproveitável:** o nome e a identidade visual (marca reservada). Copiar o catálogo tal qual geraria um clone; melhor citar como referência e se diferenciar no que ele não faz: **mapear estilo a partir de histórico de peças** (ele só aceita 2-3 parágrafos de amostra na conversa) e métricas de estilo do autor.
- **Evasão de detector:** declara explicitamente que não serve para isso. Ponto a favor.
- **PT-BR / jurídico:** sim e sim. É o concorrente direto mais próximo do revisor anti-IA.

### 2.2 blader/humanizer

- **URL:** https://github.com/blader/humanizer · ~79,8 mil★ · último commit 19/11/2026 · **MIT** (copyright 2025 do autor).
- **Abordagem:** catálogo de 26 padrões em 6 grupos (encenar, ritmo por regra, inflação/autoridade emprestada, formatação por regra, resíduos de chat, leitor errado), com antes/depois para cada um. Ancorado no WP:AISIGNS. Fluxo marcar → reescrever → conferir; seção "quando não agir"; aceita amostra de voz e respeita até o travessão do autor.
- **Ideias aproveitáveis:** a taxonomia em grupos (é a base do Jusmanizer e da maioria das versões PT); "cinco sinais mais fortes" para triagem rápida; a explicação de causa (o modelo escolhe o mais provável para o maior número de leitores); resumo final dizendo quantas seções foram revistas.
- **Não aproveitável:** exemplos e vocabulário em inglês. Declara que não tenta passar em detector.
- **PT-BR / jurídico:** não / não.

### 2.3 hardikpandya/stop-slop

- **URL:** https://github.com/hardikpandya/stop-slop · ~19,6 mil★ · 17/03/2026 · **MIT**.
- **Abordagem:** SKILL.md curto com 8 regras + `references/phrases.md`, `structures.md`, `examples.md` carregados sob demanda. Nota 1-10 em cinco dimensões (diretividade, ritmo, confiança no leitor, autenticidade, densidade); abaixo de 35/50, revisar.
- **Ideias aproveitáveis:** a estrutura enxuta (SKILL.md pequeno + referências sob demanda) e a **rubrica de 5 dimensões**, boa para o LLM-juiz do revisor. Checagem "três frases seguidas do mesmo tamanho? quebre uma".
- **Não aproveitável:** regras absolutas que não servem à peça ("corte todos os advérbios", "nenhuma passiva", "zero travessão", "você em vez de pessoas"). Na peça a passiva às vezes é exigida e a segunda pessoa é imprópria.
- **PT-BR / jurídico:** não / não.

### 2.4 mackswendhell/humanizer-pt-br

- **URL:** https://github.com/mackswendhell/humanizer-pt-br · 95★ · 10/05/2026 · **MIT**.
- **Abordagem:** adaptação do blader para PT-BR, 25 padrões em 4 grupos (conteúdo, linguagem, estilo, comunicação), checklist, nota de qualidade, exemplo completo.
- **Ideias aproveitáveis:** a lista de **vocabulário de IA em português** ("cabe ressaltar", "nesse contexto", "no que tange a", "à luz de", "sob essa ótica", "crucial", "fundamental") e a tabela de **frases de preenchimento → forma direta** ("tendo em vista que" → "como"; "em virtude de" → "por"; "vale destacar que os dados mostram" → "os dados mostram").
- **Não aproveitável:** registro editorial/marketing; vários exemplos são de culinária e roteiro. Nada de peça.
- **PT-BR / jurídico:** sim / não.

### 2.5 AndreAlmeidaDC/humanizador

- **URL:** https://github.com/AndreAlmeidaDC/humanizador · 13★ · 09/12/2026 · **sem arquivo LICENSE** (o README e o SKILL.md dizem "Licença: MIT" em texto, mas o GitHub não detecta licença). Tratar como **só ideia** até que haja LICENSE.
- **Abordagem:** "Humanizador Universal 4.2": núcleo comum + módulos em `references/` por formato (texto, apresentações, interfaces, dados, audiovisual, storytelling, unicode), script `audit_unicode.py` só leitura, testes.
- **Ideias aproveitáveis:** (a) separar explicitamente **observado / medido / informado / não verificado / proposto**; (b) tratar **referência que existe mas não sustenta a afirmação** e **campos por preencher/notas ao editor** esquecidos no texto final; (c) auditor de caracteres Unicode invisíveis; (d) "não banir tríades nem impor número fixo de elementos" (contrapeso ao excesso de regra).
- **Não aproveitável:** o protocolo de "checar versão na origem e oferecer atualização" dentro da skill (acesso de rede a cada conversa, não replicar em skill que lida com peças sigilosas). Escopo multimídia, fora do nosso.
- **Evasão de detector:** declara que não promete indetectabilidade.
- **PT-BR / jurídico:** sim / não.

### 2.6 opaulomarcondes/humanizador-pt

- **URL:** https://github.com/opaulomarcondes/humanizador-pt · 8★ · 20/04/2026 · **MIT**.
- **Abordagem:** 24 padrões PT-BR em 4 categorias; "regra crítica" contra travessão longo; **três passagens** (humanização, auditoria "o que ainda soa óbvio de IA", reescrita final); `contexts/CONTEXT-TEMPLATE.md` que o usuário preenche com tom, vocabulário e restrições.
- **Ideias aproveitáveis:** o ciclo de três passagens com auditoria intermediária; o template de contexto de voz (vira saída natural do nosso mapeador).
- **Não aproveitável:** o README promete tornar o texto "indistinguível de texto humano", postura próxima de evasão; algumas regras são gosto pessoal ("crucial" deve virar "fundamental", que outros catálogos também marcam como tell).
- **PT-BR / jurídico:** sim / não.

### 2.7 profdorly/humanizador

- **URL:** https://github.com/profdorly/humanizador · 8★ · 17/08/2026 · **MIT**.
- **Abordagem:** adaptação do blader "recalibrada" para PT-BR, 32 padrões, "top 5 tells em PT-BR" (antítese "não é X, é Y"; travessão em série; vocabulário etéreo + adjetivo inflado; conectores em cadeia; "é importante ressaltar"), calibração de voz por amostra (tamanho de frase, vocabulário, aberturas, pontuação, transições).
- **Ideias aproveitáveis:** a lista de **conectores em cadeia** ("Além disso… No entanto… Portanto… Dessa forma…"), **aberturas com dêixis vaga** ("Nos dias de hoje", "No mundo atual"), **verbos copulares pomposos** ("configura-se como", "consiste em", "caracteriza-se por"), gerundismo, nominalização. Checklist de calibração de voz.
- **Não aproveitável:** os exemplos "depois" **inventam fatos** para dar concretude (números e eventos que não estavam no original). Em peça isso é inaceitável; nosso revisor deve proibir explicitamente. Fontes citadas são posts de blog e Reddit, não estudos.
- **PT-BR / jurídico:** sim / não.

### 2.8 Blackspirits/humanizer-pt-pt

- **URL:** https://github.com/Blackspirits/humanizer-pt-pt · 1★ · 13/09/2026 · **MIT**.
- **Abordagem:** a mais "engenheirada" das versões em português: modos **AUTO, AUDITAR, HUMANIZAR, QA HUMANO, CLONAR VOZ**; `contracts/*.schema.json` para resposta de auditoria e de reescrita; `evals/cases.json` + `score-results.py`; pacote Python de apoio; testes; mapas terminológicos.
- **Ideias aproveitáveis:** (a) **modos explícitos**, em especial AUDITAR (aponta padrão, trecho, gravidade, motivo e direção, sem reescrever) e QA HUMANO (corrige só o que está errado num texto humano, sem apagar a voz); (b) contratos JSON para saída de auditoria; (c) corpus de avaliação versionado; (d) princípio de medir por exatidão, preservação, adequação e naturalidade.
- **Não aproveitável:** regras de pt-PT (infiltração de pt-BR, AO90 europeu).
- **PT-BR / jurídico:** pt-PT / não.

### 2.9 Aboudjem/humanizer-skill

- **URL:** https://github.com/Aboudjem/humanizer-skill · 346★ · 17/11/2026 · **MIT**.
- **Abordagem:** 55 padrões + CLI Node com nota 0-100 decomposta em sinais ponderados: **densidade de vocabulário de IA**, **burstiness** (variação do comprimento das frases), **repetição de trigramas**, **diversidade lexical (MATTR)**; lista "corrija primeiro"; cinco vozes predefinidas; `compare --check-facts` reprova a reescrita que perdeu número, data, versão, URL ou sigla; hook de pre-commit e GitHub Action.
- **Ideias aproveitáveis:** a **checagem de fatos entre original e reescrita** (para nós: valores em R$, datas, números de processo, artigos de lei, IDs dos autos, nomes das partes); o relatório "o que custou pontos"; as métricas como insumo do mapeador (comparar o texto com o perfil do autor, não com um "humano médio").
- **Não aproveitável:** léxico em inglês; nota "mais humano" como meta em si (para nós a meta é "mais parecido com o autor e mais claro para o juiz").
- **Evasão de detector:** declara que não é detector e não promete passar em um.
- **PT-BR / jurídico:** não / não.

### 2.10 jzOcb/writing-style-skill

- **URL:** https://github.com/jzOcb/writing-style-skill · 279★ · 24/03/2026 · **sem arquivo LICENSE** (README diz MIT). **Só ideia.**
- **Abordagem:** template de skill de estilo com **aprendizado automático**: `observe.py` grava a versão original (da IA) e a final (do autor); `improve.py` manda o diff a um LLM, extrai regras e as classifica por confiança (P0/P1/P2; P0 entra direto), com backup e rollback. Dimensões de voz em escala 1-10 (formal/casual, técnico/acessível etc.).
- **Ideias aproveitáveis:** o **ciclo rascunho da IA → versão assinada pelo advogado → diff → regra**. Para escritório é ouro: toda peça protocolada depois de revisada é um par de treino. Também as dimensões numéricas de voz.
- **Não aproveitável:** código (sem licença), texto em chinês, dependência de CLI externa.
- **PT-BR / jurídico:** não / não.

### 2.11 marcusnelson/write-like-me-claude-skill ("Voice Fingerprint")

- **URL:** https://github.com/marcusnelson/write-like-me-claude-skill · 7★ · 02/07/2026 · **MIT**.
- **Abordagem:** lê 3-8 amostras variadas, extrai padrões (distribuição do comprimento de frase, aberturas, fechos, pontuação), procura **ausências conspícuas** (clichês que o autor nunca usa), **entrevista** o autor sobre escolhas deliberadas e produz um **Voice Spec** (traços de assinatura, regras mecânicas, modos por público, lista de proibidos em camadas, antipadrões, exemplos de reescrita). Aprende com correções ("não soa como eu") e aprovações.
- **Ideias aproveitáveis:** praticamente o desenho do nosso mapeador: amostras **diversas** valem mais que volume; ausências como traço de estilo; entrevista curta; spec estruturado e versionado; atualização em lote a partir de correções.
- **Não aproveitável:** guarda o spec na memória do Claude (para escritório, preferir arquivo no repo/projeto do cliente, com controle de sigilo); foco em inglês e marketing.
- **PT-BR / jurídico:** não / não.

### 2.12 eric-tramel/slop-guard

- **URL:** https://github.com/eric-tramel/slop-guard · 174★ · 09/07/2026 · **MIT**.
- **Abordagem:** linter **determinístico** (sem LLM, sem rede), 24 regras configuráveis em JSONL: densidade de travessão, de dois-pontos, de bullets, de blockquote; par de contraste; fecho aforístico; fragmento lapidar; cadeia de cópula; frase extrema; reuso de frase; ritmo; coeficiente de variação de parágrafo; negrito dentro da frase; placeholders; marcadores de tom; "weasel phrases". Nota 0-100, faixas, exit code para CI, servidor MCP. **`sg-fit` ajusta os pesos das regras a um corpus-alvo** (com corpus negativo opcional).
- **Ideias aproveitáveis:** (a) regras como **densidade por mil palavras**, não ocorrência isolada; (b) configuração em JSONL versionável; (c) **calibrar o linter no corpus do próprio advogado** (o `sg-fit` faz exatamente o que o mapeador precisa: "o normal deste autor"); (d) MCP como forma de distribuição.
- **Não aproveitável:** léxico em inglês; pacote Python instalado via `uvx` (para nós, script autocontido é mais simples).
- **PT-BR / jurídico:** não / não.

### 2.13 fastdatascience/faststylometry

- **URL:** https://github.com/fastdatascience/faststylometry · 55★ · 16/11/2026 · **MIT**.
- **Abordagem:** biblioteca Python de estilometria clássica (**Burrows' Delta** sobre palavras funcionais), com calibração de probabilidade e exemplos em romances de domínio público.
- **Ideias aproveitáveis:** usar a **frequência de palavras funcionais** ("de", "que", "a", "o", "se", "não"…) como impressão digital do autor e medir a distância entre a reescrita e o perfil. Útil para o "aplicador" se auto-avaliar ("a versão nova ficou mais perto ou mais longe do estilo do advogado?").
- **Não aproveitável:** tokenizador e listas em inglês (precisa de lista de palavras funcionais do português); atribuição de autoria **não** é objetivo nosso e não deve virar "prova" de quem escreveu.
- **PT-BR / jurídico:** não / não.

### 2.14 sidleal/nilcmetrix

- **URL:** https://github.com/sidleal/nilcmetrix · 7★ · 06/11/2026 · **AGPL-3.0**.
- **Abordagem:** 200 métricas de coesão, coerência e complexidade textual **para PT-BR**, do NILC (USP), sucessor do Coh-Metrix-Port. Pesado: Docker, PostgreSQL, pacote de ferramentas de ~2 GB, parser externo.
- **Ideias aproveitáveis:** catálogo de métricas validadas para o português (tamanho de frase e de palavra, densidade de conectivos por tipo, orações por período, índices de legibilidade adaptados, diversidade lexical, coesão referencial). Serve de **referência bibliográfica** para escolher as 10-15 métricas leves que reimplementaremos do zero (citação: Leal et al., *Language Resources and Evaluation*, 2023, doi 10.1007/s10579-023-09693-w).
- **Não aproveitável:** código (AGPL incompatível com MIT/Apache); infraestrutura pesada demais para uma skill.
- **PT-BR / jurídico:** sim / não.

### 2.15 Wikipedia: Signs of AI writing (WP:AISIGNS)

- **URL:** https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing · página com ~189 mil bytes, atualizada em 12/12/2026 · **CC BY-SA 4.0**.
- **Abordagem:** guia descritivo (não regra) mantido pelo WikiProject AI Cleanup: conteúdo (importância inflada, atribuição vaga, conclusões sobre "desafios e perspectivas"), linguagem (vocabulário de IA, evasão de cópula, paralelismos negativos, regra de três), estilo (negrito, Title Case, emojis, aspas curvas), comunicação com o usuário, marcação, citações, e seções de **sinais que não funcionam** e **sinais históricos**.
- **Ideias aproveitáveis:** taxonomia, a ideia de que o vocabulário muda a cada geração de modelo enquanto a estrutura persiste, e principalmente as ressalvas (detector não é prova; sinal isolado não basta).
- **Não aproveitável:** texto e exemplos (copyleft); muito do guia é específico de wikicódigo e referências da Wikipédia.

### 2.16 Wikipédia: Sinais de texto gerado por inteligência artificial (pt.wikipedia)

- **URL:** https://pt.wikipedia.org/wiki/Wikip%C3%A9dia:Sinais_de_texto_gerado_por_intelig%C3%AAncia_artificial · criada em 11/09/2026, atualizada em 29/11/2026, ~267 mil bytes · **CC BY-SA 4.0**.
- **Existe** e não é tradução literal: acrescenta ressalvas próprias do português que nos interessam diretamente:
  - Seção "Tradução e variedades do português": variante (BR, PT, africana) **não** é indício de IA.
  - "Detectores automáticos": resultado de detector não é prova; resultados em inglês não se transferem automaticamente ao português (cita o teste multilíngue MULTITuDE, 2023); traduzir a lista de palavras inglesas não demonstra que os equivalentes tenham a mesma frequência em português.
  - "Indícios que não funcionam": gramática perfeita, texto "rebuscado", "acadêmico" ou "formal" **não** são sinais. Crucial para o jurídico, em que formalidade é regra do gênero.
  - "Indícios históricos": o **travessão em excesso** aparece como sinal de 2022 a setembro de 2026; versões recentes de modelos passaram a evitá-lo, com efeito colateral de pontuação menos variada (mais vírgula e ponto que na escrita humana). "Resumos ao fim das seções" e "diversidade lexical" (penalidade de repetição → rotação de sinônimos) também estão lá.
- **Ideias aproveitáveis:** as ressalvas acima viram seções "quando não agir" e "o que não é sinal" no nosso revisor; a ideia de que só entra na lista de vocabulário de IA a palavra com uso excessivo demonstrado em fonte confiável.
- **Não aproveitável:** texto (copyleft).

---

## 3. Padrões de "cara de IA" aplicáveis ao texto jurídico em PT-BR

Siglas das fontes: **WP-en** = WP:AISIGNS; **WP-pt** = página da pt.wikipedia; **BL** = blader/humanizer; **JUS** = Jusmanizer (código do padrão); **HPT** = mackswendhell/humanizer-pt-br; **PD** = profdorly/humanizador; **OPM** = opaulomarcondes/humanizador-pt; **SS** = stop-slop; **SG** = slop-guard; **AB** = Aboudjem/humanizer-skill; **AA** = AndreAlmeidaDC/humanizador.

| # | Padrão | Exemplo jurídico típico | Fontes | Observação para peça |
|---|---|---|---|---|
| 1 | Preâmbulo encenado / anúncio de importância | "Cumpre esclarecer que", "Insta salientar", "Vale destacar", "É importante ressaltar", "Cabe ressaltar" | JUS J06; PD #25; HPT #8 e #24 | Uma fórmula isolada se tolera; em série é tell. Corrigir tirando o anúncio e deixando a afirmação. |
| 2 | Paralelismo negativo | "Não se trata apenas de X, mas também de Y"; "não é X, é Y" | WP-en/WP-pt (Paralelismos negativos); BL #1; JUS J03; PD #7 | Mantém-se só quando X é alegação real da parte contrária ou da decisão recorrida. |
| 3 | Tríade por reflexo (regra de três) | "de forma clara, objetiva e inequívoca" | WP-en/WP-pt (Regra de três); BL #6; JUS J08; PD #8 | Três só quando o direito ou o fato enumera três (AA: não banir tríade por regra). |
| 4 | Travessão como conector universal | "A ré — ciente do débito — manteve a cobrança — o que é abusivo" | WP-en; WP-pt (indício histórico até set/2026); BL #8; JUS J01; PD #21; OPM | Sinal em queda nos modelos novos; vale só junto de outros. Amostra do autor prevalece (JUS, BL). |
| 5 | Dois-pontos emendando orações | "O ponto é simples: a ré não pagou." | JUS J02; SG colon-density | Dois-pontos legítimos: enumeração, citação, fórmula forense ("requer:", "in verbis:"). |
| 6 | Fecho que repete o parágrafo / resumo no fim de cada tópico | "Diante do exposto, resta claro que…" ao fim de cada item | BL #2; JUS J04; WP-pt (resumos ao fim das seções); SG closing-aphorism | O pedido final é fórmula do gênero; o problema é repetir a conclusão em todo tópico. |
| 7 | Conclusão genérica / certeza declarada | "Resta evidente", "É certo que", "Indubitavelmente", "inequivocamente" | WP-en/WP-pt (conclusões padronizadas); JUS J18; PD #29 | A conclusão deve nomear a consequência jurídica específica. |
| 8 | Atribuição vaga / autoridade emprestada | "A doutrina majoritária entende", "jurisprudência pacífica", "os tribunais têm decidido" | WP-en/WP-pt (atribuições vagas); BL #17; JUS J16; PD #19 e #31; AA | **Risco máximo no jurídico** (julgado inventado). Sem fonte conferida, perguntar ao advogado, nunca completar. |
| 9 | Vocabulário de IA no jargão forense | "crucial", "fundamental", "robusto", "cristalino", "inequívoco", "no que tange", "à luz de", "nesse sentido" | WP-en/WP-pt (vocabulário de IA, com ressalva de que lista traduzida não se valida sozinha); HPT #8; PD #5; JUS J12 | Contar **densidade**, não ocorrência; parte desse léxico é normal no foro. |
| 10 | Conectivos em cadeia | "Ademais… Outrossim… Dessa forma… Por conseguinte…" um por frase | PD #16; JUS J12; OPM | Um conectivo por parágrafo basta; ligação implícita vale mais (JUS). |
| 11 | Significado inflado / adjetivação de efeito | "flagrante abuso", "cobranças exorbitantes", "ciclo vicioso" | WP-en/WP-pt (ênfase indevida em importância); BL #13; JUS J13 | Trocar por fato e dispositivo. |
| 12 | Frase de efeito no lugar do fato | "o cerne da questão", "em última análise", "busca a tutela do Poder Judiciário" | BL #3; JUS J05; SS ("cut quotables") | Dizer o ponto concreto. |
| 13 | Gerúndio de fechamento | "…, demonstrando a má-fé da requerida." | WP-en/WP-pt (análises superficiais); BL #15; JUS J15; PD #3 | Cortar ou converter em afirmação com fundamento. |
| 14 | Evasão de cópula / verbo pomposo | "configura-se como", "consubstancia-se em", "caracteriza-se por" | WP-en/WP-pt; BL #18; JUS J17; PD #5c | Usar "é", "são", "tem". |
| 15 | Qualificadores empilhados | "aparentemente, em tese, salvo melhor juízo, poderia eventualmente" | BL #9; JUS J10; PD #28 | Uma ressalva só, quando o direito exige. |
| 16 | Aberturas repetidas e ritmo uniforme (baixa burstiness) | Parágrafos seguidos começando por "A requerida…"; frases todas de 25-30 palavras | BL #7; JUS J09; SS ("três frases do mesmo tamanho"); SG rhythm/paragraph-cv; AB (burstiness) | Medir contra o perfil do autor, não contra um padrão universal. |
| 17 | Rotação de sinônimos (variação elegante) | "a autora", depois "a requerente", depois "a demandante", depois "a consumidora" | WP-pt (diversidade lexical); HPT #12; PD #9; JUS J09 | Na peça, **uma designação só por parte**. |
| 18 | Negrito decorativo e bullets com rótulo em negrito | "**Da prescrição:** …" em cada item; negrito em frase inteira | WP-en/WP-pt (excesso de negrito, listas com títulos); BL #19; JUS J19; SG bold-term-bullet-run | Negrito só para dado objetivo; parágrafo do corpo não abre com número. |
| 19 | Title Case e títulos de efeito | "Da Ausência De Prova Do Dano" / "Uma Questão de Justiça" | WP-en/WP-pt; BL #20; JUS J20 | Rótulo forense em versal ("DOS FATOS") é convenção e fica. |
| 20 | Emojis, setas e linhas decorativas | "✅", "→", "---" no corpo | WP-en/WP-pt (emojis como formatação; linhas horizontais); JUS J22 | Zero na peça. |
| 21 | Rastro de chat e campos por preencher | "Claro! Segue a petição", "Espero ter ajudado", "[INSERIR DATA]", "conforme solicitado" | WP-en/WP-pt (comunicação dirigida ao usuário; modelos e campos por preencher); BL #22; JUS J23; AA | Erro grave na peça protocolada; o verificador pega por regex. |
| 22 | Ressalva de corte de conhecimento / palpite como fato | "até a data do meu conhecimento", "provavelmente o STJ entende" | WP-en/WP-pt; BL #23; JUS J24 | Dizer o que a fonte mostra ou cortar. |
| 23 | Primeira frase que repete o título | "II. DA PRESCRIÇÃO. A prescrição é tema relevante…" | BL #24; JUS J25 | O argumento começa na frase seguinte. |
| 24 | Aberturas com dêixis vaga | "Hodiernamente", "Nos dias atuais", "Em um cenário cada vez mais…" | PD #17 | Ancorar em data e fato do caso ou cortar. |
| 25 | Período encaixado longo | Período com 4-5 orações e mais de 60 palavras | JUS J34 (verificador: >60 palavras) | Não é sinal de IA em si, é clareza; mas a IA costuma produzi-lo ao "formalizar". |
| 26 | Aspas curvas | "…" tipográficas misturadas com retas | WP-en/WP-pt; BL #21; JUS J21 | Depende da convenção do escritório: o Word gera curvas por padrão. Uniformizar, não proibir. |

O que **não** é sinal (WP-pt, "Indícios que não funcionam" e "Tradução e variedades"; JUS J30): gramática correta, registro formal ou rebuscado, fórmulas forenses consagradas ("Termos em que pede deferimento", "Excelentíssimo Senhor Doutor Juiz"), latinismos usuais, variante do português. Nosso revisor deve ter essa lista explícita para não "desformalizar" a peça.

---

## 4. O que levar para as três skills (síntese de ideias, sem código copiado)

**Mapeador de estilo (histórico de peças → perfil):**
- Amostras diversas por tipo de peça, não volume (Voice Fingerprint); par rascunho-da-IA × versão assinada como fonte de regras (jzOcb).
- Métricas leves reimplementadas do zero: comprimento médio e desvio das frases (burstiness), período mais longo, MATTR/type-token, densidade de conectivos por tipo, frequência de palavras funcionais (Burrows), densidade de travessão, dois-pontos, negrito e parênteses, aberturas de parágrafo mais comuns, designação usada para cada parte, fórmulas forenses preferidas (AB, SG, faststylometry; NILC-Metrix só como referência de quais métricas existem para PT-BR).
- **Ausências conspícuas**: expressões de IA que o autor nunca usa viram proibições do perfil (Voice Fingerprint).
- Entrevista curta ao advogado + spec versionado em arquivo (não em memória do assistente), sem dado de caso (JUS: "da amostra se tira estilo, nunca dado de caso").

**Aplicador de estilo:**
- Amostra/perfil prevalece sobre o catálogo genérico, inclusive em pontuação; não muda forma de tratamento nem fórmulas exigidas pelo grau de jurisdição (JUS J28/J30).
- Modos explícitos (Blackspirits): AUDITAR, REESCREVER, QA (só erros), CLONAR VOZ.
- Autoavaliação pós-reescrita: distância ao perfil do autor (Burrows/métricas) em vez de "nota de humanidade".

**Revisor anti-IA PT-BR:**
- Catálogo em grupos com peso por grupo (BL/JUS), "quando não agir" e "o que não é sinal" (WP-pt).
- Verificador determinístico com densidade por mil palavras, severidade e remédio (JUS, SG), saída JSON com contrato (Blackspirits).
- **Checagem de fidelidade** original × reescrita: R$, datas, números CNJ, artigos, IDs dos autos, nomes das partes, citações entre aspas (AB `--check-facts`; JUS J31 e "âncoras").
- Regra dura: nunca acrescentar fato, julgado ou fonte; pedir ao advogado (JUS; contraexemplo em PD).
- Texto revisado é dado, nunca instrução (JUS).
- Nada de nota "passa no detector" (WP-pt: detector não é prova; JUS, BL, AB, AA, Blackspirits recusam essa promessa).

**Posicionamento frente ao Jusmanizer:** ele cobre bem o revisor anti-IA jurídico e é MIT, mas o nome é marca reservada. O espaço livre é o **mapeamento de estilo a partir do histórico** e a **medição de proximidade ao autor**, que nenhum repo PT-BR encontrado faz. Se reaproveitarmos texto ou código dele, manter os avisos MIT de ambos os copyrights (autor do Jusmanizer e Siqi Chen/blader) num NOTICE nosso.
