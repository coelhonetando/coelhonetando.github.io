"""Variante de luto do template oficial. Composição sem geração de imagens."""
import argparse, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

def gerar(template, foto, fonte, texto, credito, saida):
    # A mensagem é editorial: acolher a família e reconhecer a pessoa sem inventar vínculos.
    texto=' '.join(texto.split()).strip()
    texto=re.sub(r'^(?:🤍|🖤)\s*', '', texto)
    texto=re.sub(r'^(?:ADEUS|LUTO|NOTA DE PESAR)\s*:\s*', '', texto, flags=re.IGNORECASE)
    if not texto: raise ValueError('Escreva uma mensagem de acolhimento à família e aos amigos.')
    if re.search(r'\bpartida\b', texto, re.IGNORECASE):
        raise ValueError('Use falecimento em vez de partida na nota de pesar.')
    texto='NOTA DE PESAR: '+texto
    canvas=Image.new('RGB',(1080,1350),'black')
    ref=Image.open(template).convert('RGB').resize((1080,1080),Image.Resampling.LANCZOS)
    # Logo original, recortada do template; não redesenhada nem recolorida.
    logo=ref.crop((40,36,169,163))
    mask=Image.new('L',logo.size); ImageDraw.Draw(mask).ellipse((0,0,128,126),fill=255)
    canvas.paste(logo,(40,36),mask)
    # Conservar o desenho tipográfico original do nome, adaptando o contraste.
    name=ref.crop((190,64,558,101)).convert('L')
    alpha=ImageOps.invert(name)
    canvas.paste(Image.new('RGB',name.size,'white'),(192,64),alpha)
    draw=ImageDraw.Draw(canvas); font=ImageFont.truetype(fonte,36)
    x,y=192,158
    emoji=Image.new('RGBA',(140,140)); ed=ImageDraw.Draw(emoji)
    ef=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109)
    ed.text((0,0),'🖤',font=ef,embedded_color=True)
    # Coração branco para contraste no fundo preto, mantendo prefixo discreto.
    emoji=emoji.resize((39,39),Image.Resampling.LANCZOS)
    pixels=emoji.load()
    for j in range(39):
        for i in range(39):
            r,g,b,a=pixels[i,j]
            if a: pixels[i,j]=(230,230,230,a)
    canvas.paste(emoji,(x,y),emoji)
    lines=[]; line=''; first=True
    for word in ' '.join(texto.split()).split():
        trial=(line+' '+word).strip()
        if draw.textlength(trial,font=font)>850-(48 if first else 0):
            lines.append((line,first));line=word;first=False
        else:line=trial
    lines.append((line,first))
    if len(lines)>5: raise ValueError('Encurte o texto; não reduza a fonte.')
    for i,(line,first) in enumerate(lines):
        draw.text((x+(48 if first else 0),y+44*i),line,font=font,fill='white')
    py=y+44*len(lines)+28
    w,h=1027,770
    photo=ImageOps.exif_transpose(Image.open(foto)).convert('RGB')
    photo=ImageOps.fit(photo,(w,h),method=Image.Resampling.LANCZOS,centering=(0.5,0.05))
    mask=Image.new('L',(w,h));ImageDraw.Draw(mask).rounded_rectangle((0,0,w-1,h-1),radius=38,fill=255)
    canvas.paste(photo,(27,py),mask)
    cf=ImageFont.truetype(fonte,25)
    for i,line in enumerate(credito.splitlines()):
        if draw.textlength(line,font=cf)>1027: raise ValueError('Crédito longo demais.')
        draw.text((27,py+h+14+32*i),line,font=cf,fill='#aaaaaa')
    if py+h+14+32*len(credito.splitlines())>1335: raise ValueError('Conteúdo excede a arte.')
    canvas.save(saida,format='PNG')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ('template','foto','fonte','texto','saida'):p.add_argument('--'+key,required=True)
    p.add_argument('--credito', default='', help='Opcional. Por padrão, a arte de luto não exibe rodapé técnico; registrar fontes na apuração.')
    p.epilog='Escreva com compaixão: reconheça a perda, valorize a trajetória somente com dados confirmados e ofereça solidariedade à família. Evite despedida seca, clichês, minimizar a dor ou promessas religiosas. O prefixo NOTA DE PESAR é automático.'
    a=p.parse_args();gerar(a.template,a.foto,a.fonte,a.texto,a.credito,a.saida)
