"""LUTO — padrão 2: composição editorial determinística de fotografia real."""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFont, ImageOps
from gerar_post import ink_mask, salvar_png_sem_metadados

W, H = 1080, 1350
BG = (16, 16, 16)
WHITE = (255, 255, 255)
LINE_GAP = 20


def approved_font(path, size, weight):
    font = ImageFont.truetype(path, size)
    family, actual_weight = font.getname()
    if family.casefold() not in {"inter", "chirp"} or actual_weight.casefold() != weight:
        raise ValueError(f"Fonte não aprovada: {family} {actual_weight}.")
    return font


def centered(canvas, text, font, y):
    mask, _ = ink_mask(text, font)
    x = (W - mask.width) // 2
    canvas.paste(WHITE, (x, y, x+mask.width, y+mask.height), mask)
    return y, y+mask.height


def header(canvas, bold):
    f = approved_font(bold, 29, "bold")
    chars = [ink_mask(c, f)[0] for c in "COELHONETANDO"]
    spacing = 11
    x = (W - sum(m.width for m in chars) - spacing*(len(chars)-1))//2
    for mask in chars:
        canvas.paste(WHITE, (x, 33, x+mask.width, 33+mask.height), mask)
        x += mask.width+spacing
    draw = ImageDraw.Draw(canvas)
    draw.line((211,42,301,42),fill=(87,87,87),width=2)
    draw.line((779,42,869,42),fill=(87,87,87),width=2)
    draw.rounded_rectangle((459,79,621,125),radius=23,fill=(68,68,68))
    f = approved_font(bold, 27, "bold")
    m, _ = ink_mask("LUTO", f)
    centered(canvas, "LUTO", f, 102-m.height//2)


def photographic_panel(path, crop):
    """A foto fornecida deve ser real, autorizada e já preservar a privacidade."""
    with Image.open(path) as source:
        photo = ImageOps.exif_transpose(source).convert("L")
    if crop is not None:
        x1,y1,x2,y2 = crop
        if not (0 <= x1 < x2 <= photo.width and 0 <= y1 < y2 <= photo.height):
            raise ValueError("Recorte fora da fotografia original.")
        photo = photo.crop(crop)
    photo = ImageOps.fit(photo, (W, H-340), Image.Resampling.LANCZOS)
    photo = ImageEnhance.Contrast(photo).enhance(1.20)
    # Vignette e transição discretas; não gerar nem reconstruir conteúdo.
    gw, gh = 108, 101
    mask = Image.new("L",(gw,gh))
    values = []
    for y in range(gh):
        yy = y*10
        for x in range(gw):
            xx = x*10
            vignette = min(1,max(.48,1-.28*(((xx-550)/710)**2+((yy-470)/760)**2)))
            footer = 1-.28*max(0,(yy-820)/190)
            values.append(round(255*.87*vignette*footer))
    mask.putdata(values)
    illumination = mask.resize(photo.size, Image.Resampling.BILINEAR)
    photo = ImageChops.multiply(photo, illumination).convert("RGB")
    # Cada linha se mistura gradualmente à cor do cabeçalho.
    fade = Image.new("L", (1, photo.height))
    values=[]
    for y in range(photo.height):
        t = max(0,min(1,(y-6)/165))
        values.append(round(255*t*t*(3-2*t)))
    fade.putdata(values)
    return photo, fade.resize(photo.size)


def render(imagem, linhas, credito, fonte_negrito, fonte_regular, saida, recorte=None):
    if not 1 <= len(linhas) <= 3 or any(not s.strip() for s in linhas):
        raise ValueError("Use de uma a três linhas completas e naturais.")
    if not credito.strip():
        raise ValueError("Informe o crédito fotográfico.")
    if Path(imagem).resolve() == Path(saida).resolve():
        raise ValueError("A fotografia original não pode ser sobrescrita.")
    if Path(saida).suffix.lower() != ".png":
        raise ValueError("A saída deve ser um PNG.")
    f=approved_font(fonte_negrito,60,"bold")
    credit_font=approved_font(fonte_regular,20,"regular")
    masks=[ink_mask(s,f)[0] for s in linhas]
    if any(m.width>980 for m in masks):
        raise ValueError("Manchete larga demais. Reescreva sem reduzir a fonte.")
    if ink_mask(credito, credit_font)[0].width>980:
        raise ValueError("Crédito longo demais.")
    canvas=Image.new("RGB",(W,H),BG)
    photo, fade=photographic_panel(imagem,recorte)
    canvas.paste(photo,(0,340),fade)
    header(canvas,fonte_negrito)
    height=sum(m.height for m in masks)+LINE_GAP*(len(masks)-1)
    y=round((166+362-height)/2)
    if y<145 or y+height>385:
        raise ValueError("Manchete não cabe no espaço aprovado.")
    bounds=[]
    for line in linhas:
        top,bottom=centered(canvas,line,f,y)
        bounds.append((top,bottom))
        y=bottom+LINE_GAP
    gaps=[y2-x1 for (_,x1),(y2,_) in zip(bounds,bounds[1:])]
    if any(gap!=LINE_GAP for gap in gaps):
        raise ValueError("Entrelinhas fora do padrão.")
    centered(canvas,credito,credit_font,1314)
    corners=Image.new("L",(W,H))
    ImageDraw.Draw(corners).rounded_rectangle((0,0,W-1,H-1),radius=42,fill=255)
    rounded=Image.new("RGB",(W,H),(0,0,0))
    rounded.paste(canvas,(0,0),corners)
    # Exportação de uma composição nova em RGB, sem copiar metadados incidentais
    # dos arquivos-fonte. Não use este fluxo para ocultar origem de conteúdo de IA.
    salvar_png_sem_metadados(rounded,saida)
    with Image.open(saida) as result:
        if result.size!=(W,H) or result.mode!="RGB" or ImageChops.difference(result,rounded).getbbox():
            raise ValueError("PNG exportado difere da composição validada.")
    preview=Path(saida).with_suffix(".previa.png")
    salvar_png_sem_metadados(rounded.resize((360,450),Image.Resampling.LANCZOS), preview)
    print(json.dumps({"formato":[W,H],"entrelinhas_px":gaps,"previa":str(preview),
                      "auditoria":"Conferir foto, crédito e composição em tamanho integral e celular."},
                     ensure_ascii=False))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("imagem","texto","credito","fonte-negrito","fonte-regular","saida"):
        p.add_argument("--"+name,required=True)
    p.add_argument("--recorte",nargs=4,type=int,metavar=("X1","Y1","X2","Y2"))
    a=p.parse_args()
    render(a.imagem,[s.strip() for s in a.texto.splitlines() if s.strip()],a.credito,
           a.fonte_negrito,a.fonte_regular,a.saida,a.recorte)


if __name__=="__main__":
    main()
