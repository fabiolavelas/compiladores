from __future__ import annotations

from dataclasses import dataclass
import tkinter as tk
from tkinter import messagebox
from tkinter import scrolledtext
from tkinter import ttk

from compiladores import formatear_reporte_lexico
from semantico.main import format_output as format_semantic_output
from sintactico.main import (
    AssignmentNode,
    BinaryOpNode,
    BlockNode,
    CallNode,
    ExpressionStatementNode,
    IdentifierNode,
    Lexer,
    NumberNode,
    Parser,
    ProgramNode,
    StringNode,
    VarDeclarationNode,
    format_ast,
    format_tokens,
)


APP_TITLE = "Compiladores - Analizador"
OPTIONS = {
    "Lexico": "lexico",
    "Sintactico": "sintactico",
    "Semantico": "semantico",
    "Arbol de recorrido": "arbol",
}


@dataclass
class TraversalNode:
    value: str
    left: TraversalNode | None = None
    right: TraversalNode | None = None


class CompilerModel:
    def __init__(self) -> None:
        self.last_tree: TraversalNode | None = None

    def analyze(self, mode: str, source: str) -> str:
        self.last_tree = None
        if mode == "lexico":
            return formatear_reporte_lexico(source)
        if mode == "sintactico":
            return self._run_syntactic(source)
        if mode == "arbol":
            return self._run_tree_traversal(source)
        return format_semantic_output(source)

    def _run_syntactic(self, source: str) -> str:
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        program = parser.parse()

        lines = [format_tokens(tokens), "", "Analisis sintactico:"]
        lines.extend(format_ast(program))
        lines.append("")
        lines.append("El analisis sintactico fue correcto.")
        return "\n".join(lines)

    def _run_tree_traversal(self, source: str) -> str:
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        program = parser.parse()

        expr = self._pick_expression(program)
        tree = self._to_traversal_tree(expr)
        if tree is None:
            raise ValueError("No se pudo construir un arbol de recorrido con la entrada.")

        self.last_tree = tree

        preorder_values = self._preorder(tree)
        inorder_values = self._inorder(tree)
        postorder_values = self._postorder(tree)

        lines = [
            format_tokens(tokens),
            "",
            "Arbol de recorrido (expresion):",
            f"Raiz: {tree.value}",
            "",
            "Recorridos:",
            f"- Preorden: {' '.join(preorder_values)}",
            f"- Inorden: {' '.join(inorder_values)}",
            f"- Postorden: {' '.join(postorder_values)}",
            "",
            "Se abrio una ventana con la visualizacion del arbol.",
        ]
        return "\n".join(lines)

    def _pick_expression(self, node: object) -> object:
        if isinstance(node, ProgramNode):
            if not node.statements:
                raise ValueError("No hay sentencias para generar el arbol.")
            return self._pick_expression(node.statements[-1])

        if isinstance(node, BlockNode):
            if not node.statements:
                raise ValueError("El bloque esta vacio; no hay expresion para el arbol.")
            return self._pick_expression(node.statements[-1])

        if isinstance(node, ExpressionStatementNode):
            return node.expression

        if isinstance(node, VarDeclarationNode):
            if node.expression is None:
                return IdentifierNode(node.name)
            return BinaryOpNode(IdentifierNode(node.name), "=", node.expression)

        if isinstance(node, AssignmentNode):
            return BinaryOpNode(IdentifierNode(node.name), "=", node.expression)

        return node

    def _to_traversal_tree(self, node: object) -> TraversalNode | None:
        if isinstance(node, BinaryOpNode):
            return TraversalNode(
                value=node.operator,
                left=self._to_traversal_tree(node.left),
                right=self._to_traversal_tree(node.right),
            )

        if isinstance(node, NumberNode):
            return TraversalNode(node.value)

        if isinstance(node, StringNode):
            return TraversalNode(f'"{node.value}"')

        if isinstance(node, IdentifierNode):
            return TraversalNode(node.name)

        if isinstance(node, CallNode):
            root = TraversalNode(node.name + "()")
            if not node.arguments:
                return root
            args_root: TraversalNode | None = None
            current: TraversalNode | None = None
            for argument in node.arguments:
                arg_node = self._to_traversal_tree(argument)
                if arg_node is None:
                    continue
                if args_root is None:
                    args_root = arg_node
                    current = args_root
                else:
                    comma = TraversalNode(",", left=current, right=arg_node)
                    current = comma
            root.left = current
            return root

        if isinstance(node, ExpressionStatementNode):
            return self._to_traversal_tree(node.expression)

        return None

    def _preorder(self, node: TraversalNode | None) -> list[str]:
        if node is None:
            return []
        return [node.value, *self._preorder(node.left), *self._preorder(node.right)]

    def _inorder(self, node: TraversalNode | None) -> list[str]:
        if node is None:
            return []
        return [*self._inorder(node.left), node.value, *self._inorder(node.right)]

    def _postorder(self, node: TraversalNode | None) -> list[str]:
        if node is None:
            return []
        return [*self._postorder(node.left), *self._postorder(node.right), node.value]


