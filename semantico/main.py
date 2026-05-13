from __future__ import annotations

from dataclasses import dataclass
import sys


@dataclass(frozen=True)
class Token:
    kind: str
    value: str
    position: int


@dataclass(frozen=True)
class SemanticError:
    category: str
    message: str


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


@dataclass(frozen=True)
class FunctionSignature:
    name: str
    parameter_types: list[str]
    return_type: str


@dataclass
class Symbol:
    name: str
    kind: str
    type_name: str
    scope_level: int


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
                raise ValueError(self._message("Se esperaba ';' entre expresiones"))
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


class SemanticAnalyzer:
    def __init__(self) -> None:
        self.scopes: list[dict[str, Symbol]] = [{}]
        self.closed_scopes: list[dict[str, Symbol]] = []
        self.all_symbols: list[Symbol] = []
        self.errors: list[SemanticError] = []
        self.results: list[str] = []
        self.functions: dict[str, FunctionSignature] = {
            "suma": FunctionSignature("suma", ["number", "number"], "number"),
            "raiz": FunctionSignature("raiz", ["number"], "float"),
            "concat": FunctionSignature("concat", ["string", "string"], "string"),
            "imprimir": FunctionSignature("imprimir", ["any"], "void"),
        }

    def analyze(self, program: ProgramNode) -> None:
        for index, statement in enumerate(program.statements, start=1):
            self._analyze_statement(statement, index)

    def _analyze_statement(self, statement: object, index: int) -> None:
        if isinstance(statement, BlockNode):
            self._enter_scope()
            for nested_index, nested_statement in enumerate(statement.statements, start=1):
                self._analyze_statement(nested_statement, nested_index)
            self._leave_scope()
            self.results.append(f"[{index}] bloque => analizado")
            return

        if isinstance(statement, VarDeclarationNode):
            if self._current_scope_contains(statement.name):
                self._error(
                    "Declaraciones multiples",
                    f"La variable '{statement.name}' ya fue declarada en este ambito",
                )
                self.results.append(f"[{index}] var {statement.name} => declaracion duplicada")
                return

            inferred_type = "unknown"
            if statement.expression is not None:
                inferred_type = self._infer_type(statement.expression)
                if inferred_type == "unknown":
                    self.results.append(f"[{index}] var {statement.name} => expresion invalida")
                    return
            self._define_symbol(statement.name, "variable", inferred_type)
            self.results.append(f"[{index}] var {statement.name} => tipo {inferred_type}")
            return

        if isinstance(statement, AssignmentNode):
            symbol = self._resolve_symbol(statement.name)
            if symbol is None:
                if self._was_defined_in_closed_scope(statement.name):
                    self._error(
                        "Errores de ambito",
                        f"La variable '{statement.name}' esta fuera de su ambito valido",
                    )
                else:
                    self._error(
                        "Variables no declaradas",
                        f"La variable '{statement.name}' no fue declarada en un ambito accesible",
                    )
                self.results.append(f"[{index}] {statement.name} = <no declarada>")
                return

            expression_type = self._infer_type(statement.expression)
            if expression_type == "unknown":
                self.results.append(f"[{index}] {statement.name} = <expresion invalida>")
                return

            if symbol.type_name != "unknown" and not self._compatible_types(symbol.type_name, expression_type):
                self._error(
                    "Errores de tipos",
                    f"No se puede asignar '{expression_type}' a '{statement.name}' que espera '{symbol.type_name}'",
                )
            else:
                symbol.type_name = expression_type
            self.results.append(f"[{index}] {statement.name} = tipo {expression_type}")
            return

        if isinstance(statement, ExpressionStatementNode):
            expression_type = self._infer_type(statement.expression)
            self.results.append(f"[{index}] expresion => tipo {expression_type}")
            return

        self.results.append(f"[{index}] sentencia no reconocida")

    def _infer_type(self, node: object) -> str:
        if isinstance(node, NumberNode):
            return "float" if "." in node.value else "int"

        if isinstance(node, StringNode):
            return "string"

        if isinstance(node, IdentifierNode):
            symbol = self._resolve_symbol(node.name)
            if symbol is None:
                if self._was_defined_in_closed_scope(node.name):
                    self._error(
                        "Errores de ambito",
                        f"La variable '{node.name}' esta fuera de su ambito valido",
                    )
                else:
                    self._error(
                        "Variables no declaradas",
                        f"La variable '{node.name}' no fue declarada en un ambito accesible",
                    )
                return "unknown"
            return symbol.type_name

        if isinstance(node, CallNode):
            return self._infer_call(node)

        if isinstance(node, BinaryOpNode):
            left_type = self._infer_type(node.left)
            right_type = self._infer_type(node.right)
            return self._infer_binary(node.operator, left_type, right_type, node.right)

        return "unknown"

    def _infer_binary(self, operator: str, left_type: str, right_type: str, right_node: object) -> str:
        if left_type == "unknown" or right_type == "unknown":
            return "unknown"

        if operator == "+":
            if left_type == "string" and right_type == "string":
                return "string"
            if self._is_number_type(left_type) and self._is_number_type(right_type):
                return self._numeric_result_type(left_type, right_type)
            self._error(
                "Operaciones no validas",
                f"No se puede sumar '{left_type}' con '{right_type}'",
            )
            return "unknown"

        if operator in {"-", "*", "/"}:
            if not self._is_number_type(left_type) or not self._is_number_type(right_type):
                self._error(
                    "Operaciones no validas",
                    f"No se puede aplicar '{operator}' entre '{left_type}' y '{right_type}'",
                )
                return "unknown"
            if operator == "/":
                if self._is_zero(right_node):
                    self._error("Errores de tipos", "Division entre cero")
                return "float"
            return self._numeric_result_type(left_type, right_type)

        self._error("Operaciones no validas", f"Operador '{operator}' no permitido")
        return "unknown"

    def _infer_call(self, node: CallNode) -> str:
        signature = self.functions.get(node.name)
        if signature is None:
            self._error(
                "Incompatibilidades en funciones",
                f"La funcion '{node.name}' no esta declarada",
            )
            return "unknown"

        if len(node.arguments) != len(signature.parameter_types):
            self._error(
                "Incompatibilidades en funciones",
                f"La funcion '{node.name}' esperaba {len(signature.parameter_types)} argumentos y recibio {len(node.arguments)}",
            )
            return "unknown"

        for position, (argument, expected_type) in enumerate(zip(node.arguments, signature.parameter_types), start=1):
            argument_type = self._infer_type(argument)
            if argument_type == "unknown":
                continue
            if expected_type != "any" and not self._compatible_types(expected_type, argument_type):
                self._error(
                    "Incompatibilidades en funciones",
                    f"El argumento {position} de '{node.name}' debe ser '{expected_type}' y se recibio '{argument_type}'",
                )

        return signature.return_type

    def _compatible_types(self, expected: str, actual: str) -> bool:
        if expected == actual:
            return True
        if expected == "number":
            return actual in {"int", "float"}
        if expected == "float":
            return actual == "float"
        if expected == "int":
            return actual == "int"
        if expected == "string":
            return actual == "string"
        return expected == "any"

    def _numeric_result_type(self, left_type: str, right_type: str) -> str:
        if left_type == "float" or right_type == "float":
            return "float"
        return "int"

    def _is_number_type(self, type_name: str) -> bool:
        return type_name in {"int", "float", "number"}

    def _is_zero(self, node: object) -> bool:
        if isinstance(node, NumberNode):
            try:
                return float(node.value) == 0.0
            except ValueError:
                return False
        return False

    def _enter_scope(self) -> None:
        self.scopes.append({})

    def _leave_scope(self) -> None:
        if len(self.scopes) > 1:
            scope = self.scopes.pop()
            self.closed_scopes.append(scope)

    def _current_scope_contains(self, name: str) -> bool:
        return name in self.scopes[-1]

    def _define_symbol(self, name: str, kind: str, type_name: str) -> None:
        symbol = Symbol(name=name, kind=kind, type_name=type_name, scope_level=len(self.scopes) - 1)
        self.scopes[-1][name] = symbol
        self.all_symbols.append(symbol)

    def _resolve_symbol(self, name: str) -> Symbol | None:
        for scope in reversed(self.scopes):
            symbol = scope.get(name)
            if symbol is not None:
                return symbol
        return None

    def _was_defined_in_closed_scope(self, name: str) -> bool:
        for scope in self.closed_scopes:
            if name in scope:
                return True
        return False

    def _error(self, category: str, message: str) -> None:
        self.errors.append(SemanticError(category, message))


