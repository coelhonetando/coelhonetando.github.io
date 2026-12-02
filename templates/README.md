# Gerador de posts

Usar o PNG original aprovado, não uma imagem regenerada. O arquivo config.json fica bloqueado até calibrar as caixas no original e confirmar a fonte Arial Regular. Cada caixa usa [x,y,largura,altura] em pixels; layout.text e layout.credit exigem box, font_size, line_height e color; layout.image exige box e radius. As três caixas devem compartilhar a margem esquerda. Usar caixas não sobrepostas e que não atinjam o cabeçalho. A foto é recortada proporcionalmente para preencher a caixa; verificar se o corte é aceitável. Não versionar fontes proprietárias ou mídias privadas.

Instalar: `pip install -r scripts/requirements.txt`.

Executar: `python scripts/gerar_post.py --template original.png --config templates/config.json --imagem foto.png --fonte /caminho/Arial.ttf --texto 'Texto' --credito 'Fonte' --saida post.png`.

A calibração e a revisão visual são obrigatórias antes do uso editorial.
