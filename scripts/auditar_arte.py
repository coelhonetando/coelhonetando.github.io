#!/usr/bin/env python3
"""Portão de entrega para capas do Coelhonetando. Não publica nada."""
import argparse
import hashlib
import io
import json
import re
import subprocess
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path

from PIL import Image, ImageStat

TAMANHO = (1080, 1080)
PADRAO = (
    "foto_real", "foto_real"
)
CRITERIOS = (
    "arquivo_exportado_aberto_em_tamanho_de_celular",
    "logo_inteira_titulo_alinhado_e_legivel",
    "ortografia_acentos_e_concordancia_conferidos",
    "fotos_nitidas_complementares_e_assunto_reconhecivel",
    "fotos_autorizadas_e_sem_enquadramento_enganoso",
    "somente_titulo_e_imagens_sem_texto_abaixo",
    "fatos_local_datas_e_numeros_conferidos_na_fonte",
)


def normalizar(valor):
    nfkd = unicodedata.normalize("NFKD", valor.casefold())
    return " ".join(re.findall(r"[a-z0-9]+", nfkd))


def ocr(imagem, modo):
    buf = io.BytesIO()
    imagem.convert("RGB").save(buf, "PNG")
    p = subprocess.run(
        ["tesseract", "stdin", "stdout", "-l", modo, "--psm", "6"],
        input=buf.getvalue(), capture_output=True, timeout=20, check=True
    )
    return p.stdout.decode("utf-8", errors="replace")


def caixa(s):
    try:
        box = tuple(map(int, s.split(",")))
        if len(box) == 4 and 0 <= box[0] < box[2] <= 1080 and 0 <= box[1] < box[3] <= 1080:
            return box
    except ValueError:
        pass
    raise argparse.ArgumentTypeError("use x0,y0,x1,y1 em pixels, dentro de 1080×1080")


