#!/usr/bin/env python3
"""Baixa um vídeo público autorizado ou comprime um arquivo local.

Python 3.11+. Instale ffmpeg e ffprobe no PATH. Para links:
    python -m pip install -U "yt-dlp[default]"
Também aceita o executável oficial yt-dlp no PATH ou via --yt-dlp.
Para suporte completo ao YouTube, veja também o Deno no guia oficial do yt-dlp.
O resultado é MP4 (H.264/AAC). Não grava nada no GitHub nem publica em redes.

Exemplos (na raiz do repositório):
    python scripts/baixar_video.py "URL" -o meu_video.mp4
    python scripts/baixar_video.py original.mp4 --compacto --limite-mb 5
Por padrão, os arquivos ficam em downloads/. Prefira mídia sua ou cujo uso e
transferência são permitidos; um link público não é autorização de republicação.
"""

import argparse
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit

MIB = 1024 ** 2


def run(args, capture=False, timeout=1800):
    return subprocess.run(
        args, check=True, text=True, capture_output=capture, timeout=timeout
    ).stdout


def inspect(path):
    data = json.loads(run([
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration:stream=codec_type", "-of", "json", str(path),
    ], capture=True, timeout=30))
    types = {stream["codec_type"] for stream in data.get("streams", [])}
    if "video" not in types:
        raise ValueError("A entrada não contém vídeo.")
    raw = data.get("format", {}).get("duration")
    duration = float(raw) if raw else 0.0
    return duration, "audio" in types


def url_info(source):
    parsed = urlsplit(source)
    if parsed.scheme not in ("https", "http") or not parsed.hostname:
        return None
    if parsed.username or parsed.password:
        raise ValueError("Use um link público, sem credenciais na URL.")
    return parsed


def downloader(executable=None):
    if not executable and importlib.util.find_spec("yt_dlp") is not None:
        return [sys.executable, "-m", "yt_dlp"]
    binary = shutil.which(executable or "yt-dlp")
    if binary:
        return [binary]
    raise ValueError(
        'yt-dlp indisponível: instale com python -m pip install -U "yt-dlp[default]" '
        "ou use o executável oficial com --yt-dlp CAMINHO."
    )


def fetch(source, work, executable=None, preserve=False):
    formats = "bv*+ba/b" if preserve else "bv*[height<=1280]+ba/b[height<=1280]/b"
    # Não usar configurações locais: elas podem conter cookies, credenciais ou proxies.
    cmd = [
        *downloader(executable), "--ignore-config", "--no-playlist",
        "--playlist-items", "1", "--match-filter", "!is_live",
        "--retries", "2", "--fragment-retries", "2", "--socket-timeout", "20",
        "-f", formats,
        "--merge-output-format", "mkv", "--no-simulate",
        "--print", "after_move:filepath", "-o", str(work / "orig.%(ext)s"),
        "--", source,
    ]
    try:
        lines = run(cmd, capture=True, timeout=600).splitlines()
    except subprocess.CalledProcessError as error:
        if error.stderr:
            print(error.stderr.strip(), file=sys.stderr)
        raise ValueError(
            "Não consegui baixar esse link. Se o site exigir login, restringir o "
            "download ou se o conteúdo for privado, use um MP4 obtido com autorização."
        ) from error
    if len(lines) != 1:
        raise ValueError("O link não retornou um vídeo único para baixar.")
    result = Path(lines[0]).resolve()
    if result.parent != work or not result.is_file():
        raise ValueError("O download não gerou o arquivo esperado.")
    return result


def encode(source, output, work, compact, max_mib):
    duration, has_audio = inspect(source)
    small, large = (540, 960) if compact else (720, 1280)
    size = (
        f"scale=w='min(iw,if(gte(iw,ih),{large},{small}))':"
        f"h='min(ih,if(gte(iw,ih),{small},{large}))':"
        "force_original_aspect_ratio=decrease:force_divisible_by=2,setsar=1"
    )
    base = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
            "-i", str(source), "-map", "0:v:0", "-vf", size, "-c:v", "libx264",
            "-pix_fmt", "yuv420p", "-preset", "medium", "-threads", "4"]
    audio = ["-map", "0:a:0?", "-c:a", "aac", "-b:a", "96k"]
    end = ["-map_metadata", "-1", "-map_chapters", "-1",
           "-movflags", "+faststart", str(output)]
    run(base + ["-crf", "27" if compact else "24"] + audio + end)
    if max_mib is None or output.stat().st_size <= int(max_mib * MIB):
        return

    if duration <= 0 or not math.isfinite(duration):
        raise ValueError("Não consegui medir a duração para calcular o tamanho.")
    budget = int(max_mib * MIB)
    audio_k = 64 if has_audio else 0
    bitrate = int((budget * 8 * 0.93 / duration) / 1000) - audio_k
    for attempt in range(3):
        if bitrate < 90:
            break
        shared = ["-b:v", f"{bitrate}k", "-passlogfile", str(work / f"pass-{attempt}")]
        run(base + shared + ["-pass", "1", "-an", "-f", "null", os.devnull])
        run(base + shared + ["-pass", "2", "-map", "0:a:0?", "-c:a", "aac",
                             "-b:a", "64k"] + end)
        actual = output.stat().st_size
        if actual <= budget:
            return
        bitrate = int(bitrate * min(0.86, budget / actual * 0.92))
    raise ValueError("Não coube no limite com qualidade mínima. Aumente o limite ou use um trecho menor.")


