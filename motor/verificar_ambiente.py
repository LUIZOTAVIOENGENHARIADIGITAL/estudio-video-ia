#!/usr/bin/env python3
"""Checa o ambiente e diz qual etapa do setup está pendente. Também baixa o detector de rosto e gera os sons.

Uso: python3 motor/verificar_ambiente.py
"""
import importlib.util, pathlib, platform, shutil, subprocess, sys, urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import config

ok_geral = True


def linha(ok, nome, dica=''):
    global ok_geral
    ok_geral &= ok
    print(f"  {'✅' if ok else '❌'} {nome}" + ('' if ok or not dica else f'\n      → {dica}'))


print('\n== Base ==')
linha(platform.system() == 'Darwin' and platform.machine() == 'arm64', 'Mac com Apple Silicon', 'este motor exige macOS em chip M1+')
linha(sys.version_info >= (3, 9), f'Python {platform.python_version()}', 'instale Python 3.9+')
linha(bool(shutil.which('ffmpeg') and shutil.which('ffprobe')), 'ffmpeg/ffprobe', 'brew install ffmpeg')
linha(importlib.util.find_spec('cv2') is not None, 'OpenCV (cv2)', 'pip3 install -r requirements.txt')
linha(bool(config.whisper()), 'mlx_whisper (transcrição local)', 'pip3 install -r requirements.txt')

if not config.YUNET.exists():
    try:
        print('  … baixando detector de rosto YuNet (OpenCV Zoo, licença MIT)')
        urllib.request.urlretrieve(config.YUNET_URL, config.YUNET)
    except Exception as e:  # noqa
        print('    falhou:', e)
linha(config.YUNET.exists(), 'detector de rosto (assets/yunet.onnx)', f'baixe {config.YUNET_URL} para assets/yunet.onnx')

if shutil.which('ffmpeg') and not (config.SFX / 'clique.wav').exists():
    subprocess.run([sys.executable, str(pathlib.Path(__file__).parent / 'gerar_assets.py')])
linha((config.SFX / 'clique.wav').exists() and config.TRILHA.exists(), 'efeitos sonoros e trilha', 'python3 motor/gerar_assets.py')

print('\n== Etapa 1 — After Effects ==')
linha(config.pasta_ae() is not None, f'instalado ({config.nome_app_ae() or "—"})', 'docs/01-after-effects.md')
linha(bool(config.aerender()), 'aerender', 'reinstale o After Effects ou ajuste config.json')
fontes = subprocess.run(['system_profiler', 'SPFontsDataType'], capture_output=True, text=True).stdout if platform.system() == 'Darwin' else ''
linha('Poppins' in fontes, 'fonte Poppins', 'docs/01-after-effects.md, item 1.4 (ou troque a fonte em marca.json)')
print('     teste com o AE aberto: python3 motor/adobe.py teste-ae')

print('\n== Etapa 2 — Premiere Pro ==')
linha(bool(config.preset_premiere()), 'instalado (preset de exportação encontrado)', 'docs/02-premiere.md')
print('     teste com AE + Premiere abertos: python3 motor/adobe.py teste-premiere')

print('\n== Etapa 3 — Higgsfield (só para vídeos com IA) ==')
ref = config.RAIZ / 'minhas-referencias'
fotos = [p for p in (ref / 'fotos').glob('*') if p.suffix.lower() in ('.jpg', '.jpeg', '.png', '.heic', '.webp')] if (ref / 'fotos').exists() else []
audios = [p for p in (ref / 'voz').glob('*') if p.suffix.lower() in ('.wav', '.m4a', '.mp3', '.aac')] if (ref / 'voz').exists() else []
linha(len(fotos) >= 25, f'fotos em minhas-referencias/fotos/: {len(fotos)}/25', 'docs/03-higgsfield.md, item 3.3')
dur_audio = 0.0
for a in audios:
    try:
        dur_audio += float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(a)],
                                          capture_output=True, text=True).stdout)
    except ValueError:
        pass
linha(dur_audio >= 110, f'áudio de voz em minhas-referencias/voz/: {dur_audio:.0f}s/120s', 'docs/03-higgsfield.md, item 3.4')
estado = config.RAIZ / 'ESTADO.md'
txt = estado.read_text() if estado.exists() else ''
linha('soul_id' in txt and 'voice_id' in txt, 'soul_id e voice_id registrados em ESTADO.md', 'treinar personagem + clonar voz (docs/03)')
print('     MCP: no Claude, /mcp → higgsfield deve aparecer conectado')

print('\nTudo pronto ✅' if ok_geral else '\nHá pendências ❌ — siga a primeira da lista, na ordem 1 → 2 → 3.')
