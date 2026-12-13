# Formato do perfil bruto (`perfil_bruto.json`)

Todas as chaves são obrigatórias, menos `registros` e `naoFazer`. O filtro (`perfil.py sanear`) tira qualquer item com número, nome em caixa alta, identificador de julgado, relator, e-mail, marcador de anonimização ou trecho entre aspas com mais de 8 palavras.

| Chave | Tipo | O que vai |
|---|---|---|
| `tom` | texto (até 300) | como soa: "seco e direto, sem adjetivo" |
| `formalidade` | 1 a 5 | 5 = muito formal, com latinismo e tratamento longo |
| `pessoaVerbal` | `primeira_singular`, `primeira_plural`, `terceira`, `impessoal`, `misto` | como a peça fala |
| `estrutura` | lista de `{secao, funcao}` (até 15) | seções na ordem, como a pessoa as titula |
| `abertura` | texto | como abre (endereçamento, qualificação), descrito |
| `fecho` | texto | como fecha (pedidos, fórmula final, local e data), descrito |
| `citacaoLei` | texto | forma: "art. X do CPC", "Lei Y, art. X" |
| `citacaoJurisprudencia` | texto | só a forma (ementa recuada? trecho curto entre aspas? rodapé?) |
| `paragrafos` | `{tamanho: curtos/medios/longos, usaTopicos, usaDestaques, observacao}` | |
| `vocabulario` | `{preferir: [...], evitar: [...]}` (até 25 cada) | expressões curtas, sem nome nem número |
| `registros` | `{peca, peca-inicial, peca-defesa, peca-recurso, email, parecer, conversa}` | como a voz muda por tipo de texto |
| `observacoes` | lista (até 10) | outras marcas |
| `naoFazer` | lista (até 10) | o que a pessoa nunca faz (ausências conspícuas) |

## Exemplo (fictício)

```json
{
  "tom": "seco, direto e concreto; afirma sem adjetivar e deixa o documento falar",
  "formalidade": 3,
  "pessoaVerbal": "terceira",
  "estrutura": [
    {"secao": "Fatos", "funcao": "o que aconteceu, com a prova entre parênteses"},
    {"secao": "Direito", "funcao": "artigo e consequência para o caso, sem doutrina"},
    {"secao": "Pedidos", "funcao": "alíneas curtas, cada uma com um pedido"}
  ],
  "abertura": "endereçamento em versal; qualificação curta; nome da ação em versal",
  "fecho": "'Pede deferimento.' sozinho, sem 'Termos em que'; local e data por extenso; nome e inscrição",
  "citacaoLei": "art. X do CDC, com sigla do código; parágrafo como 'art. X, § Y, do CDC'",
  "citacaoJurisprudencia": "não cita nas peças de exemplo; quando citar, prefere referência curta entre parênteses",
  "paragrafos": {"tamanho": "curtos", "usaTopicos": true, "usaDestaques": false, "observacao": "títulos numerados com algarismo e ponto"},
  "vocabulario": {"preferir": ["Pois bem.", "Em termos práticos:", "Requer, assim:"], "evitar": ["cumpre salientar", "data venia", "abrangente", "robusto"]},
  "registros": {"email": "mesma secura, sem fórmula forense, frases ainda mais curtas"},
  "observacoes": ["abre parágrafo de virada com 'Pois bem.'", "frases de duas a doze palavras alternadas com uma longa"],
  "naoFazer": ["não usa latim", "não usa adjetivo de ênfase", "não usa travessão"]
}
```
