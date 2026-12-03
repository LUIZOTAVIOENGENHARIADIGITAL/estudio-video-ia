#!/usr/bin/env python3
# CHECAGEM DE FALA (obrigatória, logo após cada clipe do MAGI-2 e ANTES do voice_change/edição).
# Uso: python3 motor/conferir_fala.py <clipe.mp4> "<fala esperada do roteiro>"   → sai 0 se bater, 1 se tiver palavra errada.
# Transcreve sem contexto (Whisper large-v3-turbo) e compara palavra a palavra com o roteiro (normalizado).
# Errou palavra comum (ex.: "de nevo", "ventas", "média") → REGERAR o clipe com a grafia fonética do DICIONÁRIO abaixo no prompt.
import sys, re, json, subprocess, difflib, unicodedata, pathlib, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import config
W = config.whisper()
if not W: raise SystemExit('mlx_whisper não encontrado — rode python3 motor/verificar_ambiente.py')
# Nomes próprios/siglas que o Whisper escreve diferente mas o som está certo (não contam como erro).
# ADICIONE AQUI as siglas/marcas do seu nicho (ex.: 'crm': {'crm', 'ceerreeme'}).
EQUIV = {'crm': {'crm', 'cerreeme', 'ceerreeme'}, 'ia': {'ia', 'eia'}, 'gigas': {'gigas', 'gb', '2gb'}, 'dois': {'dois', '2'}, 'oito': {'oito', '8'},
         'bio': {'bio'}, 'da': {'da', 'dar'}, 'pra': {'pra', 'para'}}
def norm(s):
    s = unicodedata.normalize('NFKD', s.lower()); s = ''.join(c for c in s if not unicodedata.combining(c))
    s = ' ' + ' '.join(re.findall(r"[a-z0-9]+", s)) + ' '
    for k in (' ce erre eme ', ' c r m '): s = s.replace(k, ' crm ')  # siglas soletradas → sigla
    for k, v in ((' para o ', ' pro '), (' para a ', ' pra '), (' para ', ' pra '), (' chat gpt ', ' chatgpt '), (' open ai ', ' openai '), (' cem por cento ', ' 100 '), (' por cento ', ' '), (' 100 por cento ', ' 100 ')): s = s.replace(k, v)
    return s.split()
clip, esperado = sys.argv[1], sys.argv[2]
out = pathlib.Path(tempfile.mkdtemp())
subprocess.run([W, clip, '--model', 'mlx-community/whisper-large-v3-turbo', '--language', 'pt', '--condition-on-previous-text', 'False',
                '--output-format', 'txt', '--output-dir', str(out), '--verbose', 'False'], capture_output=True)
ouvido = (out/(pathlib.Path(clip).stem + '.txt')).read_text()
a, b = norm(esperado), norm(ouvido)
def igual(x, y): return x == y or any(x in v and y in v for v in EQUIV.values())
erros = []
sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
for op, i1, i2, j1, j2 in sm.get_opcodes():
    if op == 'equal': continue
    ea, eb = ' '.join(a[i1:i2]), ' '.join(b[j1:j2])
    if op == 'replace' and i2 - i1 == j2 - j1 and all(igual(x, y) for x, y in zip(a[i1:i2], b[j1:j2])): continue
    if ''.join(a[i1:i2]) == ''.join(b[j1:j2]): continue  # só espaçamento ("pra"/"para" não entra aqui)
    if {ea, eb} <= {'pra', 'para', ''} or (ea, eb) in {('me da', 'me dar'), ('pra', 'para'), ('pro', 'para o'), ('pro', 'pra o')}: continue
    erros.append((ea or '∅', eb or '∅'))
print('OUVIDO:', ouvido.strip().replace('\n', ' '))
if erros:
    print('\n❌ PALAVRAS ERRADAS (roteiro → ouvido):'); [print(f'   "{x}" → "{y}"') for x, y in erros]
    print('\n→ Regerar o clipe com grafia fonética no prompt (ver docs/05-prompts-e-pronuncia.md) antes do voice_change.'); sys.exit(1)
print('\n✅ Fala confere com o roteiro.')
