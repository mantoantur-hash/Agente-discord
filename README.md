# 🤖 Bot de Moderação para Discord

Bot robusto e otimizado: **ban, mute (timeout), filtro de palavras anti-burla,
anti-spam e anti-raid**. Construído pra nunca travar — todo erro é capturado
e logado, o bot continua rodando normalmente.

## ✨ Funcionalidades

- 🚫 Filtro de palavras com proteção anti-burla (pega `cu___z@0`, `p o r r a`, `caaaralho`, `CaR4Lh0`, etc.)
- ⛔ `/banir` e `/silenciar` — comandos manuais de moderação
- 🔗 Bloqueio de links fora de uma whitelist + bloqueio de convites de outros servidores
- 🌊 Anti-spam: flood de mensagens, mensagens duplicadas, mass-mention, CAPS LOCK excessivo
- 🚨 Anti-raid: detecta entrada em massa de contas e expulsa automaticamente contas muito novas
- 📋 Sistema de avisos com punição configurável (mute, kick ou ban)
- 👑 Administradores nunca são moderados pelo filtro automático
- 🛡️ Try/except em cada handler — uma falha isolada nunca derruba o bot

## 🚀 Instalação

```bash
pip install -r requirements.txt
cp .env.example .env
# edite o .env e coloque o token do bot (Discord Developer Portal -> Bot -> Token)
python bot.py
```

**Importante:** no Discord Developer Portal, ative os "Privileged Gateway Intents"
chamados `SERVER MEMBERS INTENT` e `MESSAGE CONTENT INTENT` — sem isso o filtro
e o anti-raid não funcionam.

## ⚙️ Como editar palavras, links e regras

Tudo fica em **`config.py`**. Tem vários slots vazios (`""`) já prontos em
`BANNED_WORDS`, `WORD_WHITELIST` e `ALLOWED_DOMAINS` — só preencher entre as
aspas. Slots vazios são ignorados automaticamente, então não tem risco de
"quebrar" nada deixando alguns em branco.

```python
BANNED_WORDS = [
    "palavra1",
    "palavra2",
    "",   # <- slot vazio, preencha se quiser
    "",
]
```

O filtro já neutraliza variações/burla automaticamente (ver `filtro_palavras.py`),
então você só precisa escrever a palavra "normal" — não precisa cadastrar
"p0rr@", "p o r r a", etc., o sistema já entende essas variações sozinho.

## 💬 Comandos

| Comando | Permissão | O que faz |
|---|---|---|
| `/banir @membro motivo` | Banir membros | Bane do servidor |
| `/silenciar @membro minutos motivo` | Moderar membros | Aplica timeout |
| `/addpalavra palavra` | Admin | Adiciona à lista (até reiniciar) |
| `/listapalavras` | Admin | Mostra a lista atual |
| `/avisos @membro` | Admin | Mostra quantos avisos a pessoa tem |
| `/resetavisos @membro` | Admin | Zera os avisos |

## 🚨 Sobre o Anti-Raid

Quando `RAID_JOIN_THRESHOLD` contas entram em `RAID_WINDOW_SECONDS`, o modo
raid é ativado. Dependendo de `RAID_ACTION` em `config.py`:
- `"kick_new_accounts"`: expulsa automaticamente contas criadas há menos de `RAID_MIN_ACCOUNT_AGE_DAYS` dias
- `"lockdown"`: aumenta temporariamente o nível de verificação do servidor
- `"alert_only"`: só avisa no canal de log, sem agir

## 🧠 Sobre detecção "por IA"

O filtro usa normalização anti-burla (remove separadores, leetspeak, acentos,
letras repetidas) — é o método usado por bots de moderação profissionais e
funciona 100% offline, sem custo e sem depender de nenhuma API externa.

Uma "rede neural" de verdade exigiria treinar um modelo com milhares de
exemplos rotulados — isso é um projeto de ML separado, não algo que entra
num bot simples. Se um dia você quiser essa camada extra, deixei um espaço
preparado em `filtro_palavras.py` (`verificar_com_ia`) pra plugar uma API de
moderação externa (ex: OpenAI Moderation API) sem precisar reescrever nada.

## 📁 Estrutura

```
discord_moderation_bot/
├── bot.py                # lógica principal
├── filtro_palavras.py    # motor anti-burla (compartilhado com a versão de site)
├── config.py             # EDITE AQUI: palavras, links, regras
├── requirements.txt
├── .env.example
├── warnings.json          # criado automaticamente
└── README.md
```
