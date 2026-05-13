from __future__ import annotations

from dataclasses import dataclass
import sys


@dataclass(frozen=True)
class Token:
    kind: str
    value: str
    position: int


@dataclass
class NumberNode:
    value: str


@dataclass
class StringNode:
    value: str


@dataclass
class IdentifierNode:
    name: str


@dataclass
class BinaryOpNode:
    left: object
    operator: str
    right: object


@dataclass
class CallNode:
    name: str
    arguments: list[object]


@dataclass
class AssignmentNode:
    name: str
    expression: object


@dataclass
class VarDeclarationNode:
    name: str
    expression: object | None


@dataclass
class ExpressionStatementNode:
    expression: object


@dataclass
class BlockNode:
    statements: list[object]


@dataclass
class ProgramNode:
    statements: list[object]


class Lexer:
    def __init__(self, source: str) -> None:
        self.source = source
        self.position = 0

    def tokenize(self) -> list[Token]:
        tokens: list[Token] = []
        while self.position < len(self.source):
            character = self.source[self.position]

            if character.isspace():
                self.position += 1
                continue

            if character.isalpha() or character == "_":
                start = self.position
                self.position += 1
                while self.position < len(self.source):
                    current = self.source[self.position]
                    if current.isalnum() or current == "_":
                        self.position += 1
                    else:
                        break
                word = self.source[start:self.position]
                token_kind = {"var": "VAR"}.get(word, "IDENT")
                tokens.append(Token(token_kind, word, start))
                continue

            if character.isdigit():
                start = self.position
                self.position += 1
                has_dot = False
                while self.position < len(self.source):
                    current = self.source[self.position]
                    if current.isdigit():
                        self.position += 1
                    elif current == "." and not has_dot:
                        has_dot = True
                        self.position += 1
                    else:
                        break
                tokens.append(Token("NUMBER", self.source[start:self.position], start))
                continue

            if character == '"':
                start = self.position
                self.position += 1
                value_parts: list[str] = []
                while self.position < len(self.source) and self.source[self.position] != '"':
                    if self.source[self.position] == "\\" and self.position + 1 < len(self.source):
                        self.position += 1
                    value_parts.append(self.source[self.position])
                    self.position += 1
                if self.position >= len(self.source):
                    raise ValueError(f"Cadena sin cerrar en la posicion {start}")
                self.position += 1
                tokens.append(Token("STRING", "".join(value_parts), start))
                continue

            token_map = {
                "+": "PLUS",
                "-": "MINUS",
                "*": "STAR",
                "/": "SLASH",
                "=": "ASSIGN",
                "(": "LPAREN",
                ")": "RPAREN",
                "{": "LBRACE",
                "}": "RBRACE",
                ",": "COMMA",
                ";": "SEMICOLON",
            }
            if character in token_map:
                tokens.append(Token(token_map[character], character, self.position))
                self.position += 1
                continue

            raise ValueError(f"Caracter invalido '{character}' en la posicion {self.position}")

        tokens.append(Token("EOF", "", self.position))
        return tokens


