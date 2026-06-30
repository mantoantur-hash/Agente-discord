"""
Bot de Moderação para Discord
===============================
Funcionalidades: ban, mute (timeout), filtro de palavras (anti-burla),
anti-spam (flood, mensagens duplicadas, mass-mention, caps lock) e
anti-raid (entrada em massa de contas suspeitas).

Construído pra nunca travar: todo handler tem try/except e existe
um error handler global. Uma falha isolada nunca derruba o bot.

Como rodar:
    1) pip install -r requirements.txt
    2) Crie um arquivo .env (veja .env.example) com seu TOKEN
    3) python bot.py

Edite as palavras/links/regras em config.py — não precisa tocar aqui.
"""

import json
import logging
import os
from collections import deque
from datetime import datetime, timedelta, timezone

import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

import config
from filtro_palavras import contem_palavra_proibida, normalizar

# ------------------------------------------------------------------
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger("ModBotDiscord")

load_dotenv()
TOKEN = os.getenv("DISCORD_BOT_TOKEN")

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

# ------------------------------------------------------------------
# ESTADO EM MEMÓRIA
# ------------------------------------------------------------------
flood_tracker: dict[int, deque] = {}          # user_id -> timestamps
duplicate_tracker: dict[int, deque] = {}      # user_id -> últimas mensagens (texto)
joins_tracker: deque = deque()                # timestamps de entradas recentes (anti-raid)
raid_mode_ativo = {"status": False, "ate": None}


