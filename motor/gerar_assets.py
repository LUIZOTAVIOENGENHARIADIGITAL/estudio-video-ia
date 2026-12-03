#!/usr/bin/env python3
"""Gera efeitos sonoros e uma trilha de fundo 100% sintetizados (ffmpeg) — sem direitos autorais de terceiros.

Uso: python3 motor/gerar_assets.py [--forcar]
Para usar sons licenciados seus, substitua os arquivos em assets/sfx/ e assets/musica/ mantendo os MESMOS nomes.
"""
import pathlib, subprocess, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import config

FORCAR = '--forcar' in sys.argv
SR = 48000

SONS = {
    # sweep de ruído filtrado (entrada de card)
    'whoosh_1.wav': ("anoisesrc=d=0.55:c=pink:r=48000:a=0.8", "highpass=f=500,lowpass=f=5000,afade=t=in:d=0.28:curve=exp,afade=t=out:st=0.28:d=0.27"),
    'whoosh_2.wav': ("anoisesrc=d=0.45:c=white:r=48000:a=0.5", "bandpass=f=2500:width_type=o:w=2,afade=t=in:d=0.2:curve=exp,afade=t=out:st=0.2:d=0.25"),
    'whoosh_3.wav': ("anoisesrc=d=0.7:c=brown:r=48000:a=0.9", "highpass=f=200,lowpass=f=3000,afade=t=in:d=0.35:curve=exp,afade=t=out:st=0.35:d=0.35"),
    'clique.wav': ("aevalsrc='(random(0)*2-1)*exp(-900*t)+0.5*sin(2*PI*2600*t)*exp(-400*t)':d=0.06:s=48000", "highpass=f=800"),
    'digitacao.wav': ("aevalsrc='(random(0)*2-1)*0.7*lt(mod(t\\,0.105+0.03*sin(7*t))\\,0.007)':d=4:s=48000", "highpass=f=1200,lowpass=f=8000"),
    'ding.wav': ("aevalsrc='0.6*sin(2*PI*1318*t)*exp(-5*t)+0.3*sin(2*PI*2637*t)*exp(-8*t)':d=1.2:s=48000", None),
    'impacto.wav': ("aevalsrc='0.9*sin(2*PI*(45+60*exp(-20*t))*t)*exp(-3*t)+0.35*(random(0)*2-1)*exp(-14*t)':d=1.6:s=48000", "lowpass=f=6000"),
    'relogio.wav': ("aevalsrc='0.6*sin(2*PI*(3200-800*mod(floor(t/0.25)\\,2))*t)*lt(mod(t\\,0.25)\\,0.012)':d=1.5:s=48000", None),
}

# Trilha: pad de 4 acordes (Lá m · Fá · Dó · Sol), 2 s cada, loop de 8 s + pulso suave
NOTAS = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (261.63, 329.63, 392.0), (196.0, 246.94, 293.66)]


def freq(idx):
    expr = str(NOTAS[3][idx])
    for k in (2, 1, 0):
        expr = f'if(eq(mod(floor(t/2)\\,4)\\,{k})\\,{NOTAS[k][idx]}\\,{expr})'
    return expr


pad = '+'.join(f'0.12*sin(2*PI*{freq(i)}*t)' for i in range(3))
pulso = '0.25*sin(2*PI*55*t)*exp(-9*mod(t\\,0.5))'
TRILHA = (f"aevalsrc='({pad})*(0.75+0.25*sin(2*PI*0.25*t))+{pulso}':d=32:s=48000", 'lowpass=f=3500,aecho=0.8:0.6:120:0.25')


def gerar(dest, src, filtro):
    if dest.exists() and not FORCAR:
        print('  já existe', dest.name)
        return
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', src]
    if filtro:
        cmd += ['-af', filtro]
    cmd += ['-ac', '2', '-ar', str(SR), str(dest)]
    subprocess.run(cmd, check=True)
    print('  ✓', dest.name)


config.SFX.mkdir(parents=True, exist_ok=True)
config.TRILHA.parent.mkdir(parents=True, exist_ok=True)
for nome, (src, f) in SONS.items():
    gerar(config.SFX / nome, src, f)
gerar(config.TRILHA, *TRILHA)
print('Assets prontos em', config.ASSETS)
