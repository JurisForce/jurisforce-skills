# Catálogo comentado (exemplos fictícios)

Os padrões executáveis ficam em `padroes.json`. Aqui, o porquê e um antes/depois de cada grupo. Ideias de origem: guia "Signs of AI writing" da Wikipedia e a página "Sinais de texto gerado por IA" da Wikipédia em português (CC BY-SA, só a ideia), Jusmanizer e blader/humanizer (MIT, só a ideia; nenhum texto ou código copiado), revisor do PMAP da JurisForce.

| Peso | Significado |
|---|---|
| 3 | quase sempre IA ou erro que impede protocolar: corrija sempre |
| 2 | suspeito: corrija, salvo se for voz do autor |
| 1 | só conta em série (3+ no texto) |

## chatbot — rastro de conversa (peso 3)
Antes: "Claro! Segue abaixo a minuta. Espero que ajude!"
Depois: (apague; entregue só a peça)

## muleta — anúncio no lugar da afirmação (peso 1–2)
Antes: "É importante ressaltar que a ré foi notificada."
Depois: "A ré foi notificada (Doc. 4)."

## estrutura — contraste fabricado, pergunta retórica, gerúndio de fecho (peso 2)
Antes: "Não se trata apenas de atraso, mas sim de descumprimento contratual, evidenciando a má-fé."
Depois: "A ré descumpriu o contrato: não entregou o imóvel no prazo da cláusula sexta."
Exceção: o contraste é legítimo quando X é alegação real da outra parte ("Não se trata de mero aborrecimento, como diz a contestação: ...").

## formatacao — markdown, emoji, travessão, Title Case (peso 1–3)
Antes: "## Da Responsabilidade Objetiva Do Fornecedor"
Depois: "DA RESPONSABILIDADE DO FORNECEDOR" (ou o título como o autor escreve)
O travessão só conta acima do teto, e o teto sobe se o autor usa travessão.

## calco — inglês traduzido (peso 1–2)
Antes: "É preciso endereçar a questão da prescrição."
Depois: "Resta enfrentar a prescrição."

## juridico — fonte vaga ou incompleta (peso 2–3)
Antes: "Conforme pacífica jurisprudência do STJ, o dano é presumido."
Depois: "[CONFERIR: precedente do STJ sobre dano presumido neste tipo de caso]" e pergunte à pessoa.
Julgado sem relator, órgão ou data: confira na fonte oficial antes de protocolar.

## juridiques — ênfase vazia (peso 1)
Antes: "A conduta é flagrantemente e absolutamente ilegal."
Depois: "A conduta viola o art. X do CDC." (com o artigo do caso)
"Manifestamente" não conta: é termo do CPC ("manifestamente inadmissível").

## juridiques e muleta — padrões de reforço (peso 1–2)
- Superlativo de importância (peso 2). Antes: "A questão é de suma importância." Depois: diga o efeito concreto ("Sem a perícia, o laudo da ré fica sem contraprova.").
- Dupla negação enfática (peso 2). Antes: "Não há como negar que a ré foi notificada." Depois: "A ré foi notificada (Doc. 4)."
- Metáfora de percurso (peso 2). Antes: "Ao longo de sua trajetória, a autora sempre pagou." Depois: "A autora pagou as 36 parcelas."
- Ponte anunciada (peso 1, só em série). Antes: "Passemos à análise do mérito. Cumpre analisar o dano." Depois: entre direto no ponto. "Vejamos" não conta: é comum em peça humana.
- Fecho consolidatório (peso 1, só em série). "Resta demonstrado" é fórmula real; o sinal é a repetição ("resta sobejamente evidenciado", "mostra-se inquestionável").
- Nominalização em cadeia (peso 1, só em série). Antes: "a realização do pagamento". Depois: "pagou".

## Ritmo (alertas do script)
- Frases todas do mesmo tamanho (variação abaixo de 0,35): alterne frase curta e longa.
- Período acima de 60 palavras: quebre.
- A mesma parte com três nomes ("a autora", "a requerente", "a consumidora"): fique com um.
- Tríade em excesso ("clara, objetiva e inequívoca"): fique com o item que importa.
