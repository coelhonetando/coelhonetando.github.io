"""Composição determinística sobre um template original, sem IA."""
import argparse, json, copy, os, re
from pathlib import Path
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont, ImageOps

def carregar_fonte_editorial(caminho, tamanho, layout, estilo, papel):
    """Valida a face que Pillow realmente abriu, não o nome do arquivo."""
    opcoes = (layout["font"], layout["authorized_fallback"])
    permitidas = set()
    for opcao in opcoes:
        familia, peso = opcao.rsplit(" ", 1)
        if peso.casefold() != "regular":
            raise ValueError("A configuração deve identificar as faces regulares aprovadas.")
        familia = familia.casefold()
        permitidas.add((familia, estilo.casefold()))
        if familia == "chirp":
            permitidas.add(("twitter chirp", estilo.casefold()))
    arquivo = Path(caminho)
    if not arquivo.is_file():
        raise ValueError(f"Arquivo da fonte de {papel} não encontrado: {arquivo}")
    try:
        fonte = ImageFont.truetype(str(arquivo), tamanho)
    except OSError as erro:
        raise ValueError(f"Não foi possível abrir a fonte de {papel}: {arquivo}") from erro
    nome = fonte.getname()
    if tuple(parte.strip().casefold() for parte in nome) not in permitidas:
        esperadas = ", ".join(f"{opcao.rsplit(' ', 1)[0]} {estilo}" for opcao in opcoes)
        raise ValueError(
            f"Fonte não aprovada para {papel}: {' '.join(nome)}. Use {esperadas}."
        )
    return fonte


def salvar_png_sem_metadados(canvas, destino):
    """Exporta apenas os pixels RGB compostos; não altera os arquivos-fonte."""
    imagem = Image.new("RGB", canvas.size)
    imagem.paste(canvas)
    saida = BytesIO()
    imagem.save(saida, format="PNG")
    dados = saida.getvalue()

    # Um PNG RGB novo só precisa destes blocos. Garanta que nenhum bloco
    # textual (XMP/IPTC), EXIF ou de proveniência da entrada foi propagado.
    cabecalho = b"\x89PNG\r\n\x1a\n"
    if not dados.startswith(cabecalho):
        raise ValueError("Exportação não produziu um PNG válido.")
    pos = len(cabecalho)
    blocos = []
    while pos + 12 <= len(dados):
        tamanho = int.from_bytes(dados[pos:pos + 4], "big")
        tipo = dados[pos + 4:pos + 8]
        pos += tamanho + 12
        if pos > len(dados) or tipo not in {b"IHDR", b"IDAT", b"IEND"}:
            raise ValueError(f"Bloco inesperado no PNG exportado: {tipo!r}")
        blocos.append(tipo)
        if tipo == b"IEND":
            break
    if (
        pos != len(dados) or len(blocos) < 3
        or blocos[0] != b"IHDR" or blocos[-1] != b"IEND"
        or any(tipo != b"IDAT" for tipo in blocos[1:-1])
    ):
        raise ValueError("PNG exportado incompleto ou fora do padrão.")
    Path(destino).write_bytes(dados)


