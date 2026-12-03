# Etapa 2 — Adobe Premiere Pro (montagem e exportação)

O Premiere recebe uma sequência pronta (XML) com 4 trilhas — **V1** vídeo animado do AE · **A1** voz · **A2** efeitos sonoros · **A3** trilha 22 dB abaixo da voz — e exporta o MP4. O projeto `.prproj` fica salvo para ajustes manuais finos, se o usuário quiser.

O comando chega ao Premiere **pelo After Effects** (BridgeTalk, comunicação nativa entre apps Adobe). Por isso a Etapa 1 vem antes.

## 2.1 Instalar
1. No Creative Cloud, instale o **Premiere Pro** da **mesma geração** do After Effects (ex.: ambos 2026).
2. Abra o Premiere uma vez, aceite os termos, feche a tela inicial.

## 2.2 Deixar aberto
Durante a edição, **After Effects e Premiere precisam estar abertos**, sem diálogos na tela. O motor cria um projeto novo no Premiere a cada vídeo (nome com horário, para o Premiere não reaproveitar mídia em cache).

## 2.3 Testar
Com AE **e** Premiere abertos:
```bash
python3 motor/adobe.py teste-premiere
```
Esperado: `Premiere OK — versão 26.x`.

## Problemas comuns
| Sintoma | Causa / solução |
|---|---|
| `SEM RESPOSTA do Premiere` | Premiere fechado, carregando, ou com diálogo aberto (ex.: "Recuperar projeto?"). Feche o diálogo e rode de novo. |
| Versões diferentes (AE 2026 + Premiere 2027) | O BridgeTalk pode não achar o Premiere. Use a mesma geração. |
| Preset de exportação não encontrado | O motor usa "Match Source – High bitrate" do próprio Premiere. Se não achar, informe o caminho de um `.epr` em `config.json` (`preset_premiere`). |
| Premiere travou após renomear projeto aberto | Nunca renomeie um `.prproj` aberto. Force o fechamento e reabra. |

✅ Concluído quando `teste-premiere` passar. Registre em `ESTADO.md`.

**Neste ponto já é possível editar vídeos gravados normalmente** (coloque o `.mp4` em `projetos/<nome>/brutos/` e siga `04-producao.md` a partir do passo 5). Para vídeos criados com IA, siga para `03-higgsfield.md`.
