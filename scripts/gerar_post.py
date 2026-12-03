"""Composição determinística sobre um template original, sem IA."""
import argparse, json, copy
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

def main():
    p = argparse.ArgumentParser()
    for name in ("template","config","imagem","fonte","texto","credito","saida"):
        p.add_argument("--"+name, required=True)
    p.add_argument('--musica', help='Título da faixa escolhida para o assunto')
    p.add_argument('--artista', help='Artista da faixa')
    p.add_argument('--justificativa-musical', help='Relação concreta da música com a publicação')
    p.add_argument('--imagem2', help='Segunda fotografia')
    p.add_argument('--fracao-esquerda', type=float, default=0.30)
    a = p.parse_args()
    if a.imagem2 and not 0.2 <= a.fracao_esquerda <= 0.8:
        p.error('Fração esquerda deve estar entre 0.2 e 0.8')
    musical = (a.musica, a.artista, a.justificativa_musical)
    if any(v is not None for v in musical) and not all(v and v.strip() for v in musical):
        p.error('Informe música, artista e justificativa musical juntos.')
    cfg = json.loads(Path(a.config).read_text(encoding="utf-8"))
    layout = copy.deepcopy(cfg.get("layout"))
    if not layout:
        p.error("Layout ainda não calibrado no template aprovado.")
    canvas = Image.open(a.template).convert("RGB")
    if canvas.size != (cfg["width"],cfg["height"]):
        p.error("Dimensões do template não correspondem à configuração.")
    draw = ImageDraw.Draw(canvas)
    def text_block(key, value):
        b = layout[key]
        x,y,w,h = b["box"]
        scale = 1.18 if key == "text" else 1.10
        font = ImageFont.truetype(a.fonte,round(b["font_size"] * scale))
        lines=[]
        for paragraph in ([' '.join(value.split())] if key == 'text' else value.splitlines()):
            line=""
            for word in paragraph.split():
                candidate=(line+" "+word).strip()
                if draw.textlength(candidate,font=font)>w:
                    if not line: raise ValueError("Palavra excede a largura")
                    lines.append(line)
                    line=word
                else: line=candidate
            lines.append(line)
        for line in lines:
            if draw.textlength(line,font=font)>w: raise ValueError("Texto excede a largura")
        step=round(b["line_height"] * scale)
        if lines and (len(lines)-1)*step+font.getbbox("Ágj")[3]>h:
            raise ValueError("Texto excede o espaço aprovado; encurte-o.")
        draw.rectangle((x,y,x+w-1,y+h-1),fill=b.get("background","white"))
        for i,line in enumerate(lines):
            draw.text((x,y+i*step),line,font=font,fill="#111111" if key == "text" else "#444444")
    # Expandir a área textual apenas quando necessário, mantendo a mídia predominante.
    tb=layout["text"]
    tx,ty,tw,th=tb["box"]
    ix,iy,iw,ih=layout["image"]["box"]
    tf=ImageFont.truetype(a.fonte,round(tb["font_size"]*1.18))
    step=round(tb["line_height"]*1.18)
    rows=[]
    line=""
    for word in a.texto.split():
        candidate=(line+" "+word).strip()
        if line and draw.textlength(candidate,font=tf)>tw:
            rows.append(line)
            line=word
        else:
            line=candidate
    if line: rows.append(line)
    needed=max(0,(len(rows)-1)*step+tf.getbbox("Ágj")[3])
    extra=max(0,needed-th)
    if extra:
        limit=min(round(canvas.height*0.08),max(0,ih-round(canvas.height*0.50)))
        if extra>limit:
            p.error("Texto longo demais: resuma e leve detalhes à legenda.")
        draw.rectangle((ix,iy,ix+iw-1,iy+ih-1),fill="white")
        tb["box"]=[tx,ty,tw,th+extra]
        layout["image"]["box"]=[ix,iy+extra,iw,ih-extra]
    x,y,w,h=layout["image"]["box"]
    if not (layout["text"]["box"][0]>=x==layout["credit"]["box"][0]):
        raise ValueError("Margens esquerdas divergentes")
    photo=ImageOps.exif_transpose(Image.open(a.imagem)).convert("RGB")
    photo=ImageOps.fit(photo,(w,h),method=Image.Resampling.LANCZOS)
    mask=Image.new("L",(w,h))
    ImageDraw.Draw(mask).rounded_rectangle((0,0,w-1,h-1),radius=layout["image"]["radius"],fill=255)
    draw.rectangle((x,y,x+w-1,y+h-1),fill="white")
    if not a.imagem2:
        canvas.paste(photo,(x,y),mask)
    else:
        gap=max(1,round(w*0.01))
        w1=round((w-gap)*a.fracao_esquerda)
        w2=w-gap-w1
        for source, px, pw in [(a.imagem,x,w1),(a.imagem2,x+w1+gap,w2)]:
            original=ImageOps.exif_transpose(Image.open(source)).convert('RGB')
            panel=ImageOps.fit(original,(pw,h),method=Image.Resampling.LANCZOS)
            pm=Image.new('L',(pw,h))
            ImageDraw.Draw(pm).rounded_rectangle((0,0,pw-1,h-1),radius=layout['image']['radius'],fill=255)
            canvas.paste(panel,(px,y),pm)
        print('Validar recortes e rostos visualmente antes de publicar.')
    text_block("text",a.texto)
    text_block("credit",a.credito)
    canvas.save(a.saida,format="PNG")
    if all(musical):
        print(json.dumps({"musica": a.musica, "artista": a.artista, "justificativa": a.justificativa_musical}, ensure_ascii=False))
    else:
        print("Curadoria musical pendente: selecionar faixa coerente com o assunto conforme AGENTS.md.")

if __name__=="__main__":
    main()
