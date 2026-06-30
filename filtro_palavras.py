"""
filtro_palavras.py
==================
Motor de detecção de palavras proibidas resistente a tentativas de burla.

Usado tanto pelo bot do Discord quanto pelos exemplos de site (Flask).
Não depende de nenhuma lib externa — só Python puro, então nunca quebra
por falta de dependência.

Técnicas anti-burla aplicadas (na ordem):
  1) remover acentos (ex: "pôrra" -> "porra")
  2) tudo minúsculo
  3) mapear leetspeak/símbolos parecidos com letras (ex: "@" -> "a", "0" -> "o")
  4) remover separadores como "_", ".", espaços, "-" (ex: "cu_z@0" -> "cuza0" -> "cuzao")
  5) colapsar letras repetidas (ex: "caaaralhoo" -> "caralho")

Exemplo prático:
    "cu___z@0"  ->  remove separadores -> "cuz@0"
                ->  leetspeak (@ -> a, 0 -> o) -> "cuzao"
                ->  bate com a palavra banida "cuzao" -> BLOQUEADO
"""

import re
import unicodedata

# ----------------------------------------------------------------
# Mapa de leetspeak / símbolos usados pra disfarçar letras.
# Pode adicionar mais substituições aqui se quiser.
# ----------------------------------------------------------------
LEETSPEAK_MAP = {
    "0": "o", "1": "i", "!": "i", "3": "e", "4": "a", "@": "a",
    "5": "s", "$": "s", "7": "t", "+": "t", "8": "b", "9": "g",
    "|": "l", "ç": "c", "ph": "f", "vv": "w",
}


def _remover_acentos(texto: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn"
    )


def _aplicar_leetspeak(texto: str) -> str:
    for original, substituto in LEETSPEAK_MAP.items():
        texto = texto.replace(original, substituto)
    return texto


def _colapsar_repeticoes(texto: str) -> str:
    """'caaaralhoo' -> 'caralho' (remove letras repetidas em sequência)."""
    return re.sub(r"(.)\1+", r"\1", texto)


def normalizar(texto: str) -> str:
    """Versão 'limpa' do texto, mas mantendo espaços/pontuação como separadores."""
    if not texto:
        return ""
    texto = texto.lower()
    texto = _remover_acentos(texto)
    texto = _aplicar_leetspeak(texto)
    return texto


def normalizar_compacto(texto: str) -> str:
    """Versão sem NENHUM separador — pega tentativas de burla com espaços/símbolos."""
    texto = normalizar(texto)
    texto = re.sub(r"[^a-z0-9]", "", texto)
    texto = _colapsar_repeticoes(texto)
    return texto


def contem_palavra_proibida(
    texto: str,
    palavras_banidas: list[str],
    whitelist: list[str] | None = None,
) -> tuple[bool, str | None]:
    """
    Verifica se o texto contém alguma palavra proibida.
    Retorna (True/False, palavra_encontrada_ou_None).

    - Ignora entradas vazias nas listas (slots em branco no config).
    - Itens da whitelist nunca disparam o filtro, mesmo que pareçam suspeitos.
    """
    if not texto or not texto.strip():
        return False, None

    whitelist = whitelist or []
    texto_normal = normalizar(texto)
    texto_compacto = normalizar_compacto(texto)

    # whitelist tem prioridade: se a frase normalizada bate com algo
    # permitido explicitamente, não bloqueia.
    for permitido in whitelist:
        permitido = (permitido or "").strip()
        if permitido and normalizar(permitido) in texto_normal:
            return False, None

    for palavra in palavras_banidas:
        palavra = (palavra or "").strip()
        if not palavra:
            continue  # ignora slots vazios

        palavra_normal = normalizar(palavra)
        palavra_compacta = normalizar_compacto(palavra)

        # checagem 1: palavra "inteira" no texto normal (com limite de palavra)
        if re.search(rf"\b{re.escape(palavra_normal)}\b", texto_normal):
            return True, palavra

        # checagem 2: versão compactada (pega "cu___z@0", "p o r r a", etc.)
        # só aplicado a palavras com 4+ letras pra evitar falso positivo
        if len(palavra_compacta) >= 4 and palavra_compacta in texto_compacto:
            return True, palavra

    return False, None


# ------------------------------------------------------------------
# GANCHO OPCIONAL PARA IA DE MODERAÇÃO (avançado, não obrigatório)
# ------------------------------------------------------------------
# Se um dia você quiser uma camada extra de inteligência (detectar
# ofensas sem precisar estar na lista, sarcasmo, etc.), dá pra plugar
# uma API de moderação aqui (ex: OpenAI Moderation API, Perspective API).
# Por padrão isso fica DESLIGADO — o filtro acima já funciona 100% offline
# e sem depender de nenhuma API externa (logo, sem custo e sem travar
# se a internet cair).
#
# async def verificar_com_ia(texto: str) -> bool:
#     """Implemente aqui a chamada pra API de moderação externa, se quiser."""
#     return False
