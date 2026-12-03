# Produção de um vídeo (depois do setup)

Pré-requisito: Etapas 1 e 2 concluídas (e a 3, se for vídeo com IA). After Effects e Premiere **abertos**.

## 1. Pasta do vídeo
```bash
mkdir -p projetos/01-meu-video/brutos
cp exemplo/spec.json projetos/01-meu-video/
```

## 2. Roteiro em beats
Estrutura que retém: **gancho (0–2 s) · como funciona · exemplo concreto · CTA**.
- ~2,6 palavras por segundo → 30 s ≈ 75 palavras. Máx. **30 s por clipe** no MAGI-2; vídeo de 40–60 s = 2 clipes.
- Só fatos verificáveis. Frases curtas. Aplique o dicionário fonético (`05-prompts-e-pronuncia.md`) no texto que vai para o prompt; guarde a versão "normal" para a checagem.

## 3. Gerar no Higgsfield (vídeo com IA)
1. `estimate_video_cost` → informe o custo ao usuário e aguarde o OK.
2. `generate_video` com `magi_2`, 9:16, `generate_audio: true`, prompt-base + `image_references` (ou `start_image`).
3. `jobs_wait` → baixar o resultado em `projetos/<nome>/brutos/parte1_magi.mp4`.

> Vídeo gravado com câmera/celular? Pule para o passo 6 com o arquivo em `brutos/parte1.mp4`.

## 4. Checagem de fala (obrigatória)
```bash
python3 motor/conferir_fala.py projetos/<nome>/brutos/parte1_magi.mp4 "<fala do roteiro, grafia normal>"
```
- ✅ → segue.
- ❌ → **regerar** o clipe trocando a palavra errada pela grafia fonética ou por um sinônimo. Não tente consertar na edição.
- Mesmo com ✅, **ouça** o clipe (o Whisper às vezes corrige sozinho).

## 5. Voz clonada
`voice_change` com `video_id` = job do clipe aprovado, `voice_id` do `ESTADO.md`, `voice_type: "element"` → baixar como `brutos/parte1.mp4`.
Vídeo com 2+ clipes: repetir 3–5 para cada parte (a parte 2 usa o último quadro da 1 como `start_image`).

## 6. spec.json
Lista de clipes e de elementos animados, **ancorados nas palavras faladas**:
```json
{
 "nome": "MEU_VIDEO_01",
 "clips": ["parte1.mp4", "parte2.mp4"],
 "velocidade": 1.0,
 "elementos": [
  {"tipo": "hook", "l1": "LINHA BRANCA", "l2": "LINHA DESTAQUE", "ate": "palavra-1"},
  {"tipo": "chat", "de": "pedi", "ate": "e#2", "texto": "linha 1\rlinha 2", "digita_de": "me", "digita_ate": "fim:parte"},
  {"tipo": "pill", "de": "devolveu", "ate": "pronto", "texto": "TEXTO CURTO", "cor": "verde"},
  {"tipo": "notif", "de": "chegou", "ate": "depois", "titulo": "Assistente  ·  08:00", "corpo": "linha 1\rlinha 2"},
  {"tipo": "lista", "de": "três", "ate": "clica-0.1", "titulo": "TÍTULO", "itens": ["A", "B", "C"], "palavras": ["primeiro", "segundo", "terceiro"]},
  {"tipo": "cta", "de": "clica"}
 ]
}
```
**Âncoras**: `"palavra"` (1ª vez que é falada, por início de palavra) · `"palavra#2"` (2ª vez) · `"fim:palavra"` (quando termina) · `"palavra+0.3"` / `"palavra-0.2"` (desloca em segundos).
**Elementos**: `hook` (capa, já pronto no quadro 0) · `chat` (texto sendo digitado) · `pill` (confirmação; `cor`: destaque/verde/azul/fundo) · `notif` (notificação no topo) · `lista` (itens entram na palavra de cada um) · `cta` (até o fim; textos do `marca.json` ou `l1/l2/l3`).
Opcionais: `y` (posição vertical), `w` (largura da pill), `size` (tamanho do hook). Sem emoji no texto.
`velocidade`: 1.0 normal; 1.2 deixa mais dinâmico (guarda o 1x em `export/_originais_1x/`).

## 7. Editar
```bash
python3 motor/editar.py projetos/<nome>
```
Faz: junta clipes → transcreve com tempo de cada palavra → resolve âncoras → detecta o rosto e **tira qualquer card de cima dele** → zoom de retenção (nada parado > 3 s) → After Effects (monta + renderiza) → áudio (voz nivelada, SFX, trilha −22 dB da voz) → Premiere (sequência + exportação) → master −14 LUFS → QA.
Âncora não encontrada → abra `projetos/<nome>/transcricao.txt` e ajuste a palavra.
Só refazer áudio/Premiere sem renderizar o AE de novo: `--skip-ae`.

## 8. QA e aprovação
O script imprime: LUFS, pico (TP ≤ −1), quadros pretos (0) e salva `export/capa_quadro0.jpg` e `export/folha_quadros.jpg`.
Confira na folha: gancho legível no quadro 0 (é a miniatura do post), nada cobrindo o rosto, nada no canto inferior direito. **O usuário assiste e aprova antes de postar.**

## 9. Publicar
Legenda com **"Vídeo criado com IA"**. No YouTube Studio, marcar *Conteúdo alterado ou sintético = Sim*. Arquivo final: `projetos/<nome>/export/<NOME>.mp4`.
