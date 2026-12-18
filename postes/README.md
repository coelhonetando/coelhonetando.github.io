# Mapa dos Postes de Coelho Neto

O cadastro está em `postes.json`. Uma entrada representa um poste físico; o campo `codigo` é a chave estável. Mais de uma lâmpada ou mais de um QR não criam pinos duplicados: registre `lampadas` e, quando existirem fichas distintas, liste `qrs` com `lado` e `url`.

Só preencha `latitude` e `longitude` depois de confirmar a posição física daquele poste em campo ou no cadastro oficial. Não use o centro da rua, o CEP ou o ponto aproximado do bairro. Um poste sem coordenadas aparece na lista, mas não vira pino, nem participa da busca por GPS. Os 150 metros limitam as sugestões, que não substituem a leitura do número na placa. O GPS só roda sob pedido e a posição não é gravada pelo portal.

Verifique o acesso público à ficha e confirme se o link de WhatsApp pertence ao canal informado na ficha. O botão só abre uma conversa com rascunho. O visitante decide se envia. Não inclua dados de moradores ou credenciais.

Primeira ficha conferida: BS03AA, QR público fornecido pelo responsável. O PDF tem o botão de atendimento com o código, mas não tem link de coordenadas. O cadastro, portanto, não contém posição estimada.

Testes: `node --test postes/dados.test.mjs`.
