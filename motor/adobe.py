#!/usr/bin/env python3
"""Executa ExtendScript (JSX) no After Effects via AppleScript e, a partir do AE, no Premiere via BridgeTalk.

Uso:
  python3 motor/adobe.py teste-ae          # AE aberto
  python3 motor/adobe.py teste-premiere    # AE + Premiere abertos
"""
import json, pathlib, subprocess, sys, tempfile, time, uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import config


def rodar_ae(codigo_jsx, timeout=600):
    """Roda JSX no After Effects. O JSX deve terminar numa expressão string; ela volta como retorno."""
    app = config.nome_app_ae()
    if not app:
        raise SystemExit('After Effects não encontrado em /Applications (veja docs/01-after-effects.md).')
    tmp = pathlib.Path(tempfile.mkdtemp(prefix='aejsx_'))
    saida, script = tmp / 'resultado.txt', tmp / 'script.jsx'
    script.write_text(
        'var __R__;\ntry { __R__ = String(eval(' + json.dumps(codigo_jsx) + ')); }\n'
        'catch (e) { __R__ = "ERRO: " + e.toString() + " (linha " + e.line + ")"; }\n'
        'var __F__ = new File(' + json.dumps(str(saida)) + '); __F__.encoding = "UTF-8"; __F__.open("w"); __F__.write(__R__); __F__.close();\n',
        encoding='utf-8')
    r = subprocess.run(['osascript', '-e', f'with timeout of {timeout} seconds',
                        '-e', f'tell application "{app}" to DoScriptFile "{script}"', '-e', 'end timeout'],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f'AppleScript falhou: {r.stderr.strip()}\n→ Libere Automação (Ajustes → Privacidade → Automação) e confira se o AE está aberto sem diálogos.')
    if not saida.exists():
        raise SystemExit('O AE rodou mas não gravou o resultado → ligue "Permitir que scripts gravem arquivos e acessem a rede" (docs/01).')
    res = saida.read_text(encoding='utf-8')
    if res.startswith('ERRO:'):
        raise SystemExit(f'Erro no JSX do After Effects: {res}')
    return res


def rodar_premiere(codigo_jsx, espera=450):
    """Envia JSX ao Premiere pelo AE (BridgeTalk). O código recebe a função R(obj) para devolver um resultado."""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix='prjsx_'))
    rel, corpo = tmp / 'resultado.json', tmp / 'premiere.jsx'
    corpo.write_text(
        'function R(o){ var f=new File(' + json.dumps(str(rel)) + '); f.encoding="UTF-8"; f.open("w"); f.write(o.toSource()); f.close(); }\n'
        'try { ' + codigo_jsx + ' } catch (e) { R({erro: e.toString() + " linha " + e.line}); }\n', encoding='utf-8')
    rodar_ae('var bt=new BridgeTalk(); bt.target=BridgeTalk.getSpecifier("premierepro")||"premierepro";'
             'var ff=new File(' + json.dumps(str(corpo)) + '); ff.encoding="UTF-8"; ff.open("r"); bt.body=ff.read(); ff.close(); bt.send(5); "enviado";')
    for _ in range(espera // 3):
        if rel.exists() and rel.stat().st_size:
            time.sleep(0.5)
            return rel.read_text(encoding='utf-8')
        time.sleep(3)
    raise SystemExit('SEM RESPOSTA do Premiere (aberto? mesma geração do AE? algum diálogo na tela?)')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'teste-ae':
        print('After Effects OK — versão', rodar_ae('app.version'))
    elif cmd == 'teste-premiere':
        print('Premiere OK —', rodar_premiere('R({versao: app.version, projeto: app.project ? app.project.name : null});', espera=60))
    else:
        print(__doc__)