# ------------------------------------------------------------------
# PERSISTÊNCIA DE AVISOS
# ------------------------------------------------------------------
def carregar_avisos() -> dict:
    if not os.path.exists(config.WARNINGS_FILE):
        return {}
    try:
        with open(config.WARNINGS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        logger.error("Erro ao ler warnings.json: %s", e)
        return {}


def salvar_avisos(dados: dict) -> None:
    try:
        with open(config.WARNINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=2)
    except OSError as e:
        logger.error("Erro ao salvar warnings.json: %s", e)


def incrementar_aviso(guild_id: int, user_id: int) -> int:
    dados = carregar_avisos()
    g, u = str(guild_id), str(user_id)
    dados.setdefault(g, {})
    dados[g][u] = dados[g].get(u, 0) + 1
    salvar_avisos(dados)
    return dados[g][u]


def resetar_avisos(guild_id: int, user_id: int) -> None:
    dados = carregar_avisos()
    g, u = str(guild_id), str(user_id)
    if g in dados and u in dados[g]:
        dados[g][u] = 0
        salvar_avisos(dados)


# ------------------------------------------------------------------
# UTILITÁRIOS
# ------------------------------------------------------------------
async def log_canal(guild: discord.Guild, mensagem: str):
    if not config.LOG_CHANNEL_ID:
        return
    try:
        canal = guild.get_channel(config.LOG_CHANNEL_ID)
        if canal:
            await canal.send(mensagem)
    except Exception as e:
        logger.error("Erro ao logar no canal: %s", e)


def e_admin(membro: discord.Member) -> bool:
    return membro.guild_permissions.administrator or membro.guild_permissions.ban_members


async def aplicar_punicao(membro: discord.Member, acao: str, motivo: str, minutos: int = 0):
    try:
        if acao == "ban":
            await membro.ban(reason=motivo)
            return config.MSG_PUNICAO_BAN.format(nome=membro.display_name)
        elif acao == "kick":
            await membro.kick(reason=motivo)
            return config.MSG_PUNICAO_KICK.format(nome=membro.display_name)
        else:  # mute via timeout nativo do Discord
            ate = discord.utils.utcnow() + timedelta(minutes=minutos)
            await membro.timeout(ate, reason=motivo)
            return config.MSG_PUNICAO_MUTE.format(nome=membro.display_name, minutos=minutos)
    except discord.Forbidden:
        logger.warning("Sem permissão para punir %s (cargo do bot muito baixo?)", membro)
        return f"⚠️ Não tenho permissão para punir {membro.display_name} (verifique o cargo do bot)."
    except Exception as e:
        logger.error("Erro ao punir %s: %s", membro, e)
        return None


async def processar_violacao(message: discord.Message, motivo_msg: str):
    """Incrementa aviso e aplica punição se atingir o limite."""
    membro = message.author
    avisos = incrementar_aviso(message.guild.id, membro.id)
    await message.channel.send(motivo_msg)

    if avisos >= config.MAX_WARNINGS:
        resultado = await aplicar_punicao(
            membro, config.WARN_ACTION, "Limite de avisos atingido",
            minutos=config.MUTE_MINUTES,
        )
        if resultado:
            await message.channel.send(resultado)
        resetar_avisos(message.guild.id, membro.id)


# ------------------------------------------------------------------
# ANTI-SPAM
# ------------------------------------------------------------------
async def verificar_flood(message: discord.Message) -> bool:
    agora = datetime.now(timezone.utc)
    user_id = message.author.id
    historico = flood_tracker.setdefault(user_id, deque())
    historico.append(agora)

    limite = agora - timedelta(seconds=config.FLOOD_INTERVAL_SECONDS)
    while historico and historico[0] < limite:
        historico.popleft()

    if len(historico) > config.FLOOD_MAX_MSG:
        resultado = await aplicar_punicao(
            message.author, "mute", "Flood/spam de mensagens", minutos=config.FLOOD_MUTE_MINUTES
        )
        await message.channel.send(
            config.MSG_FLOOD.format(nome=message.author.display_name, minutos=config.FLOOD_MUTE_MINUTES)
        )
        historico.clear()
        return True
    return False


async def verificar_mensagens_duplicadas(message: discord.Message) -> bool:
    user_id = message.author.id
    texto_normal = normalizar(message.content)
    if not texto_normal:
        return False

    historico = duplicate_tracker.setdefault(user_id, deque(maxlen=config.DUPLICATE_MSG_LIMIT))
    historico.append(texto_normal)

    if len(historico) == config.DUPLICATE_MSG_LIMIT and len(set(historico)) == 1:
        resultado = await aplicar_punicao(
            message.author, "mute", "Mensagens repetidas (spam)", minutos=config.FLOOD_MUTE_MINUTES
        )
        await message.channel.send(
            config.MSG_DUPLICATE.format(nome=message.author.display_name, minutos=config.FLOOD_MUTE_MINUTES)
        )
        historico.clear()
        return True
    return False


def verificar_mass_mention(message: discord.Message) -> bool:
    total_mencoes = len(message.mentions) + len(message.role_mentions)
    return total_mencoes >= config.MASS_MENTION_LIMIT


def verificar_caps(message: discord.Message) -> bool:
    texto = message.content
    if len(texto) < config.CAPS_MIN_LENGTH:
        return False
    letras = [c for c in texto if c.isalpha()]
    if not letras:
        return False
    proporcao_maiusculas = sum(1 for c in letras if c.isupper()) / len(letras)
    return proporcao_maiusculas >= config.CAPS_PERCENT_LIMIT


# ------------------------------------------------------------------
# FILTRO DE LINKS
# ------------------------------------------------------------------
def extrair_dominios(texto: str) -> list[str]:
    import re
    achados = re.findall(r"https?://([a-zA-Z0-9.-]+)", texto)
    achados += re.findall(r"\bdiscord\.gg/\S+", texto)
    return achados


def link_e_permitido(dominio: str) -> bool:
    if config.BLOCK_DISCORD_INVITES and "discord.gg" in dominio:
        return False
    dominio = dominio.lower().replace("www.", "").split("/")[0]
    for permitido in config.ALLOWED_DOMAINS:
        permitido = (permitido or "").strip().lower()
        if permitido and (dominio == permitido or dominio.endswith("." + permitido)):
            return True
    return False


# ------------------------------------------------------------------
# EVENTOS
# ------------------------------------------------------------------
@bot.event
async def on_ready():
    logger.info("Bot conectado como %s", bot.user)
    try:
        await bot.tree.sync()
    except Exception as e:
        logger.error("Erro ao sincronizar comandos: %s", e)


@bot.event
async def on_member_join(member: discord.Member):
    try:
        agora = datetime.now(timezone.utc)
        joins_tracker.append(agora)
        janela = agora - timedelta(seconds=config.RAID_WINDOW_SECONDS)
        while joins_tracker and joins_tracker[0] < janela:
            joins_tracker.popleft()

        if len(joins_tracker) >= config.RAID_JOIN_THRESHOLD and not raid_mode_ativo["status"]:
            raid_mode_ativo["status"] = True
            await log_canal(
                member.guild,
                config.MSG_RAID_DETECTADO.format(
                    qtd=len(joins_tracker), janela=config.RAID_WINDOW_SECONDS, acao=config.RAID_ACTION
                ),
            )
            logger.warning("RAID DETECTADO em %s", member.guild.name)

        if raid_mode_ativo["status"]:
            idade_conta = agora - member.created_at
            if (
                config.RAID_ACTION == "kick_new_accounts"
                and idade_conta.days < config.RAID_MIN_ACCOUNT_AGE_DAYS
            ):
                await member.kick(reason="Anti-raid: conta muito nova durante raid detectado")
                await log_canal(member.guild, f"🚨 {member} removido (conta nova durante raid).")
            elif config.RAID_ACTION == "lockdown":
                # Trava a entrada de convites/novos membros temporariamente
                try:
                    await member.guild.edit(
                        verification_level=discord.VerificationLevel.high
                    )
                except Exception as e:
                    logger.error("Erro ao aplicar lockdown: %s", e)

        # desativa o modo raid automaticamente depois da janela sem novas entradas
        if raid_mode_ativo["status"] and len(joins_tracker) <= 1:
            raid_mode_ativo["status"] = False

    except Exception as e:
        logger.exception("Erro no on_member_join: %s", e)


@bot.event
async def on_message(message: discord.Message):
    try:
        if message.author.bot or not message.guild:
            return
        if e_admin(message.author):
            await bot.process_commands(message)
            return

        # 1) anti-spam
        if await verificar_flood(message):
            return
        if await verificar_mensagens_duplicadas(message):
            return
        if verificar_mass_mention(message):
            resultado = await aplicar_punicao(
                message.author, "mute", "Mass mention", minutos=config.FLOOD_MUTE_MINUTES
            )
            await message.channel.send(
                config.MSG_MASS_MENTION.format(nome=message.author.display_name, minutos=config.FLOOD_MUTE_MINUTES)
            )
            return
        if verificar_caps(message):
            await message.delete()
            return

        # 2) links proibidos
        dominios = extrair_dominios(message.content)
        if dominios and not all(link_e_permitido(d) for d in dominios):
            await message.delete()
            avisos = incrementar_aviso(message.guild.id, message.author.id)
            await processar_violacao(
                message,
                config.MSG_LINK.format(
                    nome=message.author.display_name, avisos=avisos, max_avisos=config.MAX_WARNINGS
                ),
            )
            return

        # 3) palavras proibidas
        encontrado, _ = contem_palavra_proibida(
            message.content, config.BANNED_WORDS, config.WORD_WHITELIST
        )
        if encontrado:
            await message.delete()
            avisos = incrementar_aviso(message.guild.id, message.author.id)
            await processar_violacao(
                message,
                config.MSG_PALAVRAO.format(
                    nome=message.author.display_name, avisos=avisos, max_avisos=config.MAX_WARNINGS
                ),
            )
            return

        await bot.process_commands(message)

    except Exception as e:
        logger.exception("Erro no on_message: %s", e)


@bot.event
async def on_command_error(ctx, error):
    logger.error("Erro de comando: %s", error)


# ------------------------------------------------------------------
# COMANDOS SLASH (/ban, /mute, /addpalavra, etc.)
# ------------------------------------------------------------------
@bot.tree.command(name="banir", description="Bane um membro do servidor")
@app_commands.checks.has_permissions(ban_members=True)
async def banir(interaction: discord.Interaction, membro: discord.Member, motivo: str = "Não especificado"):
    try:
        await membro.ban(reason=motivo)
        await interaction.response.send_message(f"⛔ {membro.display_name} foi banido. Motivo: {motivo}")
    except Exception as e:
        logger.error("Erro no comando /banir: %s", e)
        await interaction.response.send_message("⚠️ Não consegui banir esse membro (verifique permissões).")


@bot.tree.command(name="silenciar", description="Silencia (timeout) um membro por X minutos")
@app_commands.checks.has_permissions(moderate_members=True)
async def silenciar(interaction: discord.Interaction, membro: discord.Member, minutos: int, motivo: str = "Não especificado"):
    try:
        ate = discord.utils.utcnow() + timedelta(minutes=minutos)
        await membro.timeout(ate, reason=motivo)
        await interaction.response.send_message(f"🔇 {membro.display_name} foi silenciado por {minutos} min.")
    except Exception as e:
        logger.error("Erro no comando /silenciar: %s", e)
        await interaction.response.send_message("⚠️ Não consegui silenciar esse membro (verifique permissões).")


@bot.tree.command(name="addpalavra", description="Adiciona uma palavra à lista de banidas (temporário, até reiniciar)")
@app_commands.checks.has_permissions(administrator=True)
async def addpalavra(interaction: discord.Interaction, palavra: str):
    palavra_limpa = palavra.strip().lower()
    if palavra_limpa and palavra_limpa not in config.BANNED_WORDS:
        config.BANNED_WORDS.append(palavra_limpa)
        await interaction.response.send_message(f"✅ Palavra '{palavra_limpa}' adicionada.")
    else:
        await interaction.response.send_message("Já está na lista ou é inválida.")


@bot.tree.command(name="listapalavras", description="Mostra as palavras banidas atualmente")
@app_commands.checks.has_permissions(administrator=True)
async def listapalavras(interaction: discord.Interaction):
    palavras = [p for p in config.BANNED_WORDS if p.strip()]
    await interaction.response.send_message("Palavras banidas:\n" + ", ".join(palavras))


@bot.tree.command(name="avisos", description="Mostra quantos avisos um membro tem")
@app_commands.checks.has_permissions(administrator=True)
async def avisos_cmd(interaction: discord.Interaction, membro: discord.Member):
    dados = carregar_avisos()
    qtd = dados.get(str(interaction.guild.id), {}).get(str(membro.id), 0)
    await interaction.response.send_message(f"{membro.display_name} tem {qtd} aviso(s).")


@bot.tree.command(name="resetavisos", description="Zera os avisos de um membro")
@app_commands.checks.has_permissions(administrator=True)
async def resetavisos_cmd(interaction: discord.Interaction, membro: discord.Member):
    resetar_avisos(interaction.guild.id, membro.id)
    await interaction.response.send_message(f"✅ Avisos de {membro.display_name} zerados.")


@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error):
    logger.error("Erro em comando slash: %s", error)
    try:
        if not interaction.response.is_done():
            await interaction.response.send_message("⚠️ Ocorreu um erro ao executar esse comando.", ephemeral=True)
    except Exception:
        pass


# ------------------------------------------------------------------
def main():
    if not TOKEN:
        raise RuntimeError(
            "DISCORD_BOT_TOKEN não encontrado. Crie um .env com DISCORD_BOT_TOKEN=seu_token"
        )
    logger.info("Iniciando bot...")
    bot.run(TOKEN, log_handler=None)


if __name__ == "__main__":
    main()