def render_title(canvas, lines, font, color, x, top, emoji, line_height, emoji_text_gap):
    """O emoji integra a primeira linha sem mudar o passo das linhas de base."""
    indent = emoji.width + emoji_text_gap
    bounds = []
    baseline = None
    for i, line in enumerate(lines):
        l, t, r, b = font.getbbox(line, anchor="ls")
        glyphs = Image.new("L", (r-l+4, b-t+4))
        ImageDraw.Draw(glyphs).text((2-l, 2-t), line, font=font, fill=255, anchor="ls")
        box = glyphs.getbbox()
        if not box:
            raise ValueError("Linha de chamada sem pixels visíveis.")
        ink_top = t + box[1] - 2
        glyphs = glyphs.crop(box)
        if baseline is None:
            baseline = top - ink_top
        y = baseline + i * line_height + ink_top
        left = x + (indent if i == 0 else 0)
        if left + glyphs.width > canvas.width:
            raise ValueError("A chamada ultrapassa a borda da arte.")
        canvas.paste(color, (left, y, left+glyphs.width, y+glyphs.height), glyphs)
        if i == 0:
            canvas.paste(emoji, (x, y + (glyphs.height-emoji.height)//2), emoji)
        if bounds and y <= bounds[-1][1]:
            raise ValueError("Linhas da chamada sem respiro. Encurte o título ou revise a fonte.")
        bounds.append((y, y+glyphs.height))
    return bounds


def main():
    p = argparse.ArgumentParser()
    for name in ("template","config","imagem","fonte","texto","credito","saida"):
        p.add_argument("--"+name, required=True)
    p.add_argument("--fonte-negrito", required=True, help="Chirp Bold ou Inter Bold")
    p.add_argument('--musica', help='Título da faixa escolhida para o assunto')
    p.add_argument('--artista', help='Artista da faixa')
    p.add_argument('--justificativa-musical', help='Relação concreta da música com a publicação')
    p.add_argument('--fonte-emoji', default=os.environ.get('EMOJI_FONT', '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'))
    p.add_argument('--imagem2', help='Segunda fotografia')
    p.add_argument('--fracao-esquerda', type=float, default=0.50)
    p.add_argument('--legenda', required=True, help='Legenda completa com exatamente cinco hashtags distintas no final')
    a = p.parse_args()
    if a.imagem2 and not 0.2 <= a.fracao_esquerda <= 0.8:
        p.error('Fração esquerda deve estar entre 0.2 e 0.8')
    musical = (a.musica, a.artista, a.justificativa_musical)
    if any(v is not None for v in musical) and not all(v and v.strip() for v in musical):
        p.error('Informe música, artista e justificativa musical juntos.')
    cfg = json.loads(Path(a.config).read_text(encoding="utf-8"))
    tags = re.findall(r"(?<!\w)#\w+", a.legenda)
    count = cfg.get("hashtag_count", 5)
    tail = " ".join(a.legenda.strip().split()[-count:])
    if len(tags) != count or len({t.casefold() for t in tags}) != count or tail != " ".join(tags):
        p.error(f"A legenda deve terminar com exatamente {count} hashtags distintas, sem hashtags adicionais.")
    layout=cfg["approved_alignment"]
    try:
        name_font=carregar_fonte_editorial(a.fonte_negrito,layout["name_font_px"],layout,"Bold","marca")
        font=carregar_fonte_editorial(a.fonte,layout["body_font_px"],layout,"Regular","título")
        cf=carregar_fonte_editorial(a.fonte,layout["credit_font_px"],layout,"Regular","crédito")
    except ValueError as erro:
        p.error(str(erro))
    original = Image.open(a.template).convert("RGB")
    W,H = cfg["width"],cfg["height"]
    if (W,H)!=(1080,1080):
        p.error("Formato obrigatório: 1080 × 1080.")
    # Extrair apenas os elementos originais do template de referência.
    ref = original.resize((1248,1248), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB",(W,H),"white")
    m=layout["outer_margin_px"]
    header_top = layout.get("header_top_margin_px", m + 4)
    header_side = layout.get("header_side_margin_px", m)
    logo=ref.crop((46,41,196,189)).resize((layout["logo_size_px"],layout["logo_size_px"]),Image.Resampling.LANCZOS)
    tx=layout["text_x_px"]
    canvas.paste(logo,(header_side,header_top))

    draw=ImageDraw.Draw(canvas)
    draw.text((tx,header_top),"COELHONETANDO",font=name_font,fill=layout["text_color"],anchor="lt")
    name_bottom=draw.textbbox((tx,header_top),"COELHONETANDO",font=name_font,anchor="lt")[3]
    value=" ".join(a.texto.split())
    prefixes=cfg["approved_alignment"]["prefixes"]
    prefix=next((v for v in prefixes if value.startswith(v)),None)
    if not prefix:
        p.error("Inicie a chamada com um prefixo editorial aprovado: "+", ".join(prefixes))
    emoji,rest=value.split(" ",1)
    ef=ImageFont.truetype(a.fonte_emoji,109)
    tile=Image.new("RGBA",(160,160))
    ed=ImageDraw.Draw(tile)
    ed.text((0,0),emoji,font=ef,embedded_color=True)
    bounds=tile.getbbox()
    if not bounds:
        p.error("Emoji não renderizado.")
    tile=tile.crop(bounds)
    _, cap_top, _, cap_bottom = font.getbbox("H", anchor="ls")
    tile.thumbnail((layout["emoji_size_px"], cap_bottom-cap_top), Image.Resampling.LANCZOS)
    tile=tile.crop(tile.getbbox())
    emoji_text_gap=layout.get("emoji_text_gap_px", 11)
    def wrap(value,font,width,first_indent=0):
        rows=[]
        line=""
        for word in value.split():
            candidate=(line+" "+word).strip()
            available=width-(first_indent if not rows else 0)
            if draw.textlength(candidate,font=font)>available:
                if not line:
                    p.error("Palavra excede a largura disponível.")
                rows.append(line)
                line=word
                if draw.textlength(line,font=font)>width:
                    p.error("Palavra excede a largura disponível.")
            else:
                line=candidate
        if line: rows.append(line)
        return rows
    indent=tile.width+emoji_text_gap
    rows=wrap(rest,font,W-header_side-tx,indent)
    y=name_bottom+layout["name_title_gap_px"]
    bounds = render_title(canvas, rows, font, layout["text_color"], tx, y, tile, layout["line_height_px"], emoji_text_gap)
    credit_rows=wrap(" ".join(a.credito.split()),cf,W-2*m)
    credit_y=H-m-26*len(credit_rows)
    last_bottom = bounds[-1][1]
    iy=max(header_top+layout["logo_size_px"], last_bottom)+layout["title_image_gap_px"]
    h=credit_y-10-iy
    w=W-2*m
    if h<round(H*.50):
        p.error("Chamada longa demais: resuma sem reduzir a fonte.")
    gap=layout["panel_gap_px"]
    panels=[(a.imagem,m,w)]
    if a.imagem2:
        w1=round((w-gap)*a.fracao_esquerda)
        panels=[(a.imagem,m,w1),(a.imagem2,m+w1+gap,w-gap-w1)]
    for source,x,pw in panels:
        photo=ImageOps.exif_transpose(Image.open(source)).convert("RGB")
        canvas.paste(ImageOps.fit(photo,(pw,h),method=Image.Resampling.LANCZOS),(x,iy))
    for i,line in enumerate(credit_rows):
        draw.text((m,credit_y+i*26),line,font=cf,fill="#444444",anchor="lt")
    salvar_png_sem_metadados(canvas, a.saida)
    Path(a.saida).with_suffix(".legenda.txt").write_text(a.legenda.strip()+"\n", encoding="utf-8")
    print("Validação visual obrigatória: emoji, alinhamento, recortes e créditos.")
    if all(musical):
        print(json.dumps({"musica": a.musica, "artista": a.artista, "justificativa": a.justificativa_musical}, ensure_ascii=False))
    else:
        print("Curadoria musical pendente: selecionar faixa coerente com o assunto conforme AGENTS.md.")

if __name__=="__main__":
    main()
