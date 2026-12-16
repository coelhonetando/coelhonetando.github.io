"""Gera o JPEG de link com a arte inteira, sem mudar a capa da notícia."""
import argparse
from pathlib import Path
from PIL import Image, ImageOps


def generate(src, dst):
    with Image.open(src) as source:
        image = ImageOps.exif_transpose(source).convert('RGB')
        if min(image.size) < 600:
            raise ValueError('Use a arte integral em boa resolução, não uma miniatura.')
        safe = ImageOps.contain(image, (570, 570), Image.Resampling.LANCZOS)
    canvas = Image.new('RGB', (1200, 630), '#15171b')
    canvas.paste(safe, ((1200-safe.width)//2, (630-safe.height)//2))
    dst.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(dst, 'JPEG', quality=91, optimize=True, progressive=False, subsampling=0)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('original', type=Path)
    p.add_argument('preview', type=Path)
    args = p.parse_args()
    generate(args.original, args.preview)
