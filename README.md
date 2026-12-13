<p align="center">
  <a href="https://jurisforce.com.br">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/assets/logo-full-white.png">
      <img src=".github/assets/logo-full-navy.png" alt="JurisForce" width="300">
    </picture>
  </a>
</p>

<h1 align="center">JurisForce Skills</h1>

<p align="center">
  <b>A IA escrevendo com a sua voz, não com cara de IA.</b><br>
  Skills abertas da JurisForce que aprendem como você escreve e aplicam esse estilo em peças, pareceres e e-mails,
  sem tocar em fato, pedido ou fonte.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/licen%C3%A7a-Apache--2.0-blue" alt="Licença Apache-2.0">
  <img src="https://img.shields.io/badge/python-3.9%2B%20%C2%B7%20s%C3%B3%20stdlib-informational" alt="Python 3.9+, só biblioteca padrão">
  <img src="https://img.shields.io/badge/idioma-PT--BR%20jur%C3%ADdico-green" alt="PT-BR jurídico">
  <img src="https://img.shields.io/badge/Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Antigravity-Agent%20Skills-8A2BE2" alt="Agent Skills">
</p>

---

## Todo mundo reconhece um texto de IA

"É importante ressaltar." "Desempenha um papel crucial." "Não apenas, mas também." O juiz, o cliente e a parte
contrária já leem essas marcas no primeiro parágrafo, e a peça perde força antes do argumento começar.

Os humanizadores que existem limpam o texto contra uma lista genérica. O resultado sai neutro, sem a voz de ninguém.
As JurisForce Skills fazem o caminho inverso: medem o seu estilo nas peças que você já assinou, guardam esse estilo num
perfil com versão e escrevem a partir dele. O texto sai com a sua cara, e a fonte continua sendo a do caso.

> **Nossa missão:** simplificar a advocacia, democratizar o acesso à Inteligência Artificial e ajudar os advogados a
> alcançarem o ápice de suas carreiras.

## Antes e depois

Rascunho típico de IA ([`exemplos/anti-ia/texto-com-cara-de-ia.md`](exemplos/anti-ia/texto-com-cara-de-ia.md)):

> Claro! Aqui está a minuta revisada.
>
> É importante ressaltar que a relação de consumo desempenha um papel crucial no presente caso. Nesse contexto, a autora não apenas adquiriu o produto, mas também confiou na marca — o que torna a situação ainda mais grave.
>
> Além disso, conforme pacífica jurisprudência do STJ, o fornecedor responde objetivamente. [...] E qual é a consequência? A resposta é simples: indenização.
>
> Espero que isso ajude!

O mesmo conteúdo no estilo de quem assina (seco, frases curtas, "Pois bem.", "Requer, assim:"):

> A autora comprou o produto da ré e confiou na marca. O produto apresentou defeito.
>
> Pois bem. A relação é de consumo, e o fornecedor responde objetivamente pelo defeito [CONFERIR: precedente sobre responsabilidade objetiva do fornecedor].
>
> A ré agiu contra a boa-fé. Houve dano, e o dano gera o dever de indenizar.
>
> Requer, assim, a reparação integral.

| | Antes | Depois |
|---|---|---|
| Itens que impedem protocolar (rastro de chat, jurisprudência sem fonte) | 5 | 0 |
| Marcas de estilo de IA | 8 | 0 |
| Dados que sumiram ou apareceram | — | 0 |

Os números saem dos próprios scripts (`detectar.py` e `fidelidade.py`). A jurisprudência sem julgado não foi
"completada": virou `[CONFERIR]` para você indicar a fonte.

## Como funciona

```mermaid
flowchart LR
    H[Histórico com IA<br/>e peças assinadas] -->|coleta e anonimiza<br/>na sua máquina| M[escrita-mapear-estilo]
    M -->|métricas + amostra pequena<br/>+ entrevista| P[(Perfil versionado<br/>só forma e tom)]
    P --> A[escrita-aplicar-estilo]
    B[Briefing ou texto] --> A
    A --> R[escrita-revisor-anti-ia]
    R -->|fidelidade + marcas de IA| T[Texto com a sua voz]
    T -->|versão que você assinou| C[escrita-calibrar-estilo]
    C -->|nova versão, com seu OK| P
```