def format_tokens(tokens: list[Token]) -> str:
    lines = ["Componentes de la expresion:"]
    for token in tokens:
        if token.kind == "EOF":
            continue
        lines.append(f"- {token.kind}: {token.value}")
    return "\n".join(lines)


def format_errors(errors: list[SemanticError]) -> str:
    if not errors:
        return "Errores detectados por el analizador semántico:\n- ninguno"

    grouped: dict[str, list[str]] = {
        "Errores de tipos": [],
        "Declaraciones multiples": [],
        "Variables no declaradas": [],
        "Errores de ambito": [],
        "Incompatibilidades en funciones": [],
        "Operaciones no validas": [],
    }
    for error in errors:
        grouped.setdefault(error.category, []).append(error.message)

    lines = ["Errores detectados por el analizador semantico:"]
    for category, messages in grouped.items():
        if messages:
            lines.append(f"{category}:")
            lines.extend(f"- {message}" for message in messages)
    return "\n".join(lines)


def format_symbol_table(analyzer: SemanticAnalyzer) -> str:
    lines = ["Tabla de simbolos:"]
    if not analyzer.all_symbols:
        lines.append("- vacia")
        return "\n".join(lines)

    for symbol in analyzer.all_symbols:
        lines.append(f"- {symbol.name}: {symbol.kind}, tipo={symbol.type_name}, ambito={symbol.scope_level}")
    return "\n".join(lines)


def format_output(source: str) -> str:
    lexer = Lexer(source)
    tokens = lexer.tokenize()
    parser = Parser(tokens)
    program = parser.parse()
    analyzer = SemanticAnalyzer()
    analyzer.analyze(program)

    lines = [format_tokens(tokens), "", "Analisis semantico:"]
    lines.extend(analyzer.results or ["No se encontraron expresiones."])
    lines.append("")
    lines.append(format_errors(analyzer.errors))
    lines.append("")
    lines.append(format_symbol_table(analyzer))
    return "\n".join(lines)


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
        print(format_output(source))
        return 0
    except Exception as exc:
        print(f"Error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
