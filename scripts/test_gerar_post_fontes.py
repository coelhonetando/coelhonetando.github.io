import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from PIL import Image

here = Path(__file__).resolve().parent
config = here.parent / 'templates/config.json'
if not config.is_file():
    config = here / 'config.json'
with tempfile.TemporaryDirectory(dir=here) as tmp:
    t = Path(tmp)
    fonts = Path('/usr/share/fonts/truetype')
    inter = fonts / 'artifacts/inter'
    good = Path(os.environ.get('INTER_REGULAR', inter / 'Inter_400Regular.ttf'))
    bold = Path(os.environ.get('INTER_BOLD', inter / 'Inter_700Bold.ttf'))
    wrong = Path(os.environ.get('FONTE_NAO_APROVADA', fonts / 'liberation/LiberationSans-Regular.ttf'))
    alias = t / 'Inter_400Regular.ttf'
    shutil.copyfile(wrong, alias)
    synth = t / 'teste.png'
    Image.new('RGB',(1080,1080),'#336699').save(synth)
    ref = synth
    for i, (regular, strong, expected) in enumerate([
        (good,bold,None),
        (wrong,bold,'Fonte não aprovada para título'),
        (alias,bold,'Liberation Sans Regular'),
        (bold,bold,'Inter Bold'),
        (good,good,'Inter Regular'),
        (t/'missing.ttf',bold,'não encontrado'),
    ]):
        out = t / f'resultado-{i}.png'
        command = [sys.executable,str(here/'gerar_post.py'),'--template',str(ref),
            '--config',str(config),'--imagem',str(synth),'--fonte',str(regular),
            '--fonte-negrito',str(strong),'--texto','😂 HUMOR: Teste de tipografia',
            '--credito','Teste','--legenda','Teste #um #dois #tres #quatro #cinco','--saida',str(out)]
        result=subprocess.run(command,capture_output=True,text=True)
        if expected:
            assert result.returncode == 2 and expected in result.stderr and not out.exists(), result
        else:
            assert result.returncode == 0, result
            with Image.open(out) as img: assert img.size == (1080,1080)
        print(i,'passou')