| Skill | O que faz |
|---|---|
| [`escrita-mapear-estilo`](skills/escrita-mapear-estilo/SKILL.md) | **O ponto de partida.** Com o seu consentimento, lê o histórico do Claude Code, do claude.ai, do ChatGPT e do Codex, mais as suas peças em DOCX/TXT; anonimiza na máquina, mede o estilo (ritmo, pontuação, conectivos, palavras funcionais) e gera um perfil versionado. |
| [`escrita-aplicar-estilo`](skills/escrita-aplicar-estilo/SKILL.md) | Redige, reescreve ou só ajusta o texto no seu estilo e mede a distância entre o rascunho e o perfil. |
| [`escrita-revisor-anti-ia`](skills/escrita-revisor-anti-ia/SKILL.md) | 55 padrões de "cara de IA" e juridiquês vazio em PT-BR, calibrados pelo seu perfil, e checagem de fidelidade que bloqueia julgado, lei ou processo inventado. |
| [`escrita-calibrar-estilo`](skills/escrita-calibrar-estilo/SKILL.md) | Compara o rascunho da IA com a versão que você assinou e propõe o ajuste do perfil, item por item, com evidência. |

## Começar

Requisito: Python 3.9 ou mais novo. Os scripts usam só a biblioteca padrão e nenhum acessa a internet.

**1. Instale as skills** copiando as quatro pastas de `skills/` para a pasta de skills do seu agente:

| Agente | Pasta |
|---|---|
| Claude Code | `~/.claude/skills/` |
| Codex | `~/.codex/skills/` |
| Antigravity | `~/.gemini/config/skills/` |

**2. Peça em linguagem natural:**

1. "Aprenda meu estilo a partir das minhas peças em `D:\Pecas` e do meu histórico do Claude Code."
2. "Escreva a contestação no meu estilo com estes fatos: ..."
3. "Revise esta petição: está com cara de IA."
4. "Esta é a versão que assinei; aprenda com o que mudei."

O perfil fica em `~/.estilo-juridico/<apelido>/` (ou em `$ESTILO_JURIDICO_HOME`), com uma pasta por versão, `diff`
entre versões e exclusão definitiva.

**Quer ver antes de instalar?** Rode os scripts nos exemplos que acompanham o repositório:

```bash
python -I skills/escrita-revisor-anti-ia/scripts/detectar.py exemplos/anti-ia/texto-com-cara-de-ia.md
python -I skills/escrita-mapear-estilo/scripts/metricas.py --texto exemplos/corpus-ficticio/peca-01-inicial-consumidor.txt
python -I skills/escrita-aplicar-estilo/scripts/comparar.py exemplos/corpus-contraste/classico-01.txt --perfil exemplos/perfil-exemplo/advogada-exemplo/v0001 --registro peca
```

## Usa outra IA? Tem prompt para ela

Para chat web, API ou modelo rodando no seu computador, [`prompts/`](prompts/README.md) traz as quatro tarefas escritas
para cada modelo, de acordo com como cada um funciona:

| Modelo | Destaque do prompt |
|---|---|
| [Claude](prompts/claude.md) | tags XML, dados no topo e pedido no fim, regra com o porquê |
| [GPT](prompts/gpt.md) | ordem de prioridade explícita, `reasoning.effort` e `verbosity`, perfil em JSON com schema estrito |
| [Gemini](prompts/gemini.md) | temperatura 1.0, pergunta depois dos dados, proibições estreitas |
| [DeepSeek](prompts/deepseek.md) | tudo numa mensagem, `max_tokens` alto porque o raciocínio consome a resposta |
| [Modelos locais](prompts/local-abertos.md) | uma tarefa por vez, regra repetida no fim; para peça sigilosa, nada sai da máquina |

`ferramentas/montar_prompt.py` preenche as variáveis e extrai o texto da resposta para os scripts de checagem.

## Princípios

