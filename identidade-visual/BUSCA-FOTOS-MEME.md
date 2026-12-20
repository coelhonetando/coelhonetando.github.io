# Busca de fotos para memes (Coelhonetando)

Sem assinatura, token ou bibliotecas extras; requer Python 3.9+. Não raspa o Google nem publica.
A busca envia apenas os termos escolhidos ao Openverse. Use termos públicos e não inclua dados pessoais.

```sh
python3 scripts/buscar_fotos_meme.py "placa pintada errado no asfalto" \
  --variante "sinalização erro de grafia" --json
```

A saída traz links do Google Imagens e candidatas de busca automática (API pública do
[Openverse](https://api.openverse.org/v1/), [código-fonte no GitHub](https://github.com/WordPress/openverse)).
Busca em perfis de fotografia no Flickr, não em Wikimedia ou imagens de stock. O índice
pode devolver republicações ou locais errados: por isso nenhuma candidata é aprovada pelo script.
Não aceita licenças com restrição comercial ou sem derivações; confira a licença do autor original.
A cobertura é limitada, sobretudo para cenas locais. Se a API cair ou não achar boas candidatas,
abra o link do Google Imagens e prossiga pela fonte original. A troca de motor não dispensa o Google
Imagens como ponto de partida visual quando ele estiver disponível.

## Usar no chat do Coelhonetando

Diga: **"Procure uma foto para meme pelo script do GitHub."** O assistente, quando tiver acesso ao
repositório e a um ambiente de execução, traduz a ideia em até três descrições visuais, roda o script e
abre os melhores resultados para checar se a imagem é real, do Brasil, tem autorização e se mostra
um detalhe que entrega a piada. A ligação é pelo código do repositório, não um aplicativo MCP instalado.

A arte continua sendo feita pelo fluxo oficial (`scripts/gerar_post.py` e `templates/config.json`).
A referência de meme orienta a piada, não substitui o template. Se a imagem não sustenta a frase sem
explicação, troque a cena. Não confunda a página do autor com um crédito inventado pelo índice.
