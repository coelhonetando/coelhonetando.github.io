"""Composição determinística sobre um template original, sem IA."""
import argparse, json, copy, os, re
from pathlib import Path
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageChops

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


def ink_mask(line, font):
    """Máscara recortada aos pixels efetivamente visíveis e posição da linha de base."""
    l, t, r, b = font.getbbox(line, anchor="ls")
    mask = Image.new("L", (r-l+4, b-t+4))
    ImageDraw.Draw(mask).text((2-l, 2-t), line, font=font, fill=255, anchor="ls")
    box = mask.getbbox()
    if not box:
        raise ValueError("Linha de chamada sem pixels visíveis.")
    return mask.crop(box), t + box[1] - 2


def render_title(canvas, lines, font, color, x, top, emoji, line_gap, emoji_text_gap, paragraph_gap):
    """Renderiza a tinta e bloqueia diferenças de ritmo óptico antes de exportar.

    Entrelinhas iguais por caixa de tinta não bastam: a distância entre as
    bases visuais também deve ser igual. Acentos, descendentes e emoji não
    podem provocar uma linha opticamente mais afastada das demais.
    """
    bounds = []
    letters = []
    baselines = []
    optical_gaps = []
    indent = emoji.width + emoji_text_gap
    for i, line in enumerate(lines):
        mask, ink_top = ink_mask(line, font)
        left = x + (indent if i == 0 else 0)
        if left + mask.width > canvas.width:
            raise ValueError("A chamada ultrapassa a borda da arte.")
        if i == 0:
            baseline = top - min(ink_top, -emoji.height)
            y = baseline + ink_top
        else:
            new_paragraph = len(lines) >= 4 and i % 2 == 0
            gap = paragraph_gap if new_paragraph else line_gap
            y = letters[-1][3] + gap
            baseline = y - ink_top
            if not new_paragraph:
                optical_gaps.append(baseline - baselines[-1])
        canvas.paste(color, (left, y, left + mask.width, y + mask.height), mask)
        bottom = y + mask.height
        row_top = y
        if i == 0:
            canvas.paste(emoji, (x, baseline - emoji.height), emoji)
            row_top = min(y, baseline - emoji.height)
            bottom = max(bottom, baseline)
        bounds.append((row_top, bottom))
        letters.append((left, y, left + mask.width, y + mask.height))
        baselines.append(baseline)

    # Bloqueia a aparência irregular mesmo quando os vãos de tinta são iguais.
    # A solução é reescrever/requebrar as linhas, não mexer no tamanho da fonte.
    if optical_gaps and max(optical_gaps) - min(optical_gaps) > 2:
        raise ValueError(
            f"Entrelinhas visualmente irregulares (bases: {optical_gaps}px). "
            "Reescreva as quebras para equilibrar acentos e descendentes, "
            "preservando 20px de tinta e a fonte oficial."
        )

    # Conferência da tinta real no quadro, separadamente do emoji.
    measured = []
    for left, y0, right, y1 in letters:
        roi = canvas.crop((left, y0, right, y1))
        ink = ImageChops.difference(roi, Image.new("RGB", roi.size, "white")).getbbox()
        if not ink:
            raise ValueError("Linha sem tinta no quadro composto.")
        measured.append((y0 + ink[1], y0 + ink[3]))
    for i in range(1, len(measured)):
        expected = paragraph_gap if len(lines) >= 4 and i % 2 == 0 else line_gap
        actual = measured[i][0] - measured[i-1][1]
        if abs(actual - expected) > 1:
            raise ValueError(f"Entrelinha {i}: {actual}px; esperado {expected}px.")
    print(f"Entrelinhas verificadas: bases {optical_gaps}px; tinta "
          f"{[measured[i][0]-measured[i-1][1] for i in range(1,len(measured))]}px.")
    return bounds


