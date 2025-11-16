import os
import re
import unicodedata

def normalize(text: str) -> str:
    """Convierte texto a minúsculas, sin tildes ni caracteres especiales."""
    text = text.lower()
    text = unicodedata.normalize("NFD", text)
    text = text.encode("ascii", "ignore").decode("utf-8")
    return text

def get_context_from_file(query: str, base_path: str = None) -> str:
    """
    Recupera el bloque más relevante del archivo base_conocimiento.txt,
    usando coincidencia flexible, sinónimos y normalización.
    """
    if base_path is None:
        base_path = os.path.join(os.path.dirname(__file__), "../..", "base_conocimiento.txt")
    base_path = os.path.abspath(base_path)

    if not os.path.exists(base_path):
        return "No se encontró la base de conocimiento."

    with open(base_path, "r", encoding="utf-8") as f:
        texto = f.read()

    # Mantener títulos junto con el bloque siguiente
    bloques = re.findall(r"===.*?===\s*[\s\S]*?(?=(?:===|$))", texto)

    # Normalizar query
    query_norm = normalize(query)
    stopwords = {"de", "del", "la", "el", "los", "las", "para", "un", "una", "que", "y", "en", "al", "por"}
    query_tokens = [w for w in re.findall(r"\w+", query_norm) if w not in stopwords and len(w) > 2]

    synonyms = {
        "bachiller": ["bachillerato", "grado", "titulo"],
        "constancia": ["certificado", "documento", "acreditacion"],
        "egresado": ["graduado", "terminado", "finalizado"],
        "carnet": ["carne", "credencial", "identificacion"],
        "estudios": ["academico", "curso", "programa"]
    }

    # 🔹 Expansión de tokens con sinónimos y combinaciones clave
    expanded_tokens = set(query_tokens)
    for token in query_tokens:
        for key, values in synonyms.items():
            if token == key or token in values:
                expanded_tokens.add(key)
                expanded_tokens.update(values)

    # Añadir combinaciones clave ("constancia egresado", "certificado egresado", etc.)
    if "constancia" in expanded_tokens and "egresado" in expanded_tokens:
        expanded_tokens.update(["constancia egresado", "certificado egresado", "documento egresado"])

    scored_blocks = []

    # 🔹 Análisis de cada bloque
    for bloque in bloques:
        bloque_norm = normalize(bloque)

        # Detectar título
        titulo_match = re.search(r"===\s*(.*?)\s*===", bloque)
        titulo_norm = normalize(titulo_match.group(1)) if titulo_match else ""

        score = 0

        # 🔹 Bonus si el título coincide con la consulta completa
        if query_norm in titulo_norm or titulo_norm in query_norm:
            score += 5

        # 🔹 Bonus si alguna frase compuesta coincide
        for token in expanded_tokens:
            if token in titulo_norm:
                score += 3

        # 🔹 Coincidencias dentro del contenido
        for token in expanded_tokens:
            if re.search(rf"\b{re.escape(token)}\b", bloque_norm):
                score += 2
            elif token in bloque_norm:
                score += 1

        if score > 0:
            scored_blocks.append((score, bloque.strip()))

    # 🔹 Si no hay coincidencias, ofrecer títulos disponibles
    if not scored_blocks:
        titulos = re.findall(r"===\s*(.*?)\s*===", texto)
        disponibles = ", ".join(titulos)
        return (
            f"No se encontró información exacta sobre tu consulta. "
            f"Estos son los trámites disponibles: {disponibles}."
        )

    # 🔹 Ordenar por score y devolver los 3 mejores bloques
    scored_blocks.sort(reverse=True, key=lambda x: x[0])
    top_blocks = [b[1] for b in scored_blocks[:3]]

    return "\n\n".join(top_blocks)
