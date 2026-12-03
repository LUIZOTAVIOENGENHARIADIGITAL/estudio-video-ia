# Etapa 3 — Conta Higgsfield (vídeos com IA no MAGI-2)

Só é necessária para **vídeos gerados por IA**. Aqui o usuário cria a conta, conecta ao Claude e cadastra **o próprio rosto (25 fotos)** e **a própria voz (2 minutos de áudio)**. Isso é feito **uma vez**; depois cada vídeo só consome créditos.

> Use apenas o rosto e a voz do próprio usuário (ou de alguém que autorizou por escrito).

## 3.1 Criar a conta e escolher o plano
1. Acesse https://higgsfield.ai e crie a conta (Google ou e-mail).
2. Assine um plano com créditos suficientes. Referência de consumo: **MAGI-2 ≈ 2,5 créditos por segundo** (vídeo de 30 s ≈ 75 créditos; 40 s ≈ 110) + troca de voz por clipe. Treino de personagem e clone de voz consomem créditos uma vez.
3. O Claude sempre mostra o custo estimado (`estimate_video_cost`) antes de gerar.

## 3.2 Conectar o Higgsfield ao Claude (MCP)
No terminal:
```bash
claude mcp add --transport http higgsfield https://mcp.higgsfield.ai/mcp
```
Abra o `claude`, digite `/mcp`, selecione **higgsfield** → **Authenticate** e faça login no navegador.
Teste pedindo ao Claude: *"mostre meu saldo no Higgsfield"* (ferramenta `balance`).

> Alternativa: no **Claude Desktop/claude.ai**, *Configurações → Conectores → Adicionar conector personalizado* com a mesma URL. Os widgets visuais (upload, treino) funcionam melhor lá.

## 3.3 Separar as 25 fotos (rosto)
Pasta local: `minhas-referencias/fotos/` (ignorada pelo git). Regras:

| Quantidade | Tipo |
|---|---|
| 8 | Rosto de frente, luz suave, expressão neutra e sorrindo |
| 6 | Ângulo 3/4 (esquerda e direita) |
| 3 | Perfil |
| 8 | Plano médio (cintura para cima), roupas e lugares variados |

- Fotos **recentes**, nítidas, ≥ 1024 px, só a pessoa no quadro, sem óculos escuros/boné/filtro, sem cortar a cabeça.
- Variar roupa, fundo e luz (assim a IA aprende o rosto, não o cenário).
- Mesmo visual de cabelo/barba que vai aparecer nos vídeos.

**Como o Claude usa as 25 fotos:**
1. **Treina o personagem (Soul ID)** com as 25 → gera um `soul_id`. No Claude Desktop: ferramenta `soul_train_wizard` (widget). No Claude Code (terminal): `media_upload` de cada foto → `show_characters(action='train')` → `show_characters(action='status')` até concluir.
2. Escolhe as **10 melhores** (frente + 3/4 + plano médio) como `image_references` do MAGI-2 (o modelo aceita até 10).
3. Opcional: com o `soul_id`, gera uma **imagem de abertura** do usuário no cenário desejado (`generate_image`, modelo `soul_2`) e usa como `start_image` do MAGI-2 — identidade mais fiel e cenário controlado.

## 3.4 Gravar os 2 minutos de áudio (voz)
Arquivo: `minhas-referencias/voz/voz_2min.wav` (ou .m4a/.mp3).
- **2 minutos** de fala contínua, no tom dos vídeos (energia de "conversa com a câmera").
- Ambiente silencioso, sem música, sem eco, microfone a ~15 cm (celular serve, no modo voz/gravador).
- Texto variado: frases com perguntas, números, nomes da sua área — leia um texto seu ou fale livremente.
- Sem cortes bruscos, sem outra pessoa falando.

**Como o Claude usa o áudio:**
1. `create_voice` → aba **Upload** (o widget sobe o arquivo direto ao Higgsfield) e nomeia a voz → gera um `voice_id` (tipo `element`).
   No terminal sem widget: `media_upload` do áudio → `create_voice_from_confirmed_audio` com o `media_id`.
2. Em cada clipe gerado: `voice_change` com `voice_id` + `voice_type: "element"` → a fala sai com a voz clonada.
3. Opcional: um trecho de 10–30 s do mesmo áudio como `audio_references` no MAGI-2 (ajuda o ritmo/timbre).

## 3.5 Teste de aprovação (5–8 s)
Peça ao Claude um clipe curto de teste, 9:16, com o prompt-base de `05-prompts-e-pronuncia.md` e uma frase simples. Avalie:
- Rosto parece você? (se não: trocar as `image_references`, usar `start_image` do `soul_2`)
- Plano médio, luz suave, sem cara de "muito perto"?
- Voz após `voice_change` parece a sua?

## 3.6 Registrar
Em `ESTADO.md`: `soul_id`, `voice_id`, `media_id` das 10 fotos de referência, data. (IDs não são senhas, mas não publique em lugar aberto.) Se um `media_id` expirar, reenvie a foto.

✅ Concluído quando o teste for aprovado. Siga para `04-producao.md`.
