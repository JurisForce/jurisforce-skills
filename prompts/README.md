# Prompts por modelo

As skills (`skills/`) são o caminho principal: Claude Code, Codex e Antigravity leem SKILL.md direto (o hub de skills copia para `~/.claude/skills`, `~/.codex/skills` e `~/.gemini/config/skills`). Estes prompts servem para o resto: chat web (claude.ai, ChatGPT, Gemini, DeepSeek), chamada por API e modelo local.

Cada arquivo traz as mesmas quatro tarefas, escritas do jeito que aquele modelo segue melhor:

| Arquivo | Modelo | Quando usar |
|---|---|---|
| [claude.md](claude.md) | Claude (claude.ai, API) | peça longa, revisão fina; segue instrução ao pé da letra |
| [gpt.md](gpt.md) | GPT (ChatGPT, API) | perfil em JSON com schema estrito; peça com esforço de raciocínio ajustável |
| [gemini.md](gemini.md) | Gemini (app, API, Antigravity) | muito contexto de uma vez (várias peças do mesmo caso) |
| [deepseek.md](deepseek.md) | DeepSeek (API, TokenRouter) | segunda opinião barata; só com texto sintético ou anonimizado no endpoint grátis |
| [local-abertos.md](local-abertos.md) | modelos abertos locais (Ollama, LM Studio) | sigilo: nada sai da máquina |

## As quatro tarefas

1. **MAPEAR**: métricas + amostra anonimizada + entrevista → `perfil_bruto.json` no formato de `skills/escrita-mapear-estilo/references/formato-perfil.md`. Depois: `perfil.py sanear` e `perfil.py salvar`.
2. **APLICAR**: redigir, reescrever ou ajustar um texto no perfil.
3. **REVISAR**: apontar ou corrigir "cara de IA" sem mudar fato.
4. **CALIBRAR**: transformar a saída de `diff_edicoes.py` em proposta de ajuste do perfil.

## Variáveis

| Variável | O que entra | De onde vem |
|---|---|---|
| `{{PERFIL}}` | o `perfil.md` da versão ativa | `perfil.py mostrar --apelido A` |
| `{{PERFIL_JSON}}` | o `perfil.json` da versão ativa (só no CALIBRAR) | pasta da versão |
| `{{REGISTRO}}` | `peca`, `peca-inicial`, `peca-defesa`, `peca-recurso`, `parecer`, `email` | quem pede |
| `{{MODO}}` | `REDIGIR`, `REESCREVER` ou `AJUSTAR` | quem pede |
| `{{BRIEFING}}` | fatos, documentos, pedidos e fontes já conferidas (REDIGIR) | quem pede |
| `{{TEXTO}}` | texto a reescrever, ajustar ou revisar | quem pede |
| `{{METRICAS}}` | `metricas.json` | `metricas.py` |
| `{{AMOSTRA}}` | trechos anonimizados | `amostrar.py` |
| `{{ENTREVISTA}}` | respostas às 5 perguntas do mapeador | quem pede |
| `{{SINAIS}}` | saída do `diff_edicoes.py` | `diff_edicoes.py` |

## O núcleo que nenhum prompt muda

Está em [nucleo.md](nucleo.md). Todo prompt daqui carrega essas regras, com a forma que o modelo segue melhor. Se mudar uma regra, mude no núcleo e nos cinco arquivos (o teste `TestPrompts` confere as marcas mínimas).

## Depois da resposta, sempre os scripts

Nenhum modelo confere a si mesmo com segurança. Grave a saída e rode:

```bash
python -I skills/escrita-aplicar-estilo/scripts/comparar.py saida.txt --perfil <pasta-da-versao> --registro peca
python -I skills/escrita-revisor-anti-ia/scripts/detectar.py saida.txt --perfil <pasta-da-versao>
python -I skills/escrita-revisor-anti-ia/scripts/fidelidade.py original.txt saida.txt          # REESCREVER/AJUSTAR
python -I skills/escrita-revisor-anti-ia/scripts/fidelidade.py briefing.txt saida.txt --modo redigir
```

`BLOQUEIO` (julgado, lei ou processo que não estava na entrada) não se entrega, venha de qual modelo vier.

## Dado de cliente

- Em chat web e API de nuvem, o texto sai da máquina. Peça sob segredo de justiça ou com dado sensível: use [local-abertos.md](local-abertos.md) ou anonimize antes. [CONFERIR] base legal e termos de cada provedor.
- Endpoint grátis (DeepSeek free no TokenRouter, por exemplo): só texto sintético ou anonimizado. Os termos de uso de dados variam por provedor. [CONFERIR]

## Como cada modelo funciona (o que muda no prompt)

| | Claude | GPT | Gemini | DeepSeek | Local |
|---|---|---|---|---|---|
| Onde vão as regras | system | developer/system | system instruction | **mensagem do usuário** (o mais robusto entre provedores) | system curto + regra repetida no fim |
| Onde vão os dados | no topo, em tags XML | blocos delimitados | antes da pergunta | antes da tarefa | só o essencial (janela pequena) |
| Onde vai a tarefa | no fim | no fim | no fim, "com base no acima" | no fim | no fim, repetida |
| Temperatura | padrão | não se usa nos modelos de raciocínio | **deixe 1.0** | ignorada no modo de raciocínio | baixa, conforme o card do modelo |
| Raciocínio | effort / thinking | `reasoning.effort` | `thinking_level` | `reasoning_effort`; o raciocínio consome `max_tokens` | `/think` e `/no_think` em alguns (Qwen) [CONFERIR] |
| Formato de saída | tag `<texto>` | texto puro; JSON por Structured Outputs | delimitadores; JSON por `response_schema` | delimitadores | delimitadores |
| Vício a compensar | travessão, "não é X, é Y", tríade | "não apenas… mas também", rótulo em negrito | encurta, põe título e lista | preâmbulo, negrito, "Em síntese" | esquece regra no meio do texto longo |

## Fontes

- Anthropic, Prompting best practices (XML, dados longos no topo): https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/use-xml-tags e https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/long-context-tips
- OpenAI, GPT-5 prompting guide (`reasoning.effort`, `text.verbosity`, instruções contraditórias): https://developers.openai.com/cookbook/examples/gpt-5/gpt-5_prompting_guide e https://developers.openai.com/api/docs/guides/latest-model/gpt-5
- Google, Gemini 3 prompting guide (temperatura 1.0, pergunta depois dos dados, restrição ampla demais é aplicada além da conta): https://docs.cloud.google.com/vertex-ai/generative-ai/docs/start/gemini-3-prompting-guide e https://developers.googleblog.com/new-gemini-api-updates-for-gemini-3/
- DeepSeek, Thinking Mode (temperatura sem efeito no modo de raciocínio, `reasoning_effort`): https://api-docs.deepseek.com/guides/thinking_mode/

Versões mudam rápido. O que é de versão específica está marcado [CONFERIR].