def balanced_wrap(value, font, width, first_indent=0):
    """Menor número de linhas, com larguras próximas e sem separar locuções curtas."""
    from functools import lru_cache
    words = value.split()
    last = len(words)
    weak_end = {"a", "o", "as", "os", "de", "do", "da", "dos", "das",
                "em", "no", "na", "nos", "nas", "por", "para", "com", "e", "que"}
    @lru_cache(None)
    def measure(i, j):
        return ink_mask(" ".join(words[i:j]), font)[0].width

    for count in range(1, last+1):
        @lru_cache(None)
        def best(i, row):
            if row == count:
                return (0, []) if i == last else None
            result = None
            indent = first_indent if row == 0 else 0
            remaining = count - row - 1
            for j in range(i+1, last-remaining+1):
                used = measure(i, j) + indent
                if used > width:
                    continue
                tail = best(j, row+1)
                if tail is None:
                    continue
                orphan = j < last and words[j-1].lower() in weak_end
                if j == 1 and words[0].endswith(":") and count > 1:
                    continue
                score = (width-used)**2 + tail[0] + (width**2 if orphan else 0)
                if result is None or score < result[0]:
                    result = (score, [" ".join(words[i:j])] + tail[1])
            return result
        result = best(0, 0)
        if result:
            return result[1]
    raise ValueError("Palavra excede a largura disponível.")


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
    original = Image.open(a.template).convert("RGB")
    W,H = cfg["width"],cfg["height"]
    if (W,H)!=(1080,1080):
        p.error("Formato obrigatório: 1080 × 1080.")
    # Extrair apenas os elementos originais do template de referência.
    ref = original.resize((1248,1248), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB",(W,H),"white")
    layout=cfg["approved_alignment"]
    m=layout["outer_margin_px"]
    header_top = layout.get("header_top_margin_px", m + 4)
    header_side = layout.get("header_side_margin_px", m)
    logo=ref.crop((46,41,196,189)).resize((layout["logo_size_px"],layout["logo_size_px"]),Image.Resampling.LANCZOS)
    name_font=ImageFont.truetype(a.fonte_negrito,layout["name_font_px"])
    tx=layout["text_x_px"]
    canvas.paste(logo,(header_side,header_top))

    draw=ImageDraw.Draw(canvas)
    font=ImageFont.truetype(a.fonte,layout["body_font_px"])
    family, weight = font.getname()
    if family.lower() not in {"chirp", "inter", "inter regular", "chirp regular"} or weight.lower() != "regular":
        p.error("Fonte da chamada não aprovada: "+family+" "+weight)
    handle_font=ImageFont.truetype(a.fonte,layout["handle_font_px"])
    name_mask,_=ink_mask("COELHONETANDO",name_font)
    handle_mask,_=ink_mask(layout["handle_text"],handle_font)
    block_h=name_mask.height+8+handle_mask.height
    name_y=header_top+(layout["logo_size_px"]-block_h)//2+3
    canvas.paste(layout["text_color"],(tx,name_y,tx+name_mask.width,name_y+name_mask.height),name_mask)
    handle_y=name_y+name_mask.height+8
    canvas.paste(layout["text_color"],(tx,handle_y,tx+handle_mask.width,handle_y+handle_mask.height),handle_mask)
    header_bottom=max(header_top+layout["logo_size_px"],handle_y+handle_mask.height)
    # O PNG quadrado aprovado já contém o cabeçalho final: preserve seus pixels.
    # A faixa aprovada não inclui a chamada nem o conteúdo fotográfico.
    if original.size == (W,H):
        header = original.crop((0,0,W,layout["approved_header_height_px"]))
        # A borda antialias pode conter pixels quase brancos fora da marca.
        # Ignore apenas esses pixels na medição, preserve o cabeçalho integral.
        visible = ImageChops.darker(ImageChops.darker(*header.split()[:2]), header.split()[2])
        logo_box = visible.point(lambda p: 255 if p < 240 else 0).getbbox()
        if logo_box and logo_box[0] == header_side and logo_box[1] == header_top:
            canvas.paste(header,(0,0))
            header_bottom=logo_box[3]
    cf=ImageFont.truetype(a.fonte,layout["credit_font_px"])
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
    tile.thumbnail((layout["body_font_px"]+3, layout["body_font_px"]+3), Image.Resampling.LANCZOS)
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
    title_x=layout["title_x_px"]
    if "\n" in a.texto.strip():
        rows = [row.strip() for row in a.texto.strip().splitlines() if row.strip()]
        rows[0] = rows[0].split(" ",1)[1]
        if any(ink_mask(row,font)[0].width+(indent if i==0 else 0)>W-title_x-header_side for i,row in enumerate(rows)):
            p.error("Quebra manual excede a largura disponível.")
    else:
        rows=balanced_wrap(rest,font,W-title_x-header_side,indent)
    single_gap = layout["single_line_gap_px"] if len(rows)==1 else None
    y=header_bottom+(single_gap or layout["name_title_gap_px"])
    bounds = render_title(canvas, rows, font, layout["text_color"], title_x, y, tile, layout["title_visible_line_gap_px"], emoji_text_gap, layout["title_paragraph_gap_px"])
    last_bottom = bounds[-1][1]
    iy=last_bottom+(single_gap or layout["title_image_gap_px"])
    h=H-layout.get("bottom_margin_px", m)-iy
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
    salvar_png_sem_metadados(canvas, a.saida)
    with Image.open(a.saida) as exported:
        if exported.size != canvas.size or ImageChops.difference(
                exported.convert("RGB"), canvas).getbbox():
            Path(a.saida).unlink(missing_ok=True)
            raise ValueError("Arquivo exportado difere dos pixels auditados.")
    legenda = a.legenda.strip()
    credito = a.credito.strip()
    if credito and credito.casefold() not in legenda.casefold():
        corpo = legenda[:legenda.rfind(tags[0])].rstrip()
        legenda = corpo+"\n\n"+credito+"\n\n"+" ".join(tags)
    Path(a.saida).with_suffix(".legenda.txt").write_text(legenda+"\n", encoding="utf-8")
    print("Validação visual obrigatória: emoji, alinhamento, recortes e créditos.")
    if all(musical):
        print(json.dumps({"musica": a.musica, "artista": a.artista, "justificativa": a.justificativa_musical}, ensure_ascii=False))
    else:
        print("Curadoria musical pendente: selecionar faixa coerente com o assunto conforme AGENTS.md.")

if __name__=="__main__":
    main()