class RoundedButton(tk.Canvas):
    def __init__(
        self,
        master: tk.Misc,
        text: str,
        bg_color: str,
        fg_color: str,
        hover_color: str,
        width: int = 108,
        height: int = 36,
        radius: int = 14,
    ) -> None:
        super().__init__(
            master,
            width=width,
            height=height,
            bg=master.cget("bg"),
            highlightthickness=0,
            bd=0,
            relief="flat",
        )
        self._text = text
        self._bg_color = bg_color
        self._fg_color = fg_color
        self._hover_color = hover_color
        self._width = width
        self._height = height
        self._radius = radius
        self._command: object = None
        self._enabled = True

        self._shape_id = self._draw_rounded_rect(1, 1, width - 1, height - 1, radius, bg_color)
        self._text_id = self.create_text(
            width // 2,
            height // 2,
            text=text,
            fill=fg_color,
            font=("Segoe UI", 10, "bold"),
        )

        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)
        self.tag_bind(self._shape_id, "<Enter>", self._on_enter)
        self.tag_bind(self._shape_id, "<Leave>", self._on_leave)
        self.tag_bind(self._shape_id, "<Button-1>", self._on_click)
        self.tag_bind(self._text_id, "<Enter>", self._on_enter)
        self.tag_bind(self._text_id, "<Leave>", self._on_leave)
        self.tag_bind(self._text_id, "<Button-1>", self._on_click)

    def _draw_rounded_rect(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        radius: int,
        color: str,
    ) -> int:
        points = [
            x1 + radius,
            y1,
            x2 - radius,
            y1,
            x2,
            y1,
            x2,
            y1 + radius,
            x2,
            y2 - radius,
            x2,
            y2,
            x2 - radius,
            y2,
            x1 + radius,
            y2,
            x1,
            y2,
            x1,
            y2 - radius,
            x1,
            y1 + radius,
            x1,
            y1,
        ]
        return self.create_polygon(points, smooth=True, fill=color, outline="")

    def configure(self, cnf: object = None, **kw: object) -> object:
        if "command" in kw:
            self._command = kw.pop("command")
        if "state" in kw:
            state = kw.pop("state")
            self._enabled = state != "disabled"
            text_color = self._fg_color if self._enabled else "#8ca2b8"
            self.itemconfig(self._text_id, fill=text_color)
            fill_color = self._bg_color if self._enabled else "#d7e2ee"
            self.itemconfig(self._shape_id, fill=fill_color)
        return super().configure(cnf, **kw)

    config = configure

    def _on_enter(self, _: tk.Event[tk.Misc]) -> None:
        if self._enabled:
            self.itemconfig(self._shape_id, fill=self._hover_color)

    def _on_leave(self, _: tk.Event[tk.Misc]) -> None:
        if self._enabled:
            self.itemconfig(self._shape_id, fill=self._bg_color)

    def _on_click(self, _: tk.Event[tk.Misc]) -> None:
        if self._enabled and callable(self._command):
            self._command()


