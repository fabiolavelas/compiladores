import re


TOKEN_PATTERNS: list[tuple[str, str]] = [
    ("KEYWORD", r"\b(if|else|while|for|return|int|float|bool|void|var)\b"),
    ("NUMBER", r"^\d+(\.\d+)?$"),
    ("IDENTIFIER", r"^[a-zA-Z_][a-zA-Z0-9_]*$"),
    ("OPERATOR", r"^(\+|\-|\*|/|==|!=|<=|>=|=|<|>)$"),
    ("SYMBOL", r"^([(){}\[\];,])$"),
    ("BOOLEAN", r"\b(True|False)\b"),
    ("STRING", r"^(\".*?\"|'.*?')$"),
]


def tokenizar(texto: str) -> list[str]:
    """Divide el texto en tokens individuales."""
    tokens: list[str] = []
    i = 0
    while i < len(texto):
        if texto[i].isspace():
            i += 1
            continue

        if i < len(texto) - 1:
            dos_chars = texto[i : i + 2]
            if dos_chars in ["==", "!=", "<=", ">="]:
                tokens.append(dos_chars)
                i += 2
                continue

        if texto[i] in "+-*/=<>(){}[];,":
            tokens.append(texto[i])
            i += 1
            continue

        if texto[i].isdigit():
            numero = ""
            while i < len(texto) and (texto[i].isdigit() or texto[i] == "."):
                numero += texto[i]
                i += 1
            tokens.append(numero)
            continue

        if texto[i].isalpha() or texto[i] == "_":
            identificador = ""
            while i < len(texto) and (texto[i].isalnum() or texto[i] == "_"):
                identificador += texto[i]
                i += 1
            tokens.append(identificador)
            continue

        if texto[i] in ['"', "'"]:
            comilla = texto[i]
            cadena_str = comilla
            i += 1
            while i < len(texto) and texto[i] != comilla:
                cadena_str += texto[i]
                i += 1
            if i < len(texto):
                cadena_str += texto[i]
                i += 1
            tokens.append(cadena_str)
            continue

        tokens.append(texto[i])
        i += 1

    return tokens


def clasificar_token(token: str) -> tuple[str, str]:
    """Clasifica un token segun los patrones definidos."""
    for nombre_token, patron in TOKEN_PATTERNS:
        if re.fullmatch(patron, token):
            return nombre_token, patron
    return "NO RECONOCIDO", "N/A"


def analizar_lexico(texto: str) -> list[tuple[str, str, str]]:
    """Retorna una lista con (lexema, tipo, patron)."""
    resultado: list[tuple[str, str, str]] = []
    for token in tokenizar(texto):
        tipo, patron = clasificar_token(token)
        resultado.append((token, tipo, patron))
    return resultado


def formatear_reporte_lexico(texto: str) -> str:
    analisis = analizar_lexico(texto)
    lineas = [
        "=" * 50,
        f"Entrada: {texto}",
        f"Tokens encontrados: {len(analisis)}",
        "=" * 50,
    ]

    for indice, (lexema, tipo, patron) in enumerate(analisis, 1):
        lineas.extend(
            [
                f"\nToken #{indice}:",
                f"  Lexema: '{lexema}'",
                f"  Tipo: {tipo}",
                f"  Patron: {patron}",
            ]
        )

    lineas.append("\n" + "=" * 50)
    return "\n".join(lineas)


def analizar_cadena() -> None:
    while True:
        cadena = input("Ingresa el texto a evaluar (o 'salir'): ").strip()

        if cadena.lower() == "salir":
            break

        print("\n" + formatear_reporte_lexico(cadena) + "\n")

if __name__ == "__main__":
    analizar_cadena()
