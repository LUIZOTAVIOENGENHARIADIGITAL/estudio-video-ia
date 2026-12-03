# Etapa 1 — Adobe After Effects (animações)

O After Effects monta as animações (gancho no quadro 0, cards, listas, CTA, zoom ancorado no rosto) e renderiza pelo `aerender`. O Claude controla o AE por **AppleScript** (`DoScriptFile`) — não precisa de plugin nem servidor extra.

## 1.1 Instalar
1. Instale o **Adobe Creative Cloud** (https://www.adobe.com/creativecloud/desktop-app.html) e faça login.
2. Em *Aplicativos*, instale o **After Effects** (versão mais recente, ex.: 2026).
3. Abra o After Effects uma vez, aceite os termos e confirme que abre um projeto vazio.

## 1.2 Liberar scripts (obrigatório, manual)
No After Effects: **Configurações (Settings) → Scripts e Expressões (Scripting & Expressions)** →
marque **"Permitir que scripts gravem arquivos e acessem a rede"** (*Allow Scripts to Write Files and Access Network*).

> Essa opção **não** pode ser ligada por script. Se o Claude tentar via `app.preferences`, vai falhar — é manual.

## 1.3 Permissão de automação do macOS
Na primeira vez que o Claude rodar um comando no AE, o macOS pergunta se o **Terminal** (ou o app onde o Claude Code roda) pode controlar o "Adobe After Effects". Clique **OK**.
Se negou sem querer: *Ajustes do Sistema → Privacidade e Segurança → Automação* → ative o After Effects para o Terminal.

## 1.4 Fonte
Instale a família **Poppins** (Google Fonts, licença livre OFL): https://fonts.google.com/specimen/Poppins → baixar → abrir os `.ttf` → *Instalar*. Reinicie o AE depois.
(Para usar outra fonte, mude `fontes` em `assets/marca/marca.json` com o nome PostScript, ex.: `Montserrat-Black`.)

## 1.5 Testar
Com o After Effects **aberto**:
```bash
python3 motor/adobe.py teste-ae
```
Esperado: `After Effects OK — versão 26.x`. Se der erro, veja "Problemas comuns".

## Problemas comuns
| Sintoma | Causa / solução |
|---|---|
| `Not authorized to send Apple events` | Etapa 1.3 — liberar Automação. |
| Script roda mas não grava resultado | Etapa 1.2 desmarcada. |
| `aerender` não encontrado | O motor procura em `/Applications/Adobe After Effects 20XX/aerender`. Se instalou em outro lugar, ajuste `config.json`. |
| Render truncado | O `editar.py` aborta sozinho; rode de novo. |
| AE lento / disco cheio | Feche o AE entre vídeos longos e limpe o cache (*Configurações → Mídia e Cache de Disco → Esvaziar*). Mantenha > 10 GB livres. |
| Diálogo aberto no AE | Qualquer janela modal trava a automação — feche e rode de novo. |

✅ Concluído quando `teste-ae` passar. Registre em `ESTADO.md` e siga para `02-premiere.md`.
