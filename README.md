# Estúdio de Vídeo com IA — After Effects + Premiere + Higgsfield (MAGI-2)

Processo para o Claude (Claude Code) produzir vídeos verticais prontos para Reels/TikTok/Shorts:

```
roteiro → [Higgsfield MAGI-2: você falando, gerado por IA] → checagem de pronúncia → voz clonada
       → After Effects (gancho, cards, lista, CTA, zoom no rosto) → Premiere (voz + SFX + trilha)
       → master −14 LUFS → QA automático (pretos, pico, capa no quadro 0)
```

## Requisitos
- **Mac com Apple Silicon** (M1 ou superior), macOS 14+, 30 GB livres.
- Assinatura **Adobe Creative Cloud** com After Effects e Premiere Pro.
- Conta **Higgsfield** com créditos (só para vídeos com IA).
- [Claude Code](https://claude.com/claude-code) instalado.
- Homebrew + `ffmpeg`, Python 3.9+ (o `verificar_ambiente.py` diz o que falta).

## Começar
```bash
git clone <url-deste-repo> estudio-video-ia
cd estudio-video-ia
brew install ffmpeg                  # se ainda não tiver
pip3 install -r requirements.txt     # OpenCV + Whisper local
mkdir -p minhas-referencias/fotos minhas-referencias/voz
claude
```
E diga: **"vamos começar o setup"**. O Claude segue o `CLAUDE.md`, que manda fazer nesta ordem:

1. [After Effects](docs/01-after-effects.md) — animações
2. [Premiere Pro](docs/02-premiere.md) — edição/exportação
3. [Higgsfield](docs/03-higgsfield.md) — conta, 25 fotos e 2 min de áudio para vídeos com IA no MAGI-2

Depois: [Produção](docs/04-producao.md) · [Prompts e pronúncia](docs/05-prompts-e-pronuncia.md).

## Estrutura
```
CLAUDE.md                 instruções que o Claude segue (ordem do setup + regras)
docs/                     guias passo a passo
motor/
  verificar_ambiente.py   checa tudo e baixa o detector de rosto
  gerar_assets.py         cria SFX e trilha próprios (sem direitos autorais de terceiros)
  conferir_fala.py        confere a pronúncia do clipe gerado contra o roteiro
  editar.py               edição completa a partir de projetos/<nome>/spec.json
  build_video.jsx         montagem no After Effects
  adobe.py                executa JSX no After Effects (AppleScript) e no Premiere (BridgeTalk)
assets/marca/marca.json   suas cores, fontes, logo e textos de CTA
exemplo/spec.json         modelo de vídeo
projetos/                 seus vídeos (fora do git)
```

## Personalizar a marca
Edite `assets/marca/marca.json` (cores em hex, fonte, caminho do logo PNG, textos do CTA). Troque `assets/sfx/*.wav` e `assets/musica/trilha.wav` por arquivos licenciados seus com os **mesmos nomes**, se quiser.
