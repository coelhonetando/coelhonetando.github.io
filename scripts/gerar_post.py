"""Composição determinística sobre um template original, sem IA."""
import argparse, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

def main():
    p = argparse.ArgumentParser()
    for name in ("template","config","imagem","fonte","texto","credito","saida"):
        p.add_argument("--"+name, required=True)
    a = p.parse_args()
    cfg = json.loads(Path(a.config).read_text(encoding="utf-8"))
    layout = cfg.get("layout")
    if not layout:
        p.error("Layout ainda não calibrado no template aprovado.")
    canvas = Image.open(a.template).convert("RGB")
    if canvas.size != (cfg["width"],cfg["height"]):
        p.error("Dimensões do template não correspondem à configuração.")
    draw = ImageDraw.Draw(canvas)
    def text_block(key, value):
        b = layout[key]
        x,y,w,h = b["box"]
        font = ImageFont.truetype(a.fonte,b["font_size"])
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
        step=b["line_height"]
        if lines and (len(lines)-1)*step+font.getbbox("Ágj")[3]>h:
            raise ValueError("Texto excede o espaço aprovado; encurte-o.")
        draw.rectangle((x,y,x+w-1,y+h-1),fill=b.get("background","white"))
        for i,line in enumerate(lines):
            draw.text((x,y+i*step),line,font=font,fill=b["color"])
    x,y,w,h=layout["image"]["box"]
    if not (layout["text"]["box"][0]==x==layout["credit"]["box"][0]):
        raise ValueError("Margens esquerdas divergentes")
    photo=ImageOps.exif_transpose(Image.open(a.imagem)).convert("RGB")
    photo=ImageOps.fit(photo,(w,h),method=Image.Resampling.LANCZOS)
    mask=Image.new("L",(w,h))
    ImageDraw.Draw(mask).rounded_rectangle((0,0,w-1,h-1),radius=layout["image"]["radius"],fill=255)
    draw.rectangle((x,y,x+w-1,y+h-1),fill="white")
    canvas.paste(photo,(x,y),mask)
    text_block("text",a.texto)
    text_block("credit",a.credito)
    canvas.save(a.saida,format="PNG")

if __name__=="__main__":
    main()
