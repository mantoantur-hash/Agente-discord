"""
app.py — Exemplo de uso do filtro de palavras num site (backend Python/Flask)
==============================================================================
Serve como uma API que qualquer formulário de comentário, chat ou campo de
texto do seu site pode chamar antes de salvar/exibir o conteúdo.

Como rodar:
    pip install -r requirements.txt
    python app.py
    # API disponível em http://localhost:5000

Como usar (exemplo de chamada do frontend):
    POST /verificar
    { "texto": "sua mensagem aqui" }

    Resposta:
    { "bloqueado": true, "motivo": "palavra_proibida" }
    ou
    { "bloqueado": false }

Esse mesmo arquivo também serve de exemplo pra moderar um chat em tempo real
(basta chamar verificar_texto() antes de salvar/transmitir cada mensagem).
"""

import logging

from flask import Flask, jsonify, request

import config
from filtro_palavras import contem_palavra_proibida

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("FiltroSite")

app = Flask(__name__)

# Rastreador simples de flood por IP (em memória — para produção de alto
# tráfego, troque por Redis; aqui já evita travar em uso normal)
from collections import deque
from datetime import datetime, timedelta, timezone

FLOOD_MAX_MSG = 8
FLOOD_INTERVAL_SEGUNDOS = 10
flood_tracker: dict[str, deque] = {}


def verificar_flood(ip: str) -> bool:
    agora = datetime.now(timezone.utc)
    historico = flood_tracker.setdefault(ip, deque())
    historico.append(agora)
    limite = agora - timedelta(seconds=FLOOD_INTERVAL_SEGUNDOS)
    while historico and historico[0] < limite:
        historico.popleft()
    return len(historico) > FLOOD_MAX_MSG


def verificar_texto(texto: str, ip: str = "desconhecido") -> dict:
    """Função central — chame ela de onde quiser no seu backend."""
    try:
        if verificar_flood(ip):
            return {"bloqueado": True, "motivo": "flood"}

        encontrado, palavra = contem_palavra_proibida(
            texto, config.BANNED_WORDS, config.WORD_WHITELIST
        )
        if encontrado:
            return {"bloqueado": True, "motivo": "palavra_proibida"}

        return {"bloqueado": False}
    except Exception as e:
        logger.exception("Erro ao verificar texto: %s", e)
        # em caso de erro inesperado, não bloqueia o usuário à toa
        return {"bloqueado": False, "erro": "falha_interna_ignorada"}


@app.route("/verificar", methods=["POST"])
def verificar():
    try:
        dados = request.get_json(silent=True) or {}
        texto = dados.get("texto", "")
        ip = request.remote_addr or "desconhecido"
        resultado = verificar_texto(texto, ip)
        return jsonify(resultado)
    except Exception as e:
        logger.exception("Erro na rota /verificar: %s", e)
        return jsonify({"bloqueado": False, "erro": "falha_interna_ignorada"}), 200


@app.errorhandler(Exception)
def tratar_erro_global(e):
    logger.exception("Erro não tratado na API: %s", e)
    return jsonify({"erro": "erro_interno"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
