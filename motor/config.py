"""Caminhos do ambiente. Detecta sozinho; para forçar algo, crie config.json na raiz do repo:
{"after_effects": "/Applications/Adobe After Effects 2026", "preset_premiere": "/caminho/arquivo.epr", "whisper": "/caminho/mlx_whisper"}
"""
import glob, json, os, pathlib, shutil

RAIZ = pathlib.Path(__file__).resolve().parent.parent
ASSETS = RAIZ / 'assets'
_CFG = json.loads((RAIZ / 'config.json').read_text()) if (RAIZ / 'config.json').exists() else {}


def _ultimo(padrao):
    achados = sorted(glob.glob(padrao))
    return achados[-1] if achados else None


def _em_execucao(prefixo):
    """Pasta da versão que está ABERTA (ex.: há 2026 e 2027 instalados e só um aberto)."""
    import re, subprocess
    ps = subprocess.run(['ps', '-axo', 'command'], capture_output=True, text=True).stdout
    m = re.search(r'(/Applications/' + re.escape(prefixo) + r' 20\d\d)/', ps)
    return m.group(1) if m else None


def pasta_ae():
    p = (_CFG.get('after_effects') or _em_execucao('Adobe After Effects')
         or _ultimo('/Applications/Adobe After Effects 20[0-9][0-9]'))
    return pathlib.Path(p) if p else None


def nome_app_ae():
    p = pasta_ae()
    return p.name if p else None  # ex.: "Adobe After Effects 2026"


def aerender():
    p = pasta_ae()
    return str(p / 'aerender') if p and (p / 'aerender').exists() else None


def preset_premiere():
    if _CFG.get('preset_premiere'):
        return _CFG['preset_premiere']
    pr = (_CFG.get('premiere') or _em_execucao('Adobe Premiere Pro')
          or _ultimo('/Applications/Adobe Premiere Pro 20[0-9][0-9]'))
    if not pr:
        return None
    achados = sorted(glob.glob(f'{pr}/**/*Match Source - High bitrate.epr', recursive=True))
    preferido = [a for a in achados if '4E49434B_48323634/01 - ' in a]  # H.264, o validado
    return (preferido or achados or [None])[0]


def whisper():
    return (_CFG.get('whisper') or shutil.which('mlx_whisper')
            or _ultimo(os.path.expanduser('~/Library/Python/3.*/bin/mlx_whisper')))


YUNET = ASSETS / 'yunet.onnx'
YUNET_URL = 'https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx'
SFX = ASSETS / 'sfx'
TRILHA = ASSETS / 'musica' / 'trilha.wav'
MARCA = ASSETS / 'marca' / 'marca.json'
