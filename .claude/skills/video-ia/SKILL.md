---
name: video-ia
description: Estúdio de vídeo vertical com IA — setup (After Effects → Premiere → Higgsfield com 25 fotos e 2 min de voz) e produção de vídeos com MAGI-2, animações no AE e montagem no Premiere. Use quando o usuário digitar /video-ia, pedir "fazer o setup", "criar um vídeo com IA", "gerar vídeo comigo falando", "editar esse vídeo", "treinar meu rosto/voz no Higgsfield".
---

# /video-ia

1. Leia `CLAUDE.md` na raiz do repositório e `ESTADO.md` (se existir).
2. Rode `python3 motor/verificar_ambiente.py`.
3. Se houver pendência no setup → conduza a **primeira etapa pendente, na ordem**: `docs/01-after-effects.md` → `docs/02-premiere.md` → `docs/03-higgsfield.md` (a 3 só se o usuário quiser vídeo com IA). Uma etapa por vez, confirmando com o usuário.
4. Setup completo → siga `docs/04-producao.md` (roteiro → MAGI-2 → `conferir_fala.py` → `voice_change` → `spec.json` → `editar.py` → QA → aprovação do usuário).
5. Sempre: estimar custo antes de gerar, nunca commitar fotos/áudios/vídeos, aviso "Vídeo criado com IA" ao publicar.
