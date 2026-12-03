#!/usr/bin/env python3
"""Edição completa de um vídeo vertical a partir de <projeto>/spec.json.

Uso:  python3 motor/editar.py projetos/<nome>  [--skip-ae]

Etapas: junta clipes → transcreve (tempo de cada palavra) → resolve âncoras → rosto (cards nunca sobre o rosto) + zoom
        → After Effects (build_video.jsx + aerender) → áudio (voz nivelada, SFX, trilha −22 dB da voz)
        → Premiere (XML FCP7 importado e exportado via BridgeTalk) → master −14 LUFS → velocidade → QA.
Âncoras: "palavra" (1ª) · "palavra#2" (2ª) · "fim:palavra" · sufixo "+0.3" / "-0.2".
Requer After Effects e Premiere abertos (docs/01 e docs/02).
"""
import json, pathlib, re, shutil, statistics, subprocess, sys, time
import xml.etree.ElementTree as X

M = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(M))
import config, adobe

if len(sys.argv) < 2:
    raise SystemExit(__doc__)
CASA = pathlib.Path(sys.argv[1]).expanduser().resolve()
SKIP_AE = '--skip-ae' in sys.argv
SP = json.load(open(CASA / 'spec.json'))
NOME, STAMP = SP['nome'], time.strftime('%H%M%S')
VEL = float(SP.get('velocidade', 1.0))
MARCA = json.load(open(config.MARCA))
if MARCA.get('logo'):
    lp = pathlib.Path(MARCA['logo']).expanduser()
    MARCA['logo'] = str(lp if lp.is_absolute() else (config.RAIZ / lp).resolve())
for d in ('brutos', 'ae', 'audio', 'premiere', 'export', 'logs', '.tmp'):
    (CASA / d).mkdir(exist_ok=True)
TMP = CASA / '.tmp'
WHISPER, AER, PRESET = config.whisper(), config.aerender(), config.preset_premiere()
for nome, v in (('mlx_whisper', WHISPER), ('aerender', AER), ('preset do Premiere', PRESET)):
    if not v:
        raise SystemExit(f'{nome} não encontrado — rode python3 motor/verificar_ambiente.py')


def sh(*a, **k):
    return subprocess.run([str(x) for x in a], check=True, capture_output=True, text=True, **k)