def preserve_quality(source, output):
    data = json.loads(run([
        "ffprobe", "-v", "error", "-show_entries",
        "stream=codec_type,codec_name,pix_fmt", "-of", "json", str(source),
    ], capture=True, timeout=30))
    streams = data.get("streams", [])
    video = next((item for item in streams if item["codec_type"] == "video"), None)
    if not video:
        raise ValueError("A entrada não contém vídeo.")
    audio = next((item for item in streams if item["codec_type"] == "audio"), {})
    video_args = ["-c:v", "copy"] if (
        video.get("codec_name") == "h264" and video.get("pix_fmt") == "yuv420p"
    ) else ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "medium"]
    audio_args = ["-c:a", "copy"] if audio.get("codec_name") == "aac" else [
        "-c:a", "aac", "-b:a", "192k"]
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
         "-i", str(source), "-map", "0:v:0", "-map", "0:a:0?",
         *video_args, *audio_args, "-map_metadata", "-1", "-map_chapters", "-1",
         "-movflags", "+faststart", str(output)])


def main():
    parser = argparse.ArgumentParser(
        description="Baixe um vídeo público autorizado ou comprima um MP4 do celular.",
        epilog="Sem login automático. Não contorna bloqueios e não publica nada.",
    )
    parser.add_argument("entrada", help="Link individual ou caminho de um vídeo local.")
    parser.add_argument("-o", "--saida", type=Path, help="Caminho final .mp4; não sobrescreve.")
    parser.add_argument("--compacto", action="store_true", help="Exporta em resolução menor.")
    parser.add_argument("--limite-mb", type=float, help="Limite máximo em MiB (ex.: 5).")
    parser.add_argument("--yt-dlp", metavar="CAMINHO", help="Executável oficial do yt-dlp.")
    parser.add_argument("--preservar-qualidade", action="store_true",
                        help="Não reduz a resolução; copia os fluxos compatíveis sem recodificar.")
    args = parser.parse_args()
    try:
        if args.preservar_qualidade and (args.compacto or args.limite_mb is not None):
            raise ValueError("--preservar-qualidade não pode ser combinado com compactação ou limite de tamanho.")
        if args.limite_mb is not None and (
            not math.isfinite(args.limite_mb) or args.limite_mb <= 0
        ):
            raise ValueError("Informe um limite de tamanho maior que zero.")
        if any(shutil.which(binary) is None for binary in ("ffmpeg", "ffprobe")):
            raise ValueError("Instale ffmpeg e ffprobe e coloque os executáveis no PATH.")
        url = url_info(args.entrada)
        local = None if url else Path(args.entrada).expanduser().resolve()
        if local is not None and not local.is_file():
            raise ValueError("Arquivo não encontrado. Informe um caminho local ou link http(s).")

        if url:
            name = f"{url.hostname}-{url.path.rstrip('/').rsplit('/', 1)[-1]}"
        else:
            name = f"{local.stem}-compactado"
        name = re.sub(r"[^A-Za-z0-9_-]+", "_", name).strip("_")[:96] or "video"
        target = (args.saida or Path("downloads") / f"{name}.mp4").expanduser().absolute()
        if target.suffix.lower() != ".mp4":
            raise ValueError("O nome da saída deve terminar em .mp4.")
        if os.path.lexists(target):
            raise ValueError(f"A saída já existe: {target}")
        target.parent.mkdir(parents=True, exist_ok=True)

        with tempfile.TemporaryDirectory(prefix=".video-", dir=target.parent) as tmp:
            work = Path(tmp).resolve()
            source = fetch(args.entrada, work, args.yt_dlp, args.preservar_qualidade) if url else local
            result = work / "resultado.mp4"
            if args.preservar_qualidade:
                preserve_quality(source, result)
            else:
                encode(source, result, work, args.compacto, args.limite_mb)
            inspect(result)
            # Arquivo final só aparece completo; falha se o nome já for ocupado.
            os.link(result, target)
        print(f"{target} ({target.stat().st_size / MIB:.2f} MiB)")
        return 0
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        print(f"Erro: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
