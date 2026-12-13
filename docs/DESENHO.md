# Desenho

## Fluxo de dados do mapeador

```
histórico (Claude Code, claude.ai, ChatGPT, Codex)  ┐
peças .docx/.txt da própria pessoa                    ┘
        │  coletar.py (na máquina da pessoa)
        │   - só o que o humano escreveu
        │   - tira colado, citação, código, texto de juízo, subagente, automático
        │   - anonimiza ANTES de gravar
        ▼
trabalho.jsonl (anonimizado, temporário) ──► metricas.py ──► metricas.json (números, trigramas)
        │
        └──► amostrar.py ──► amostra pequena ──► MODELO lê (única parte que sai da máquina)
                                                   + entrevista de 5 perguntas
                                                   ▼
                                           perfil_bruto.json
                                                   │ perfil.py sanear (filtro de saída)
                                                   ▼
                                  pessoa revê e aprova ──► perfil.py salvar
                                                   ▼
            ~/.estilo-juridico/<apelido>/v000N/{perfil.json, perfil.md, metricas.json, fontes.json, consentimento.json}
            ~/.estilo-juridico/<apelido>/{ATIVO, CHANGELOG.md}
```

Arquivo de trabalho e pasta temporária são apagados no fim (`perfil.py limpar-trabalho`).

## Ciclo de uso

```
mapear ──► perfil v0001 ──► aplicar (REDIGIR/REESCREVER/AJUSTAR)
                               │ comparar.py (distância às métricas)
                               │ detectar.py --perfil (marcas de IA; vocabulário do autor liberado; limites calibrados)
                               │ fidelidade.py (nada sumiu; julgado/lei/processo novo = BLOQUEIO)
                               ▼
                       advogado edita e assina
                               │
                     calibrar (diff_edicoes.py) ──► propõe ajustes ──► OK ──► perfil v0002
```

## Decisões de desenho

| Decisão | Por quê |
|---|---|
| Scripts em Python só com biblioteca padrão | roda em qualquer máquina com Python, sem `pip install`; nada de dependência para auditar |
| O modelo não lê o histórico bruto | o histórico tem dado de cliente; a leitura por script anonimiza antes. É a principal medida de minimização |
| Perfil em arquivo, não na memória do agente | versão, diff, exclusão, portabilidade entre Claude, Codex e outros |
| Filtro de saída igual ao do MCP da JurisForce (`server/src/mcp/estilo/perfil.ts`) | mesma regra de "só forma" no produto e nas skills; o perfil pode migrar para o MCP |
| Métricas por registro (`peca`, `conversa`, `email`, `parecer`) | conversa com IA é fonte de voz e preferências, não de estrutura de peça. Misturar distorce |
| Limites do revisor calibrados pelo perfil | travessão ou tópico em excesso não é marca de IA em quem sempre escreveu assim (ideia do `sg-fit` do slop-guard) |
| Peso 1 só conta em série | uma fórmula forense isolada não é IA; a série é |
| Fidelidade com BLOQUEIO | o pior erro de IA em peça é fonte inventada; reescrita de estilo não pode criar fonte |
| Cada skill com cópia do módulo comum + teste de hash | instalação de uma skill sozinha funciona; a divergência é pega no teste |

## Relação com o produto JurisForce

- O MCP da JurisForce já tem as ferramentas `estilo_*` na `develop` (PR #698 mergeado, commit 371c47536, flag `estilo_escrita` desligada), com o mesmo esquema de perfil. Estas skills são a versão local e aberta do mesmo conceito e podem ler um perfil exportado do MCP, ou exportar para ele.
- O PMAP (`prompts/jurisforce-pmap/05_redator.md`, P7 "Estilo do DNA") consome um "DNA do escritório"; o `perfil.md` pode servir de DNA.
