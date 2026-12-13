# Fontes que o `coletar.py` lê

| `--fonte` | Onde fica | O que entra |
|---|---|---|
| `claude-code` | `~/.claude/projects/<projeto>/*.jsonl` (padrão) | mensagens digitadas pela pessoa. Saem: respostas da IA, saída de ferramenta, subagente (`isSidechain`), mensagem automática (`isMeta`, `promptSource: system`), tarefa passada por outra sessão |
| `claude-export` | `conversations.json` do export do claude.ai (Configurações → Privacidade → Exportar dados) | mensagens com `sender: human` |
| `chatgpt-export` | `conversations.json` do export do ChatGPT (Configurações → Controles de dados → Exportar) | mensagens com `author.role: user` |
| `codex` | `~/.codex/sessions/**/*.jsonl` (padrão) | `payload.role: user` |
| `arquivos` | pasta ou arquivo `.txt`, `.md`, `.docx` | o texto inteiro, com o `--registro` informado (`peca`, `email`, `parecer`) |

Em toda fonte de conversa o coletor também tira: bloco colado (`<pasted_content>`), citação com `>`, bloco de código, tags de sistema e mensagem com cara de texto de juízo (ementa, acórdão, sentença, "Vistos", "É o relatório"). Mensagem com menos de 12 palavras sai.

Limites conhecidos:
- Texto colado sem marcação (a pessoa colou a petição da outra parte direto na mensagem) passa. Por isso a amostra é mostrada à pessoa.
- PDF não é lido. Converta para DOCX ou TXT antes.
- Formatos de export mudam. Se o resumo der 0 aproveitadas com arquivo grande, o formato mudou: avise e não tente ler o arquivo à mão.
