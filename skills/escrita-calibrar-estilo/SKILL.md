---
name: escrita-calibrar-estilo
description: Use quando o advogado editar um texto feito por IA e mandar a versão final, ou disser "eu não escrevo assim". Extrai o que ele corrigiu e propõe uma nova versão do perfil de estilo, só com o OK dele.
---

# Calibrar o perfil com as correções do advogado

A melhor fonte de estilo é o que a pessoa **muda** no rascunho da IA. Esta skill transforma essas mudanças em ajustes do perfil.

Scripts em `scripts/`; o gerenciador de perfis está em `<skills>/escrita-mapear-estilo/scripts/perfil.py`. Rode com `python -I`.

## Quando usar

- A pessoa devolveu a versão assinada de um texto que a IA rascunhou.
- A pessoa corrigiu a voz na conversa ("tira o 'cumpre salientar'", "eu não uso latim").
- Há uma pasta com pares antigos `NOME.rascunho.txt` / `NOME.final.txt`.

Sem perfil ainda: rode `escrita-mapear-estilo` primeiro.

## Passos

1. Pergunte se pode usar os textos para ajustar o perfil (mesmo consentimento do mapeador: forma e tom, nada de conteúdo).
2. Grave rascunho e final em arquivos de trabalho e rode:
   ```bash
   python -I scripts/diff_edicoes.py rascunho.txt final.txt
   python -I scripts/diff_edicoes.py --pares PASTA      # vários pares de uma vez
   ```
   O script anonimiza e ignora mudança com número ou marcador (é fato, não estilo).
3. Leia os sinais e separe:
   - **estilo** (troca de expressão, corte de adjetivo, frase mais curta, fórmula de fecho): entra;
   - **conteúdo** (tese, pedido, fato, prova): não entra.
   Um par só dá pista; mudança vira regra quando aparece em 2+ pares ou quando a pessoa a disse com todas as letras.
4. Proponha as mudanças como lista curta, cada uma com a evidência ("cortou 'cumpre salientar' em 3 de 4 pares"):
   - `vocabulario.evitar` / `naoFazer`: o que ele sempre corta;
   - `vocabulario.preferir`: o que ele sempre põe;
   - `paragrafos`, `observacoes`: ritmo e forma.
5. Com o OK, gere a nova versão a partir da ativa:
   ```bash
   python -I <mapear>/scripts/perfil.py mostrar --apelido A        # leia o perfil.json da versão ativa
   # escreva perfil_ajustado.json = perfil ativo + mudanças aprovadas
   python -I <mapear>/scripts/perfil.py salvar --apelido A --perfil perfil_ajustado.json \
     --metricas <versao_ativa>/metricas.json --fontes <versao_ativa>/fontes.json \
     --consentimento <versao_ativa>/consentimento.json --nota "calibragem: 4 pares, corta preâmbulos"
   python -I <mapear>/scripts/perfil.py diff --apelido A --de v0001 --para v0002
   ```
6. Mostre o diff e apague os arquivos de trabalho.

Correção dita na conversa ("não uso latim") pode virar regra na hora, mas também só com o OK para salvar uma nova versão. Nunca altere o perfil em silêncio.
