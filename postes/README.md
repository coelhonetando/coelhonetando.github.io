# Mapa dos Postes de Coelho Neto

O cadastro está em `postes.json`. Uma entrada representa um poste físico; o campo `codigo` é a chave estável. Mais de uma lâmpada ou mais de um QR não criam pinos duplicados: registre `lampadas` e, quando existirem fichas distintas, liste `qrs` com `lado` e `url`.

Só preencha `latitude` e `longitude` depois de confirmar a posição física daquele poste em campo ou no cadastro oficial. Não use o centro da rua, o CEP ou o ponto aproximado do bairro. Um poste sem coordenadas aparece na lista, mas não vira pino, nem participa da busca por GPS. Os 150 metros limitam as sugestões, que não substituem a leitura do número na placa. O GPS só roda sob pedido e a posição não é gravada pelo portal.

Verifique o acesso público à ficha e confirme se o link de WhatsApp pertence ao canal informado na ficha. O botão só abre uma conversa com rascunho. O visitante decide se envia. Não inclua dados de moradores ou credenciais.

Primeira ficha conferida: BS03AA, QR público fornecido pelo responsável. O PDF tem o botão de atendimento com o código, mas não tem link de coordenadas. O cadastro, portanto, não contém posição estimada.

Testes: `node --test postes/dados.test.mjs`.

## Google Maps e exportação

A página exibe Google Maps. O cadastro separa as ruas dos postes; selecionar um item com coordenadas abre o ponto correspondente. Quando a posição de uma rua ainda não foi confirmada, o botão somente busca o nome da via e não declara os resultados do Google como dados do projeto.

Registre uma referência confirmada de rua no arquivo `ruas.json`, com `rua`, `bairro`, `latitude` e `longitude`. Use o mesmo nome de rua e bairro da ficha para agrupar os postes. Não use a referência da rua como posição de um poste. Uma rua conhecida pelo cadastro mas sem referência confirmada é derivada automaticamente das fichas, sem copiar coordenadas dos postes.

O CSV inclui as fichas e indica a situação das coordenadas. O KML exporta apenas pinos confirmados, em pastas separadas para ruas e postes. Importe o KML no Google My Maps para ver o conjunto no mesmo mapa. O mapa incorporado no site mostra um ponto selecionado por vez.
