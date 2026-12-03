# Prompts do MAGI-2 e pronúncia em PT-BR

## Prompt-base — clipe 1
Substitua o que está entre `< >`. Envie com `image_references` (até 10 fotos) **ou** com `start_image` (imagem de abertura gerada com `soul_2`) — os dois não combinam no mesmo pedido.

```
Vertical creator video, MEDIUM SHOT from the waist up, filmed from about 1.5 meters at eye level,
steady camera with very subtle natural movement, 35mm-equivalent lens, no wide-angle distortion.
The camera and any tripod are NOT visible. The person from the reference images — keep the exact
face identity: <descrição curta: formato do rosto, cabelo, barba, cor dos olhos> — wearing <roupa>,
<cenário: ex. sitting relaxed at a wooden desk in a modern home office, softly blurred background>.
Soft, even, flattering frontal key light; smooth, natural, well-rested skin, relaxed forehead,
calm confident expression, no raised eyebrows. Talks to the camera in Brazilian Portuguese at a
natural confident pace with light hand gestures.
Beat 1 (<gesto>): "<fala>"
Beat 2 (<gesto>): "<fala>"
Beat 3 (<gesto>): "<fala>"
Accurate lip sync, clear voice, quiet room tone, no music, no on-screen text, no subtitles.
```
Parâmetros: `model: magi_2`, `aspect_ratio: 9:16`, `duration` = segundos da fala + 1 (máx. 30), `generate_audio: true`.

## Clipe 2 em diante (vídeos > 30 s)
`start_image` = **último quadro do clipe anterior** (extraia com `ffmpeg -sseof -0.1 -i parte1_magi.mp4 -frames:v 1 ultimo.png` e suba com `media_upload`), sem `image_references`, e comece o prompt com:
`Continue the same shot: same person, same clothes, same place, same framing and light.` + beats.

## O que aprendemos (evita refação)
- **Plano médio** (cintura pra cima, ~1,5 m). Close-up de selfie exagera rugas e "cara de perto".
- "Sem sobrancelha levantada" e "testa relaxada" no prompt melhoram muito a expressão.
- Se o prompt mencionar "tripé" ou "câmera", o modelo **coloca** o tripé na cena. Diga que não aparecem.
- Gestos e entonação seguem os **beats**: um beat por frase, com o gesto entre parênteses.
- O áudio do MAGI-2 é bom em PT-BR, mas **erra palavras**. O erro nasce na geração, não na troca de voz → **sempre** rode `conferir_fala.py` **antes** do `voice_change`.

## Dicionário fonético (escrever no texto entre aspas do prompt)
| No roteiro | Escreva no prompt | Erro observado |
|---|---|---|
| Siglas (ex.: CRM, API) | letra por letra: "cê érre ême", "a pê í" | sigla trocada ou lida em inglês |
| de novo | de nôvo | "de nevo" |
| vendas | vêndas | "ventas" (espanhol) |
| mídia | prefira sinônimo ("arquivos") | "média" |
| biblioteca | evite ("pasta de arquivos") | "bibliotessa" |
| anúncios | prefira "campanhas" | "aúncios" |
| ChatGPT / OpenAI | tchét gê pê tê / ôupen ei ái | — |
| IA | í á | "EIA" |
| números | por extenso: "dois gigas", "oito horas" | dígitos lidos em inglês |

Regras gerais: palavras simples e curtas; evitar palavras parecidas com espanhol; marcas estrangeiras escritas como se pronunciam.
⚠️ A checagem automática não pega tudo (o Whisper "corrige" sozinho alguns erros). Antes de editar, **ouça** cada clipe nas palavras com "c"/"s" e vogais abertas/fechadas.