class Parser:
    def __init__(self, tokens: list[Token]) -> None:
        self.tokens = tokens
        self.position = 0

    def parse(self) -> ProgramNode:
        statements: list[object] = []
        while not self._check("EOF"):
            if self._check("SEMICOLON"):
                self._advance()
                continue
            statements.append(self._statement())
            if self._check("SEMICOLON"):
                self._advance()
            elif not self._check("EOF") and not self._check("RBRACE"):
                raise ValueError(self._message("Se esperaba ';' entre sentencias"))
        return ProgramNode(statements)

    def _statement(self) -> object:
        if self._check("VAR"):
            self._advance()
            name = self._consume("IDENT", "Se esperaba un identificador despues de 'var'").value
            expression: object | None = None
            if self._check("ASSIGN"):
                self._advance()
                expression = self._expression()
            return VarDeclarationNode(name, expression)

        if self._check("LBRACE"):
            self._advance()
            statements: list[object] = []
            while not self._check("RBRACE") and not self._check("EOF"):
                if self._check("SEMICOLON"):
                    self._advance()
                    continue
                statements.append(self._statement())
                if self._check("SEMICOLON"):
                    self._advance()
                elif not self._check("RBRACE"):
                    raise ValueError(self._message("Se esperaba ';' dentro del bloque"))
            self._consume("RBRACE", "Se esperaba '}' para cerrar el bloque")
            return BlockNode(statements)

        if self._check("IDENT") and self._check_next("ASSIGN"):
            name = self._advance().value
            self._advance()
            return AssignmentNode(name, self._expression())

        return ExpressionStatementNode(self._expression())

    def _expression(self) -> object:
        node = self._term()
        while self._check("PLUS") or self._check("MINUS"):
            operator = self._advance().value
            right = self._term()
            node = BinaryOpNode(node, operator, right)
        return node

    def _term(self) -> object:
        node = self._factor()
        while self._check("STAR") or self._check("SLASH"):
            operator = self._advance().value
            right = self._factor()
            node = BinaryOpNode(node, operator, right)
        return node

    def _factor(self) -> object:
        if self._check("NUMBER"):
            return NumberNode(self._advance().value)
        if self._check("STRING"):
            return StringNode(self._advance().value)
        if self._check("IDENT") and self._check_next("LPAREN"):
            name = self._advance().value
            self._advance()
            arguments: list[object] = []
            if not self._check("RPAREN"):
                while True:
                    arguments.append(self._expression())
                    if self._check("COMMA"):
                        self._advance()
                        continue
                    break
            self._consume("RPAREN", "Se esperaba ')' al cerrar la llamada")
            return CallNode(name, arguments)
        if self._check("IDENT"):
            return IdentifierNode(self._advance().value)
        if self._check("LPAREN"):
            self._advance()
            expression = self._expression()
            self._consume("RPAREN", "Se esperaba ')' al cerrar el parentesis")
            return expression
        raise ValueError(self._message("Se esperaba un numero, cadena, identificador o parentesis"))

    def _consume(self, kind: str, message: str) -> Token:
        if self._check(kind):
            return self._advance()
        raise ValueError(self._message(message))

    def _check(self, kind: str) -> bool:
        return self.tokens[self.position].kind == kind

    def _check_next(self, kind: str) -> bool:
        if self.position + 1 >= len(self.tokens):
            return False
        return self.tokens[self.position + 1].kind == kind

    def _advance(self) -> Token:
        token = self.tokens[self.position]
        self.position += 1
        return token

    def _message(self, message: str) -> str:
        token = self.tokens[self.position]
        return f"{message} cerca de '{token.value}' en la posicion {token.position}"


def format_tokens(tokens: list[Token]) -> str:
    lines = ["Componentes de la expresion:"]
    for token in tokens:
        if token.kind == "EOF":
            continue
        lines.append(f"- {token.kind}: {token.value}")
    return "\n".join(lines)


def format_ast(node: object, indent: int = 0) -> list[str]:
    prefix = "  " * indent

    if isinstance(node, ProgramNode):
        lines = [f"{prefix}Program"]
        for statement in node.statements:
            lines.extend(format_ast(statement, indent + 1))
        return lines

    if isinstance(node, BlockNode):
        lines = [f"{prefix}Block"]
        for statement in node.statements:
            lines.extend(format_ast(statement, indent + 1))
        return lines

    if isinstance(node, VarDeclarationNode):
        lines = [f"{prefix}VarDeclaration name={node.name}"]
        if node.expression is None:
            lines.append(f"{prefix}  <sin inicializador>")
        else:
            lines.extend(format_ast(node.expression, indent + 1))
        return lines

    if isinstance(node, AssignmentNode):
        lines = [f"{prefix}Assignment name={node.name}"]
        lines.extend(format_ast(node.expression, indent + 1))
        return lines

    if isinstance(node, ExpressionStatementNode):
        lines = [f"{prefix}ExpressionStatement"]
        lines.extend(format_ast(node.expression, indent + 1))
        return lines

    if isinstance(node, BinaryOpNode):
        lines = [f"{prefix}BinaryOp operator={node.operator}"]
        lines.extend(format_ast(node.left, indent + 1))
        lines.extend(format_ast(node.right, indent + 1))
        return lines

    if isinstance(node, CallNode):
        lines = [f"{prefix}Call name={node.name}"]
        for argument in node.arguments:
            lines.extend(format_ast(argument, indent + 1))
        return lines

    if isinstance(node, NumberNode):
        return [f"{prefix}Number value={node.value}"]

    if isinstance(node, StringNode):
        return [f'{prefix}String value="{node.value}"']

    if isinstance(node, IdentifierNode):
        return [f"{prefix}Identifier name={node.name}"]

    return [f"{prefix}{type(node).__name__}"]


def read_source(argv: list[str]) -> str:
    if len(argv) > 1:
        return " ".join(argv[1:]).strip()
    return input("Ingresa la expresion a analizar: ").strip()


def main() -> int:
    try:
        source = read_source(sys.argv)
        if not source:
            print("No se recibio ninguna expresion para analizar.")
            return 1

        lexer = Lexer(source)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        program = parser.parse()

        print(format_tokens(tokens))
        print()
        print("Analisis sintactico:")
        print("\n".join(format_ast(program)))
        print()
        print("El analisis sintactico fue correcto.")
        return 0
    except Exception as exc:
        print(f"Error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