def dur(p):
    return float(sh('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p).stdout)


def vol(p):
    e = subprocess.run(['ffmpeg', '-i', str(p), '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.search(r'mean_volume: (-?[\d.]+)', e).group(1)), float(re.search(r'max_volume: (-?[\d.]+)', e).group(1))


# 0) clipe base (junta os clipes se forem vários; normaliza 1080x1920 25 fps)
clips = [CASA / 'brutos' / c for c in SP['clips']]
for c in clips:
    if not c.exists():
        raise SystemExit(f'Clipe não encontrado: {c}')
SRC = CASA / 'brutos' / f'{NOME}_BASE.mp4'
n = len(clips)
ins = sum([['-i', c] for c in clips], [])
fc = ''.join(f'[{i}:v]fps=25,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1[v{i}];'
             f'[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo[a{i}];' for i in range(n))
fc += ''.join(f'[v{i}][a{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=1[v][a]'
sh('ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '14',
   '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '320k', SRC)
D = dur(SRC)
print('BASE', SRC.name, round(D, 2), 's')

# 1) transcrição com tempo de cada palavra
sh(WHISPER, SRC, '--model', 'mlx-community/whisper-large-v3-turbo', '--language', 'pt', '--word-timestamps', 'True',
   '--output-format', 'json', '--output-dir', TMP, '--verbose', 'False')
TR = json.load(open(TMP / (SRC.stem + '.json')))
W = [(re.sub(r'[^\wà-ú]', '', w['word'].strip().lower()), w['start'], w['end']) for s in TR['segments'] for w in s['words']]
(CASA / 'transcricao.txt').write_text(' '.join(f'{w}@{a:.2f}' for w, a, _ in W))
print('FALA', ' '.join(w for w, _, _ in W))


def at(anc):
    if isinstance(anc, (int, float)):
        return float(anc)
    m = re.match(r'^(fim:)?([^#+\-]+)(?:#(\d+))?([+\-][\d.]+)?$', anc.strip().lower())
    if not m:
        raise SystemExit(f'Âncora inválida: "{anc}"')
    fim, pal, nth, off = m.group(1), m.group(2), int(m.group(3) or 1), float(m.group(4) or 0)
    hits = [(a, e) for w, a, e in W if w.startswith(pal)]
    if len(hits) < nth:
        raise SystemExit(f'ÂNCORA NÃO ACHADA: "{anc}" — ajuste o spec.json (veja transcricao.txt)')
    a, e = hits[nth - 1]
    return round((e if fim else a) + off, 2)


# 2) elementos com tempos + roteiro de SFX
SF = 'sfx'
WH = [f'whoosh_{k}.wav' for k in (1, 2, 3)]
EL, ev = [], [(0.0, 'relogio.wav', 1.3, -30)]
for i, e in enumerate(SP['elementos']):
    e = dict(e)
    tp = e['tipo']
    e['t0'] = 0.0 if tp == 'hook' else at(e['de'])
    e['t1'] = D if tp == 'cta' else at(e['ate'])
    if tp == 'chat':
        e['ta'], e['tb'] = at(e['digita_de']), at(e['digita_ate'])
        ev += [(e['t0'] - 0.05, WH[i % 3], 0, -28), (e['ta'], 'digitacao.wav', max(e['tb'] - e['ta'], 0.5), -33)]
    elif tp == 'pill':
        ev.append((e['t0'], 'clique.wav', 0, -28))
    elif tp == 'notif':
        ev += [(e['t0'], WH[(i + 1) % 3], 0, -28), (e['t0'] + 0.14, 'ding.wav', 0.8, -30)]
    elif tp == 'lista':
        e['tempos'] = [at(p) for p in e['palavras']]
        ev.append((e['t0'], WH[i % 3], 0, -28))
        ev += [(t, 'clique.wav', 0, -30) for t in e['tempos']]
    elif tp == 'cta':
        ev.append((e['t0'], 'impacto.wav', 1.5, -28))
    EL.append(e)

# 2b) ROSTO (YuNet): nenhum card cobre o rosto + zoom de retenção ancorado no rosto
import cv2
det = cv2.FaceDetectorYN.create(str(config.YUNET), '', (1080, 1920), 0.6)
cap = cv2.VideoCapture(str(SRC))
FT = []
for k in range(int(D / 0.25)):
    cap.set(cv2.CAP_PROP_POS_MSEC, k * 250)
    ok, fr = cap.read()
    if not ok:
        break
    _, fs = det.detect(cv2.resize(fr, (1080, 1920)))
    if fs is not None and len(fs):
        x, y, w, h = max(fs[:, :4].tolist(), key=lambda b: b[2] * b[3])
        FT.append((k * 0.25, x, y, w, h))
if not FT:
    raise SystemExit('Rosto não detectado no vídeo (precisa aparecer de frente).')
mw = statistics.median(f[3] for f in FT)
mcx = statistics.median(f[1] + f[3] / 2 for f in FT)
mcy = statistics.median(f[2] + f[4] / 2 for f in FT)
FT = [f for f in FT if 0.7 * mw <= f[3] <= 1.4 * mw and abs(f[1] + f[3] / 2 - mcx) < 0.6 * mw and abs(f[2] + f[4] / 2 - mcy) < 0.8 * mw]
ZMAX = 1.13
AX = statistics.median(x + w / 2 for _, x, y, w, h in FT)
AY = statistics.median(y + h / 2 for _, x, y, w, h in FT)


def face_box(t0, t1):  # área do rosto na janela, com cabelo/margem e crescimento do zoom
    fs = [f for f in FT if t0 - 0.3 <= f[0] <= t1 + 0.3] or FT
    top = min(y - 0.30 * h for _, x, y, w, h in fs)
    bot = max(y + h * 1.05 for _, x, y, w, h in fs)
    return AY + (top - AY) * ZMAX - 30, AY + (bot - AY) * ZMAX + 30


EXT = {'hook': (-175, 145), 'pill': (-48, 48), 'notif': (-105, 105), 'cta': (-208, 190)}
DEFY = {'hook': 360, 'chat': 1150, 'pill': 1390, 'notif': 250, 'lista': 1080, 'cta': 1250}
TOPLIM, BOTLIM = 210, 1560


def ext(e):
    if e['tipo'] == 'chat':
        h = 150 + 52 * len(e['texto'].split('\r'))
        return (-h / 2, h / 2)
    if e['tipo'] == 'lista':
        return (-50, 125 + (len(e['itens']) - 1) * 112 + 48)
    return EXT[e['tipo']]


placed = []
for e in EL:
    a, b = ext(e)
    y = y_orig = e.get('y', DEFY[e['tipo']])
    ft, fb = face_box(e['t0'], e['t1'])
    for _ in range(6):
        hit = None
        if y + a < fb and y + b > ft:
            hit = (ft, fb)
        for (p0, p1, pt, pb) in placed:
            if p0 < e['t1'] and e['t0'] < p1 and y + a < pb and y + b > pt:
                hit = (pt, pb)
        if not hit:
            break
        y = hit[1] + 20 - a
    if y + b > BOTLIM:
        y2 = ft - 20 - b
        y = y2 if y2 + a >= TOPLIM else BOTLIM - b
    if round(y_orig) != round(y):
        print(f"  ↳ {e['tipo']} movido p/ y={round(y)} (rosto {round(ft)}–{round(fb)})")
    e['y'] = round(y)
    placed.append((e['t0'], e['t1'], y + a, y + b))

segs = [s['start'] for s in TR['segments']]
beats = sorted({0.0, *[e['t0'] for e in EL], *[t for e in EL for t in e.get('tempos', [])], *segs})
bt = []
for t in beats:
    if not bt or t - bt[-1] >= 1.2:
        bt.append(t)
full = []
for i, t in enumerate(bt):
    full.append(t)
    nxt = bt[i + 1] if i + 1 < len(bt) else D
    while nxt - full[-1] > 3.0:
        full.append(full[-1] + 2.6)
ZK, prev = [], 100
for i, t in enumerate(full):
    t2 = full[i + 1] if i + 1 < len(full) else D
    s0, s1 = (100, 106) if i % 2 == 0 else (113, 108)
    if i:
        ZK.append([round(t - 0.04, 2), prev])
    ZK += [[round(t, 2), s0], [round(t2 - 0.05, 2), s1]]
    prev = s1
ZOOM = dict(anchor=[round(AX), round(AY)], keys=ZK)
print(f'  rosto âncora {ZOOM["anchor"]} · {len(full)} batidas de zoom')
json.dump(EL, open(CASA / 'tempos.json', 'w'), indent=1, ensure_ascii=False)
for e in EL:
    print(f"  {e['tipo']:6} {e['t0']:6.2f} → {e['t1']:6.2f}  y={e['y']}")

# 3) After Effects
out_ae, aep = CASA / 'ae' / f'AE_{NOME}_{STAMP}.mp4', CASA / 'ae' / f'{NOME}.aep'
if SKIP_AE:
    out_ae = sorted((CASA / 'ae').glob(f'AE_{NOME}_*.mp4'))[-1]
else:
    spec = dict(nome=NOME, clip=str(SRC), out_ae=str(out_ae), aep=str(aep), elementos=EL, zoom=ZOOM, marca=MARCA)
    jsx = (M / 'build_video.jsx').read_text().replace('__SPEC__', json.dumps(spec, ensure_ascii=False))
    print('AE', adobe.rodar_ae(jsx))
    subprocess.run([AER, '-project', str(aep), '-reuse'], stdout=open(CASA / 'logs' / 'aerender.log', 'w'), stderr=subprocess.STDOUT)
if not (out_ae.exists() and abs(dur(out_ae) - D) < 0.2):
    raise SystemExit(f'Render do AE ausente/truncado ({out_ae}) — veja logs/aerender.log e rode de novo.')

# 4) áudio: voz nivelada · SFX (pico −28..−33 dB) · trilha 22 dB abaixo da voz
A = CASA / 'audio'
sh('ffmpeg', '-v', 'error', '-y', '-i', SRC, '-vn', '-ac', '2', '-ar', '48000', '-af',
   'highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-2:LRA=7', A / 'dialogo.wav')
vr = vol(A / 'dialogo.wav')[0]
ev = [x for x in ev if (config.SFX / x[1]).exists()]
if ev:
    inp, flt = [], []
    for i, (t, f, d, pk) in enumerate(ev):
        p = config.SFX / f
        inp += ['-i', p]
        corte = f'atrim=0:{d},afade=t=out:st={max(d - 0.3, 0)}:d=0.3,' if d else ''
        ms = int(max(t, 0) * 1000)
        flt.append(f'[{i}:a]{corte}aformat=sample_rates=48000:channel_layouts=stereo,volume={pk - vol(p)[1]}dB,adelay={ms}|{ms}[s{i}]')
    fc = ';'.join(flt) + ';' + ''.join(f'[s{i}]' for i in range(len(ev))) + f'amix=inputs={len(ev)}:normalize=0:duration=longest[o]'
    sh('ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', fc, '-map', '[o]', '-ar', '48000', TMP / 'sfx_raw.wav', timeout=180)
    sh('ffmpeg', '-v', 'error', '-y', '-i', TMP / 'sfx_raw.wav', '-af', 'apad', '-t', D, A / 'sfx.wav')
else:
    sh('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', D, A / 'sfx.wav')
if config.TRILHA.exists():
    sh('ffmpeg', '-v', 'error', '-y', '-stream_loop', '-1', '-i', config.TRILHA, '-t', D, '-af',
       f'aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.3,afade=t=out:st={D - 0.9}:d=0.9', TMP / 'trilha_raw.wav')
    sh('ffmpeg', '-v', 'error', '-y', '-i', TMP / 'trilha_raw.wav', '-af', f'volume={vr - 22 - vol(TMP / "trilha_raw.wav")[0]}dB', A / 'trilha.wav')
else:
    sh('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', D, A / 'trilha.wav')
print('MIX voz', vr, 'dB | trilha', vol(A / 'trilha.wav')[0], 'dB')

# 5) Premiere: XML (V1 AE · A1 voz · A2 SFX · A3 trilha) → importar → exportar
FPS, N = 25, int(round(D * 25))


def el(p, tag, val=None, **a):
    nd = X.SubElement(p, tag, a)
    nd.text = None if val is None else str(val)
    return nd


def rate(p):
    r = el(p, 'rate'); el(r, 'timebase', FPS); el(r, 'ntsc', 'FALSE')


def vchar(p):
    s = el(p, 'samplecharacteristics'); rate(s)
    for k, v in (('width', 1080), ('height', 1920), ('anamorphic', 'FALSE'), ('pixelaspectratio', 'square'), ('fielddominance', 'none')):
        el(s, k, v)


def item(trk, cid, name, path, media):
    c = el(trk, 'clipitem', id=cid); el(c, 'name', name); el(c, 'duration', N); rate(c)
    for k, x in (('start', 0), ('end', N), ('in', 0), ('out', N)):
        el(c, k, x)
    f = el(c, 'file', id='f' + cid); el(f, 'name', pathlib.Path(path).name); el(f, 'pathurl', pathlib.Path(path).as_uri())
    rate(f); el(f, 'duration', N); md = el(f, 'media')
    if media == 'video':
        vchar(el(md, 'video'))
    else:
        au = el(md, 'audio'); s = el(au, 'samplecharacteristics'); el(s, 'depth', 16); el(s, 'samplerate', 48000); el(au, 'channelcount', 2)
    st = el(c, 'sourcetrack'); el(st, 'mediatype', media); el(st, 'trackindex', 1)


root = X.Element('xmeml', version='4')
seq = el(el(el(root, 'project'), 'children'), 'sequence', id='seq1'); el(seq, 'name', NOME); el(seq, 'duration', N); rate(seq)
md = el(seq, 'media'); vd = el(md, 'video'); vchar(el(vd, 'format')); item(el(vd, 'track'), 'v1', 'AE · animações', out_ae, 'video')
au = el(md, 'audio'); el(au, 'numOutputChannels', 2)
for i, (stem, lab) in enumerate((('dialogo', 'Voz'), ('sfx', 'Efeitos sonoros'), ('trilha', 'Trilha −22 dB da voz'))):
    item(el(au, 'track'), f'a{i}', lab, A / f'{stem}.wav', 'audio')
X.indent(root)
xmlp = CASA / 'premiere' / f'{NOME}_{STAMP}.xml'
xmlp.write_bytes(b'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n' + X.tostring(root, encoding='utf-8'))
out_pr = CASA / 'export' / f'PR_{NOME}.mp4'
if out_pr.exists():
    out_pr.unlink()
cfg = dict(xml=str(xmlp), prproj=str(CASA / 'premiere' / f'{NOME}_{STAMP}.prproj'), out=str(out_pr), preset=PRESET, seq=NOME)
print('PREMIERE', adobe.rodar_premiere('var CFG=' + json.dumps(cfg) + ''';
  app.newProject(CFG.prproj); if (app.project.path != CFG.prproj) throw Error('projeto ativo nao e o novo: ' + app.project.path);
  var p = app.project; p.importFiles([CFG.xml], true, p.rootItem, false); var s = null;
  for (var i = 0; i < p.sequences.numSequences; i++) { if (p.sequences[i].name == CFG.seq) s = p.sequences[i]; }
  if (!s) throw Error('sequencia nao importada'); p.save();
  p.openSequence(s.sequenceID); var ok = s.exportAsMediaDirect(CFG.out, CFG.preset, app.encoder.ENCODE_ENTIRE); p.save();
  R({sequencia: s.name, exportou: ok, concluido: true});'''))
if not (out_pr.exists() and abs(dur(out_pr) - D) < 0.2):
    raise SystemExit('Exportação do Premiere ausente/truncada — confira o Premiere e rode com --skip-ae.')

# 6) master −14 LUFS + velocidade + QA
E = CASA / 'export'
fin = E / f'{NOME}.mp4'
um = E / '_originais_1x' / f'{NOME}_1x.mp4' if VEL != 1.0 else fin
um.parent.mkdir(exist_ok=True)
sh('ffmpeg', '-v', 'error', '-y', '-i', out_pr, '-map', '0:v', '-map', '0:a', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9',
   '-ar', '48000', '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart', um)
if VEL != 1.0:
    sh('ffmpeg', '-v', 'error', '-y', '-i', um, '-filter_complex',
       f'[0:v]setpts=PTS/{VEL}[v];[0:a]atempo={VEL},loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]', '-map', '[v]', '-map', '[a]',
       '-r', '30', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '320k',
       '-movflags', '+faststart', fin)
e = subprocess.run(['ffmpeg', '-i', str(fin), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
pretos = subprocess.run(['ffmpeg', '-i', str(fin), '-vf', 'blackdetect=d=0:pix_th=0.06', '-an', '-f', 'null', '-'],
                        capture_output=True, text=True).stderr.count('black_start')
sh('ffmpeg', '-v', 'error', '-y', '-i', fin, '-frames:v', '1', E / 'capa_quadro0.jpg')
df = dur(fin)
sh('ffmpeg', '-v', 'error', '-y', '-i', fin, '-vf', f'fps={12 / df},scale=270:480,tile=6x2', '-frames:v', '1', E / 'folha_quadros.jpg')
lufs = re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]
tp = re.findall(r'Peak:\s+(-?[\d.]+)', e)[-1]
print(f'\nFINAL {fin}  {df:.2f}s · {lufs} LUFS · pico {tp} dBTP · quadros pretos {pretos}')
print(f'Confira: {E / "capa_quadro0.jpg"} e {E / "folha_quadros.jpg"}')
if float(tp) > -1 or pretos:
    print('⚠️  QA: pico acima de −1 dBTP ou quadros pretos — revisar antes de publicar.')