- **Forma, nunca conteúdo.** O perfil não guarda nome, número, fato, tese nem trecho reaproveitável. Um filtro barra
  isso antes de salvar, inclusive nas métricas.
- **Seus dados ficam com você.** O histórico é lido por script, na sua máquina, e anonimizado antes de ir para o disco.
  O modelo lê só uma amostra pequena e já anonimizada.
- **Você no controle.** Nada é lido sem o seu "sim". O perfil tem versão, diff e exclusão definitiva.
- **Nunca inventar fonte.** Julgado, lei ou fato que não veio do caso vira `[CONFERIR]`, e a checagem de fidelidade
  bloqueia o que aparecer de novo.
- **A IA assiste; o advogado decide.** O objetivo não é enganar detector, é texto melhor, com a voz de quem assina.

LGPD e sigilo profissional: [`privacidade.md`](skills/escrita-mapear-estilo/references/privacidade.md).

## O que tem no repositório

```
skills/        as quatro skills (SKILL.md, scripts e referências)
prompts/       as mesmas tarefas para Claude, GPT, Gemini, DeepSeek e modelos locais
exemplos/      textos, histórico e perfil de demonstração
evals/         casos de avaliação das partes que dependem do modelo
tests/         testes dos scripts
ferramentas/   montar prompts e manter o módulo comum
docs/          arquitetura e pesquisa
```

Testes: `python -I -m unittest discover -s tests -v` (38 testes). Arquitetura em [`docs/DESENHO.md`](docs/DESENHO.md).

## Contribuir

Achou uma marca de IA que a gente não pega, um falso positivo ou um bug? Abra uma issue. Use um texto de exemplo:
nunca cole peça real, nome de parte, número de processo ou dado de cliente.

## Ecossistema aberto da JurisForce

- **[`JurisForce/acervo-juridico-brasileiro`](https://github.com/JurisForce/acervo-juridico-brasileiro)**: precedentes,
  enunciados, legislação e decisões judiciais com a fonte oficial preservada e atualização diária.
- **[`JurisForce/jurisforce-vade-mecum`](https://github.com/JurisForce/jurisforce-vade-mecum)**: CF/88 e códigos
  federais artigo por artigo, com histórico de alterações.
- **[`JurisForce/jurisforce-precedentes-vinculantes`](https://github.com/JurisForce/jurisforce-precedentes-vinculantes)**:
  súmulas, repercussão geral, repetitivos, IRDR e IAC com tese.
- **[`JurisForce/jurisforce-enunciados-juridicos`](https://github.com/JurisForce/jurisforce-enunciados-juridicos)**:
  enunciados CJF, ENFAM, FONAJE e outros, com URL oficial.

## Conheça a JurisForce

As JurisForce Skills nascem do mesmo princípio da JurisForce, o sistema operacional do caso jurídico: casos, estratégia,
prazos, equipe, financeiro e pesquisa no mesmo fluxo, com o contexto preservado e a fonte sempre à vista.
A tecnologia assiste; o advogado decide.

<p align="center">
  <a href="https://jurisforce.com.br">
    <img src=".github/assets/landing-jurisforce.png" alt="Página inicial da JurisForce" width="900">
  </a>
</p>

<p align="center"><a href="https://jurisforce.com.br"><b>Conheça a JurisForce em jurisforce.com.br →</b></a></p>

---

## Licença

[Apache-2.0](LICENSE). Copyright 2026 JurisForce Soluções em Tecnologia LTDA ([NOTICE](NOTICE)). A licença cobre o
código e os textos deste repositório; não cede as marcas JurisForce e JurisForceIA.

**Créditos.** Nenhum código ou texto de terceiros foi copiado. Ideias de referência: o guia "Signs of AI writing" da
Wikipedia e a página "Sinais de texto gerado por IA" da Wikipédia em português (CC BY-SA 4.0), o Jusmanizer (MIT; nome
e marca reservados pelo autor), blader/humanizer, slop-guard, writing-style-skill, write-like-me, humanizer-skill e
faststylometry. Detalhes em [`docs/pesquisa/repos-humanizacao.md`](docs/pesquisa/repos-humanizacao.md).
