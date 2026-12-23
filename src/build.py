"""Genera el index.html autónomo a partir de src/src.html y src/words.json.

También valida el banco de palabras para que un error de edición se detecte
antes de publicar. La misma palabra puede aparecer en categorías distintas
(por ejemplo, «Tiburón» como animal y como película), pero no repetirse
dentro de una misma categoría.
"""

import base64
import json
import pathlib
import re
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"


def _normalise(text):
    text = unicodedata.normalize("NFKD", text.casefold())
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", text).strip()


def validate_words(words):
    """Valida la estructura de words.json y devuelve el diccionario.

    Lanza ValueError con un mensaje claro si encuentra algún problema.
    """
    if not isinstance(words, dict) or not words:
        raise ValueError("words.json debe ser un objeto con al menos una categoría")

    for category, pairs in words.items():
        if not isinstance(category, str) or not category.strip():
            raise ValueError("Cada categoría debe tener un nombre no vacío")
        if not isinstance(pairs, list) or not pairs:
            raise ValueError(f"La categoría «{category}» debe tener al menos una pareja")

        seen = set()
        for index, pair in enumerate(pairs, start=1):
            where = f"«{category}», pareja {index}"
            if not isinstance(pair, (list, tuple)) or len(pair) != 2:
                raise ValueError(f"{where}: debe ser [palabra, pista]")
            word, hint = pair
            if not isinstance(word, str) or not word.strip():
                raise ValueError(f"{where}: la palabra secreta no puede estar vacía")
            if not isinstance(hint, str) or not hint.strip():
                raise ValueError(f"{where}: la pista no puede estar vacía")
            if _normalise(word) == _normalise(hint):
                raise ValueError(f"{where}: la pista no puede ser igual que la palabra")
            key = _normalise(word)
            if key in seen:
                raise ValueError(f"{where}: «{word}» está repetida en esta categoría")
            seen.add(key)
    return words


def load_words(path=None):
    path = pathlib.Path(path) if path else SRC / "words.json"
    try:
        words = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"words.json no es JSON válido: {exc}") from exc
    return validate_words(words)


def _font_face(filename, family, weight):
    data = (SRC / "fonts" / filename).read_bytes()
    encoded = base64.b64encode(data).decode("ascii")
    return (
        f'@font-face{{font-family:"{family}";font-weight:{weight};'
        f'font-display:swap;src:url(data:font/woff2;base64,{encoded}) format("woff2")}}'
    )


def build_html(words=None):
    """Devuelve el HTML final sin escribirlo en disco."""
    if words is None:
        words = load_words()
    else:
        validate_words(words)

    source = (SRC / "src.html").read_text(encoding="utf-8")
    for placeholder in ("/*FONTS*/", "/*WORDS*/"):
        if source.count(placeholder) != 1:
            raise ValueError(f"src/src.html debe contener exactamente un {placeholder}")

    fonts = (
        _font_face("Dela.woff2", "Dela Gothic One", 400)
        + "\n"
        + _font_face("Figtree.woff2", "Figtree", "400 800")
    )
    words_json = "{\n" + ",\n".join(
        f"{json.dumps(category, ensure_ascii=False)}: "
        f"{json.dumps(pairs, ensure_ascii=False)}"
        for category, pairs in words.items()
    ) + "\n}"
    return source.replace("/*FONTS*/", fonts).replace("/*WORDS*/", words_json)


def main():
    html = build_html()
    (ROOT / "index.html").write_text(html, encoding="utf-8")
    print(len(html))


if __name__ == "__main__":
    main()