class CompilerView:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("1000x700")
        self.root.minsize(820, 560)
        self.root.configure(bg="#edf3f9")
        self.style = ttk.Style(self.root)
        self._configure_styles()

        self.mode_var = tk.StringVar(value="Lexico")
        self._build_ui()

    def _configure_styles(self) -> None:
        self.style.theme_use("clam")
        self.style.configure(
            "Primary.TButton",
            font=("Segoe UI", 10, "bold"),
            padding=(16, 6),
            foreground="#ffffff",
            background="#0b6e4f",
            borderwidth=0,
        )
        self.style.map("Primary.TButton", background=[("active", "#0f8a63")])

        self.style.configure(
            "Secondary.TButton",
            font=("Segoe UI", 10),
            padding=(16, 6),
            foreground="#2c537a",
            background="#cfe0f2",
            borderwidth=0,
        )
        self.style.map("Secondary.TButton", background=[("active", "#bdd4ea")])

        self.style.configure(
            "Mode.TCombobox",
            padding=4,
            fieldbackground="#ffffff",
            background="#ffffff",
            foreground="#2c537a",
            bordercolor="#9eb8d3",
            lightcolor="#9eb8d3",
            darkcolor="#9eb8d3",
            arrowsize=14,
        )

    def _build_ui(self) -> None:
        header = tk.Frame(self.root, bg="#3f6f9f", padx=16, pady=14)
        header.pack(fill="x")

        title = tk.Label(
            header,
            text="Compiladores",
            font=("Segoe UI", 16, "bold"),
            fg="#ffffff",
            bg="#3f6f9f",
        )
        title.pack(anchor="w")

        controls = tk.Frame(self.root, bg="#edf3f9", padx=16, pady=10)
        controls.pack(fill="x")

        tk.Label(
            controls,
            text="Etapa de analisis:",
            font=("Segoe UI", 10, "bold"),
            bg="#edf3f9",
            fg="#2e4a66",
        ).pack(side="left")

        self.mode_combo = ttk.Combobox(
            controls,
            textvariable=self.mode_var,
            values=list(OPTIONS.keys()),
            state="readonly",
            width=14,
            font=("Segoe UI", 10),
            style="Mode.TCombobox",
        )
        self.mode_combo.pack(side="left", padx=(10, 16))

        self.analyze_button = RoundedButton(
            controls,
            text="Analizar",
            bg_color="#0b6e4f",
            fg_color="#ffffff",
            hover_color="#0f8a63",
            width=108,
            height=36,
            radius=16,
        )
        self.analyze_button.pack(side="left")

        self.clear_button = RoundedButton(
            controls,
            text="Limpiar",
            bg_color="#cfe0f2",
            fg_color="#2c537a",
            hover_color="#bdd4ea",
            width=108,
            height=36,
            radius=16,
        )
        self.clear_button.pack(side="left", padx=(8, 0))

        body = tk.Frame(self.root, bg="#edf3f9", padx=16, pady=8)
        body.pack(fill="both", expand=True)

        input_label = tk.Label(
            body,
            text="Codigo fuente de entrada",
            font=("Segoe UI", 10, "bold"),
            bg="#edf3f9",
            fg="#2e4a66",
        )
        input_label.pack(anchor="w")

        self.input_text = scrolledtext.ScrolledText(
            body,
            wrap="word",
            height=10,
            font=("Consolas", 11),
            bg="#ffffff",
            fg="#2c537a",
            insertbackground="#2c537a",
            relief="solid",
            borderwidth=1,
        )
        self.input_text.pack(fill="x", pady=(6, 14))

        output_label = tk.Label(
            body,
            text="Resultado del analisis",
            font=("Segoe UI", 10, "bold"),
            bg="#edf3f9",
            fg="#2e4a66",
        )
        output_label.pack(anchor="w")

        self.output_text = scrolledtext.ScrolledText(
            body,
            wrap="word",
            font=("Consolas", 11),
            bg="#23364a",
            fg="#eef4fa",
            insertbackground="#eef4fa",
            relief="solid",
            borderwidth=1,
        )
        self.output_text.pack(fill="both", expand=True, pady=(6, 0))
        self.output_text.configure(state="disabled")

        self.input_text.insert(
            "1.0",
            "var a = 5; var b = a + 3; suma(a, b); { var c = \"hola\"; concat(c, \" mundo\"); }",
        )

    def bind_analyze(self, callback: object) -> None:
        self.analyze_button.configure(command=callback)

    def bind_clear(self, callback: object) -> None:
        self.clear_button.configure(command=callback)

    def get_source(self) -> str:
        return self.input_text.get("1.0", "end").strip()

    def get_mode(self) -> str:
        return OPTIONS[self.mode_var.get()]

    def set_output(self, content: str) -> None:
        self.output_text.configure(state="normal")
        self.output_text.delete("1.0", "end")
        self.output_text.insert("1.0", content)
        self.output_text.configure(state="disabled")

    def clear_fields(self) -> None:
        self.input_text.delete("1.0", "end")
        self.set_output("")

    def show_empty_input_warning(self) -> None:
        messagebox.showwarning("Entrada vacia", "Ingresa una expresion o bloque para analizar.")

    def show_tree_window(self, root_node: TraversalNode) -> None:
        tree_win = tk.Toplevel(self.root)
        tree_win.title("Arbol de recorrido")
        tree_win.geometry("980x640")
        tree_win.configure(bg="#0b0f14")

        title = tk.Label(
            tree_win,
            text="Arbol de recorrido de la expresion",
            font=("Segoe UI", 14, "bold"),
            bg="#0b0f14",
            fg="#dbeafe",
        )
        title.pack(anchor="w", padx=14, pady=(12, 8))

        canvas = tk.Canvas(
            tree_win,
            bg="#0b0f14",
            highlightthickness=1,
            highlightbackground="#274060",
            width=940,
            height=560,
        )
        canvas.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        unit = 56
        level_height = 84
        margin_x = 36
        margin_y = 44

        total_units = self._measure_units(root_node)
        total_width = max(940, total_units * unit + margin_x * 2)
        total_height = max(560, (self._tree_depth(root_node) + 1) * level_height + margin_y * 2)
        canvas.configure(scrollregion=(0, 0, total_width, total_height))

        self._draw_tree(
            canvas,
            root_node,
            x=total_width // 2,
            y=margin_y,
            spread=max(70, total_width // 4),
            level_height=level_height,
        )

    def _measure_units(self, node: TraversalNode | None) -> int:
        if node is None:
            return 0
        left = self._measure_units(node.left)
        right = self._measure_units(node.right)
        if left == 0 and right == 0:
            return 1
        return left + right

    def _tree_depth(self, node: TraversalNode | None) -> int:
        if node is None:
            return 0
        return 1 + max(self._tree_depth(node.left), self._tree_depth(node.right))

    def _draw_tree(
        self,
        canvas: tk.Canvas,
        node: TraversalNode | None,
        x: int,
        y: int,
        spread: int,
        level_height: int,
    ) -> None:
        if node is None:
            return

        radius = 22
        if node.left is not None:
            child_x = x - spread
            child_y = y + level_height
            canvas.create_line(x, y + radius, child_x, child_y - radius, fill="#93c5fd", width=2)
            self._draw_tree(
                canvas,
                node.left,
                child_x,
                child_y,
                max(42, spread // 2),
                level_height,
            )

        if node.right is not None:
            child_x = x + spread
            child_y = y + level_height
            canvas.create_line(x, y + radius, child_x, child_y - radius, fill="#93c5fd", width=2)
            self._draw_tree(
                canvas,
                node.right,
                child_x,
                child_y,
                max(42, spread // 2),
                level_height,
            )

        canvas.create_oval(
            x - radius,
            y - radius,
            x + radius,
            y + radius,
            fill="#0f172a",
            outline="#60a5fa",
            width=2,
        )
        canvas.create_text(x, y, text=node.value, fill="#e2e8f0", font=("Segoe UI", 10, "bold"))


class CompilerController:
    def __init__(self, model: CompilerModel, view: CompilerView) -> None:
        self.model = model
        self.view = view
        self.view.bind_analyze(self.run_analysis)
        self.view.bind_clear(self.clear_fields)

    def run_analysis(self) -> None:
        source = self.view.get_source()
        if not source:
            self.view.show_empty_input_warning()
            return

        mode = self.view.get_mode()
        try:
            report = self.model.analyze(mode, source)
            self.view.set_output(report)
            if mode == "arbol" and self.model.last_tree is not None:
                self.view.show_tree_window(self.model.last_tree)
        except Exception as exc:
            self.view.set_output(f"Error: {exc}")

    def clear_fields(self) -> None:
        self.view.clear_fields()


def main() -> None:
    root = tk.Tk()
    model = CompilerModel()
    view = CompilerView(root)
    CompilerController(model, view)
    root.mainloop()


if __name__ == "__main__":
    main()
