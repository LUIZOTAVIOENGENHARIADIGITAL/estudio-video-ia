# Estúdio de Vídeo com IA — instruções para o Claude

Você (Claude) opera este repositório para o usuário. Ele produz vídeos verticais (9:16) em que **o próprio usuário aparece e fala** — gerado por IA no **Higgsfield (modelo MAGI-2)** — com **animações no Adobe After Effects** e **montagem/exportação no Adobe Premiere Pro**, tudo disparado pelo terminal.

Fale com o usuário em português (BR), direto e prático. Uma etapa por vez; confirme cada uma antes de seguir.

## ⚠️ ORDEM OBRIGATÓRIA NA PRIMEIRA VEZ (Fase 0 — setup)

Não produza nenhum vídeo antes de concluir as 3 etapas abaixo, **nesta ordem**. Ao abrir o repositório pela primeira vez, rode `python3 motor/verificar_ambiente.py`, mostre o resultado e conduza o usuário pela primeira etapa pendente.

| # | Etapa | Guia | Para quê |
|---|---|---|---|
| 1 | **Adobe After Effects** — instalar, ativar scripts, testar | `docs/01-after-effects.md` | Animações (cards, gancho, CTA, zoom) |
| 2 | **Adobe Premiere Pro** — instalar, abrir, testar exportação | `docs/02-premiere.md` | Montagem das trilhas e exportação final |
| 3 | **Conta Higgsfield + MCP** — plano, conexão, **25 fotos** (personagem) e **2 min de áudio** (voz clonada) | `docs/03-higgsfield.md` | Gerar o vídeo com IA no MAGI-2 |

Etapas 1 e 2 bastam para editar vídeos gravados normalmente (câmera/celular). A etapa 3 é necessária **só se o usuário quiser vídeos criados com IA** — pergunte isso antes de abrir a etapa 3.

Ao concluir cada etapa, registre em `ESTADO.md` (crie se não existir): data, versão instalada, IDs gerados (soul_id, voice_id — nunca senhas/tokens).

## Produção (depois do setup)
Siga `docs/04-producao.md`. Resumo:
1. Roteiro em "beats" (gancho · explicação · exemplo · CTA), ~2,6 palavras/s, máx. 30 s por clipe.
2. MAGI-2 (9:16, `generate_audio: true`, prompt-base de `docs/05-prompts-e-pronuncia.md`) → baixar em `projetos/<nome>/brutos/parteN_magi.mp4`.
3. **Checagem de fala obrigatória**: `python3 motor/conferir_fala.py <clipe> "<fala>"` → ❌ = regerar com grafia fonética.
4. `voice_change` com a voz clonada do usuário → `brutos/parteN.mp4`.
5. `projetos/<nome>/spec.json` (cards ancorados nas palavras faladas) → `python3 motor/editar.py projetos/<nome>`.
6. QA (folha de quadros, nada sobre o rosto, áudio) → usuário aprova.

## Regras que não se negociam
- **Nunca** use rosto ou voz de outra pessoa sem autorização escrita dela. Os vídeos são do próprio usuário.
- Postagens de vídeo realista feito com IA levam aviso ("Vídeo criado com IA") e, no YouTube, "Conteúdo alterado ou sintético = Sim".
- Estime o custo antes de gerar (`estimate_video_cost`) e informe o usuário. MAGI-2 cobra por segundo.
- Fatos no roteiro só se verificados; não invente números, prazos ou preços.
- Nada de card cobrindo o rosto e nada no canto inferior direito (botões do Reels/TikTok) — o motor já cuida, mas confira na folha de quadros.
- Fotos, áudios e vídeos do usuário ficam em `projetos/` e `minhas-referencias/` (ignorados pelo git). **Nunca** faça commit deles.
