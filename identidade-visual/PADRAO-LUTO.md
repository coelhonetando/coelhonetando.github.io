# Padrão de luto — Coelhonetando

Variante solicitada pelo responsável em 02/12/2026. Usar em homenagens de despedida e notas de pesar. As demais publicações continuam com fundo branco.

## Composição

- Preservar a estrutura do template oficial: logo CN à esquerda, nome COELHONETANDO em negrito e texto regular na mesma coluna à direita, fotografia predominante abaixo com cantos arredondados e créditos discretos alinhados à foto.
- Fundo preto (#000000), nome e corpo brancos (#FFFFFF), créditos cinza (#AAAAAA). Manter as cores da logo original; adaptar somente o contraste do nome para branco, preservando seu desenho tipográfico.
- Texto contínuo iniciado por coração branco e NOTA DE PESAR:, em Arial Regular ou Arimo Regular. Somente o nome do perfil é negrito.
- Respeitar dimensões 1080×1350, fonte 36 px, entrelinha 44 px; coluna do nome e texto x=192, y inicial do texto=158; foto e créditos x=27, largura da foto=1027, altura=770, raio=38. Estas são medidas de composição desta variante, não uma alteração do config.json do gerador geral. A foto começa 28 px após o bloco de texto. Créditos em 25 px, entrelinha 32 px.
- Quebra automática por palavras, sem Enter no corpo, sem justificar nem reduzir fonte para caber; encurtar a mensagem quando necessário.
- Preservar a fotografia real e o rosto. Permitir apenas recorte respeitoso e redimensionamento proporcional; não gerar, reconstruir ou retocar a pessoa. Priorizar enquadramento com espaço acima da cabeça.
- Não adicionar cruzes, anjos, velas, rosas, faixas, símbolos religiosos, efeitos ou decorações. Não incorporar mensagens religiosas.

## Conteúdo e cuidado editorial

- Nome e demais dados devem vir do material enviado ou de confirmação confiável. Não inventar idade, datas, causa da morte, profissão, velório ou sepultamento.
- Escrever com compaixão, amor e acolhimento. Reconhecer a perda com delicadeza, valorizar a trajetória apenas com fatos confirmados e oferecer um abraço de solidariedade aos familiares e amigos.
- Usar NOTA DE PESAR: como prefixo. Evitar ADEUS: como abertura isolada ou despedida seca. Não minimizar a dor com frases como “seja forte” ou “tudo acontece por um motivo”; não presumir sentimentos, intimidade ou crenças da família.
- Preferir frases naturais como “Recebemos com tristeza a notícia do falecimento de…”, “À família e aos amigos, nosso abraço e nossos sinceros sentimentos”. Adaptar à história real, sem repetir mecanicamente ou inventar qualidades.
- Não usar chamadas de engajamento, humor ou sensacionalismo.
- Registrar a procedência real da foto e da informação na apuração e no material de apoio, sem presumir autorização ou vínculo com a família. Não exibir na arte de luto rodapés técnicos como “enviada pelo leitor”, “autoria não informada” ou identificação de quem encaminhou o comunicado. Respeitar créditos obrigatórios de eventual licença ao selecionar a mídia.
- Usar “falecimento”; evitar “partida” e “adeus” no texto. Manter compaixão, carinho e solidariedade aos familiares e amigos.
- Recomendar ausência de música; sem hashtags promocionais nem incentivo de alcance. Entregar legenda sóbria e arquivo final; não publicar automaticamente.
- Não enviar retratos e dados pessoais ao repositório público apenas para documentar o padrão. O gerador recebe a foto localmente.

## Gerador

`scripts/gerar_luto.py` compõe esta variante a partir de `identidade-visual/TEMPLATE_OFICIAL.png`, fotografia local e fonte Arimo/Arial. Requer Pillow e Noto Color Emoji. O gerador mantém a logo recortada do template e o desenho do nome com contraste branco; não depende de geração de imagens. A arte é entregue para revisão do responsável; não implica aprovação automática de cada conteúdo.
