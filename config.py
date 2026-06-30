# ==========================================================
#  CONFIGURAÇÃO DO BOT DE DISCORD — EDITE LIVREMENTE
# ==========================================================
# Slots vazios ("") são ignorados pelo filtro — pode preencher
# quando quiser, sem medo de quebrar nada.

# -----------------------------------------------------------
# 1) PALAVRAS PROIBIDAS
# -----------------------------------------------------------
# O filtro já neutraliza tentativas de burla automaticamente
# (ex: "cu___z@0", "p o r r a", "caaaralho") — você só precisa
# escrever a palavra normal aqui, sem se preocupar com variações.
BANNED_WORDS = [
    "porra",
    "caralho",
    "merda",
    "buceta",
    "puta",
    "viado",
    "corno",
    "arrombado",
    "desgracado",
    "fdp",
    "vsf",
    "vtnc",
    "cuzao",
    "tnc",
    "piranha",
    "otario",
    "idiota",
    "imbecil",
    "retardado",
    # ---- slots vazios extras (preencha como quiser) ----
    "",
    "",
    "",
    "",
    "",
    "",
    "",
    "",
    "",
    "",
    "",
]

# -----------------------------------------------------------
# 2) WHITELIST (palavras/frases que NUNCA devem ser bloqueadas,
#    mesmo que pareçam suspeitas — protege contra falso positivo)
# -----------------------------------------------------------
WORD_WHITELIST = [
    # "scunthorpe",
    "",
    "",
    "",
    "",
    "",
]

# -----------------------------------------------------------
# 3) LINKS / DOMÍNIOS PERMITIDOS (whitelist)
# -----------------------------------------------------------
ALLOWED_DOMAINS = [
    "youtube.com",
    "youtu.be",
    "tenor.com",
    "giphy.com",
    "discord.com",
    # ---- slots vazios extras ----
    "",
    "",
    "",
    "",
    "",
]

BLOCK_DISCORD_INVITES = True  # bloqueia convites de outros servidores (discord.gg/...)

# -----------------------------------------------------------
# 4) SISTEMA DE AVISOS / PUNIÇÃO POR PALAVRA OU LINK PROIBIDO
# -----------------------------------------------------------
MAX_WARNINGS = 3
WARN_ACTION = "mute"          # opções: "mute", "kick", "ban"
MUTE_MINUTES = 60

# -----------------------------------------------------------
# 5) ANTI-SPAM
# -----------------------------------------------------------
FLOOD_MAX_MSG = 6              # nº de mensagens...
FLOOD_INTERVAL_SECONDS = 8     # ...nesse intervalo = considerado flood
FLOOD_MUTE_MINUTES = 10

DUPLICATE_MSG_LIMIT = 3        # nº de mensagens IDÊNTICAS seguidas = spam
MASS_MENTION_LIMIT = 5         # nº de @menções numa única mensagem = spam
CAPS_PERCENT_LIMIT = 0.7       # 70%+ da mensagem em CAIXA ALTA = spam (msgs longas)
CAPS_MIN_LENGTH = 10           # só aplica regra de CAPS em mensagens com 10+ caracteres

# -----------------------------------------------------------
# 6) ANTI-RAID (entrada em massa de contas suspeitas)
# -----------------------------------------------------------
RAID_JOIN_THRESHOLD = 8        # nº de entradas...
RAID_WINDOW_SECONDS = 30       # ...nesse intervalo = ativa modo raid
RAID_MIN_ACCOUNT_AGE_DAYS = 3  # contas mais novas que isso, durante um raid, são expulsas
RAID_ACTION = "kick_new_accounts"  # opções: "kick_new_accounts", "lockdown", "alert_only"
RAID_LOCKDOWN_MINUTES = 15     # se RAID_ACTION = "lockdown", quanto tempo trava convites/chat

# ID do canal onde o bot avisa sobre raids e ações automáticas (opcional)
# Coloque o ID do canal (clique direito no canal -> Copiar ID, com modo dev ativado)
LOG_CHANNEL_ID = None  # exemplo: 123456789012345678

# -----------------------------------------------------------
# 7) MENSAGENS DO BOT (edite o texto se quiser)
# -----------------------------------------------------------
MSG_PALAVRAO = "🚫 {nome}, sua mensagem foi removida por conter linguagem proibida. ({avisos}/{max_avisos} avisos)"
MSG_LINK = "🔗 {nome}, esse link não é permitido aqui. ({avisos}/{max_avisos} avisos)"
MSG_FLOOD = "⚠️ {nome} foi silenciado por {minutos} min por enviar mensagens em excesso."
MSG_DUPLICATE = "⚠️ {nome} foi silenciado por {minutos} min por repetir a mesma mensagem (spam)."
MSG_MASS_MENTION = "⚠️ {nome} foi silenciado por {minutos} min por mencionar muitas pessoas de uma vez."
MSG_PUNICAO_MUTE = "🔇 {nome} atingiu o limite de avisos e foi silenciado por {minutos} minutos."
MSG_PUNICAO_KICK = "👋 {nome} atingiu o limite de avisos e foi removido do servidor."
MSG_PUNICAO_BAN = "⛔ {nome} atingiu o limite de avisos e foi banido do servidor."
MSG_RAID_DETECTADO = "🚨 **RAID DETECTADO!** {qtd} contas entraram em {janela}s. Ação automática: {acao}."

# -----------------------------------------------------------
# 8) ARQUIVOS DE PERSISTÊNCIA (não precisa editar)
# -----------------------------------------------------------
WARNINGS_FILE = "warnings.json"

# -----------------------------------------------------------
# 9) ESPAÇO LIVRE PRA SUAS PRÓPRIAS CONFIGURAÇÕES FUTURAS
# -----------------------------------------------------------
# CONFIG_EXTRA_1 = None
# CONFIG_EXTRA_2 = None
# CONFIG_EXTRA_3 = None
# CONFIG_EXTRA_4 = None
# CONFIG_EXTRA_5 = None
