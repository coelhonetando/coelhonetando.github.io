# Gerador de posts (notícia quadrada)

Use o PNG original aprovado e fotos reais verificadas. A configuração vigente define fonte Chirp Regular ou Inter Regular autorizada, 46 px; logo, cabeçalho, margens, texto e imagens não devem ser substituídos. O gerador calcula os limites visíveis de cada linha e mantém 20 px de entrelinha dentro de cada bloco (blocos de duas linhas a partir de quatro). O texto tem que ser natural, jornalístico e direto; evite chamadas artificiais. Não é feito nenhum julgamento automático da veracidade do texto: confirme os fatos e revise visualmente no tamanho de celular. A quebra automática equilibra as linhas; é possível fornecer quebras manuais com newline para preservar um título aprovado.

Instalar: `pip install -r scripts/requirements.txt`.

Executar: `python scripts/gerar_post.py --template original.png --config templates/config.json --imagem foto.png --fonte /caminho/Inter_400Regular.ttf --fonte-negrito /caminho/Inter_700Bold.ttf --texto '🚨 URGENTE: Título factual verificado' --credito 'Foto: Autor' --legenda 'Legenda completa #a #b #c #d #e' --saida post.png`.

O crédito aparece na legenda, não abaixo da fotografia. Não versionar fontes proprietárias ou mídias privadas. A revisão visual continua obrigatória.
