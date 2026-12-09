"""Recupera o PNG oficial sem Base64 no contexto e verifica o Git blob SHA."""
import argparse
import hashlib
import os
from pathlib import Path
import tempfile
import time
import urllib.request
from PIL import Image

URLS = (
    "https://raw.githubusercontent.com/coelhonetando/coelhonetando.github.io/main/identidade-visual/TEMPLATE_OFICIAL.png",
    "https://coelhonetando.github.io/identidade-visual/TEMPLATE_OFICIAL.png",
)
LIMIT = 20 * 1024 * 1024

def validate(path, expected_sha):
    size = path.stat().st_size
    if size > LIMIT:
        raise ValueError("Arquivo excede limite")
    data = path.read_bytes()
    actual = hashlib.sha1(f"blob {size}".encode() + bytes([0]) + data).hexdigest()
    if actual != expected_sha.lower():
        raise ValueError(f"Git blob SHA divergente: {actual}")
    with Image.open(path) as im:
        if im.format != "PNG":
            raise ValueError("Arquivo não é PNG")
        im.verify()
    with Image.open(path) as im:
        im.load()
        return im.size

def acquire(path, expected_sha, fallback_file=None):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        try:
            validate(path, expected_sha)
            return path
        except (OSError, ValueError, SyntaxError) as exc:
            print(f"Cache rejeitado: {exc}")
    if fallback_file:
        candidate = Path(fallback_file)
        validate(candidate, expected_sha)
        import shutil
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
            tmp = Path(out.name)
        try:
            shutil.copyfile(candidate, tmp)
            validate(tmp, expected_sha)
            os.replace(tmp, path)
            return path
        finally:
            tmp.unlink(missing_ok=True)
    for attempt, url in enumerate(URLS * 3):
        if attempt >= len(URLS):
            time.sleep(min(2 ** (attempt // len(URLS)), 8))
        tmp = None
        try:
            with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
                tmp = Path(out.name)
                req = urllib.request.Request(url, headers={"User-Agent": "Coelhonetando/1.0"})
                with urllib.request.urlopen(req, timeout=20) as response:
                    total = 0
                    while True:
                        chunk = response.read(65536)
                        if not chunk:
                            break
                        total += len(chunk)
                        if total > LIMIT:
                            raise ValueError("Arquivo excede limite")
                        out.write(chunk)
            validate(tmp, expected_sha)
            os.replace(tmp, path)
            return path
        except (OSError, ValueError, SyntaxError) as exc:
            print(f"Falha em {url}: {exc}")
        finally:
            if tmp is not None:
                tmp.unlink(missing_ok=True)
    raise SystemExit("Falha na recuperação do PNG oficial. Não recriar nem usar cópia divergente.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("cache/TEMPLATE_OFICIAL.png"))
    parser.add_argument("--expected-sha", required=True, help="SHA do blob PNG obtido dos metadados atuais do GitHub")
    parser.add_argument("--fallback-file", type=Path, help="Cópia binária do Drive materializada localmente; exige o mesmo SHA Git")
    args = parser.parse_args()
    if len(args.expected_sha) != 40 or any(c not in "0123456789abcdefABCDEF" for c in args.expected_sha):
        parser.error("SHA Git inválido")
    path = acquire(args.output, args.expected_sha, args.fallback_file)
    print(f"OK: {path} | {path.stat().st_size} bytes | {validate(path, args.expected_sha)} | SHA256: {hashlib.sha256(path.read_bytes()).hexdigest()}")