def faixa_com_texto(im, lang):
    # Procura faixas largas de fundo liso na parte de baixo, não texto de placas em fotos.
    bandas = []
    for y in range(822, 1000, 8):
        amostra = im.crop((35, y, 1045, y + 8)).resize((80, 4))
        pixels = list(amostra.getdata())
        amostra_cor = pixels[len(pixels) // 2 + 40]
        proximos = sum(max(abs(a-b) for a,b in zip(p, amostra_cor)) <= 12 for p in pixels)
        if proximos >= len(pixels) * .75:
            if bandas and bandas[-1][-1] == y - 8:
                bandas[-1].append(y)
            else:
                bandas.append([y])
    for banda in bandas:
        if len(banda) < 4:
            continue
        recorte = im.crop((12, max(810,banda[0]-15), 1068, min(1080,banda[-1]+65)))
        visto = normalizar(ocr(recorte, lang))
        if len(visto) >= 10 and len(visto.split()) >= 2:
            return visto
    return ""


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("arte", type=Path, help="JPEG/PNG final, não a prévia")
    p.add_argument("--titulo", required=True, help="título exato aprovado, incluindo categoria")
    p.add_argument("--foto", action="append", type=caixa, required=True,
                   help="repetir para cada foto, no formato x0,y0,x1,y1")
    p.add_argument("--ficha", required=True, type=Path,
                   help="JSON local com conferência visual e fontes")
    p.add_argument("--preparar", action="store_true", help="criar ficha pendente e uma prévia de 360px")
    a = p.parse_args()
    erros = []
    try:
        conteudo = a.arte.read_bytes()
        sha = hashlib.sha256(conteudo).hexdigest()
        with Image.open(io.BytesIO(conteudo)) as arquivo:
            arquivo.load()
            if arquivo.format not in ("PNG", "JPEG") or arquivo.size != TAMANHO:
                raise ValueError("arquivo precisa ser JPEG ou PNG de 1080×1080")
            if getattr(arquivo, "n_frames", 1) != 1:
                raise ValueError("esperava uma arte estática")
            if arquivo.mode not in ("RGB", "L"):
                raise ValueError("exporte a arte final com fundo opaco em RGB")
            im = arquivo.convert("RGB")
        contexto = {"sha256": sha, "titulo": a.titulo, "paineis": [list(b) for b in a.foto]}
        if a.preparar:
            ficha = dict(contexto, checklist=dict.fromkeys(CRITERIOS),
                         midias=[{"tipo": None, "fonte": "", "credito": ""} for _ in a.foto])
            prev = a.ficha.with_suffix(".celular.jpg")
            with a.ficha.open("x", encoding="utf-8") as dest:
                json.dump(ficha, dest, ensure_ascii=False, indent=2)
            im.resize((360,360),Image.Resampling.LANCZOS).save(prev, quality=94)
            print(f"PENDENTE: confira {prev} e preencha {a.ficha}. Não entregar ainda.")
            return 2
        ficha = json.loads(a.ficha.read_text(encoding="utf-8"))
        if any(ficha.get(k) != v for k,v in contexto.items()):
            erros.append("A ficha não corresponde ao arquivo, ao título ou aos recortes atuais.")
        for item in CRITERIOS:
            if ficha.get("checklist", {}).get(item) is not True:
                erros.append(f"Revisão visual reprovada ou pendente: {item}")
        midias = ficha.get("midias", [])
        if len(a.foto) != 2 or len(midias) != len(a.foto) or tuple(
                m.get("tipo") for m in midias) != PADRAO:
            erros.append("O padrão exige duas fotografias reais; desenho/foto genérica não preenche o segundo painel.")
        for idx,m in enumerate(midias,1):
            if not str(m.get("fonte") or "").strip() or not str(m.get("credito") or "").strip():
                erros.append(f"Foto {idx} sem origem ou crédito registrado.")
        for x0,y0,x1,y1 in a.foto:
            if x1-x0 < 280 or y1-y0 < 440 or not 130 <= y0 <= 420 or y1 < 1058:
                erros.append("Painel pequeno, fora do padrão ou com rodapé após a imagem.")
            if ImageStat.Stat(im.crop((x0,y0,x1,y1)).convert("L")).stddev[0] < 12:
                erros.append("Painel vazio ou com contraste insuficiente.")
        if len(a.foto)==2:
            esq,dir_ = sorted(a.foto)
            if not ((esq[0] <= 25 and dir_[2] >= 1055) and 4 <= dir_[0]-esq[2] <= 24
                    and abs(esq[1]-dir_[1])<=3 and abs(esq[3]-dir_[3])<=3):
                erros.append("Os dois painéis devem ficar lado a lado, alinhados e separados.")
        linguas = subprocess.run(["tesseract","--list-langs"], check=True, capture_output=True,
                                 timeout=15, text=True).stdout.splitlines()
        modo = "por" if "por" in linguas else "eng"
        topo = min(b[1] for b in a.foto)
        texto = ocr(im.crop((142,12,1072,topo)), modo)
        lido = normalizar(texto).removeprefix("coelhonetando ")
        alvo = normalizar(a.titulo)
        if not alvo or SequenceMatcher(None, lido, alvo).ratio() < .88:
            erros.append(f"O OCR não encontrou o título informado no cabeçalho: {texto.strip()!r}.")
        base = max(b[3] for b in a.foto)
        abaixo = normalizar(ocr(im.crop((10,base,1070,1080)),modo)) if base < 1058 else ""
        if abaixo or faixa_com_texto(im,modo):
            erros.append("Há texto em uma faixa abaixo das fotos; leve os detalhes para a legenda.")
    except (OSError, ValueError, AttributeError, TypeError, subprocess.SubprocessError) as exc:
        erros.append(f"Não foi possível concluir a auditoria: {exc}")
    if erros:
        print("REPROVADA — não entregar.")
        for e in dict.fromkeys(erros):
            print("-", e)
        return 1
    print(f"APROVADA — verificações automáticas + revisão registrada. SHA-256: {sha}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
