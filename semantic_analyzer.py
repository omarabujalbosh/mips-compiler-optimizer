from typing import Any

from ast_nodes import (
    Program,
    Function,
    Block,
    VarDecl,
    ArrayDecl,
    Assign,
    Print,
    If,
    While,
    For,
    Return,
    Const,
    Var,
    ArrayAccess,
    Call,
    Add,
    Sub,
    Mul,
    Neg,
    Compare,
    Ternary,
    Node,
)
from errors import SemanticError


class SymbolTable:
    def __init__(self) -> None:
        self.variables: dict[str, dict[str, Any]] = {}
        self.functions: dict[str, Function] = {}


class SemanticAnalyzer:
    def __init__(self, tree: Program) -> None:
        self.tree: Program = tree
        self.symbol_table: SymbolTable = SymbolTable()
        self.current_function: Function | None = None

    def error(self, message: str, node: Node) -> None:
        line = node.loc.row
        column = node.loc.column
        raise SemanticError(message, line, column)

    def analyze(self) -> None:
        self.visit(self.tree)

    def visit(self, node: Node) -> None:
        if isinstance(node, Program):
            self.visit_program(node)

        elif isinstance(node, Function):
            self.visit_function(node)

        elif isinstance(node, Block):
            self.visit_block(node)

        elif isinstance(node, VarDecl):
            self.visit_var_decl(node)

        elif isinstance(node, ArrayDecl):
            self.visit_array_decl(node)

        elif isinstance(node, Assign):
            self.visit_assign(node)

        elif isinstance(node, Print):
            self.visit_print(node)

        elif isinstance(node, If):
            self.visit_if(node)

        elif isinstance(node, While):
            self.visit_while(node)

        elif isinstance(node, For):
            self.visit_for(node)

        elif isinstance(node, Return):
            self.visit_return(node)

        elif isinstance(node, Const):
            self.visit_const(node)

        elif isinstance(node, Var):
            self.visit_var(node)

        elif isinstance(node, ArrayAccess):
            self.visit_array_access(node)

        elif isinstance(node, Call):
            self.visit_call(node)

        elif isinstance(node, Add):
            self.visit_add(node)

        elif isinstance(node, Sub):
            self.visit_sub(node)

        elif isinstance(node, Mul):
            self.visit_mul(node)

        elif isinstance(node, Neg):
            self.visit_neg(node)

        elif isinstance(node, Compare):
            self.visit_compare(node)

        elif isinstance(node, Ternary):
            self.visit_ternary(node)

        else:
            raise TypeError(f"Unknown AST node: {type(node).__name__}")

    def visit_program(self, node: Program) -> None:
        for fun in node.functions:
            if fun.name in self.symbol_table.functions:
                self.error(f"Function '{fun.name}' is already defined", fun)

            self.symbol_table.functions[fun.name] = fun

        for statement in node.statements:
            self.visit(statement)

        for fun in node.functions:
            self.visit(fun)

    def visit_function(self, node: Function) -> None:
        previous_scope = self.symbol_table.variables
        previous_function = self.current_function

        self.symbol_table.variables = {}
        self.current_function = node

        try:
            self.visit(node.body)
        finally:
            self.symbol_table.variables = previous_scope
            self.current_function = previous_function

    def visit_block(self, node: Block) -> None:
        for statement in node.statements:
            self.visit(statement)

    def visit_var_decl(self, node: VarDecl) -> None:
        if node.name in self.symbol_table.variables:
            self.error(f"Variable '{node.name}' is already defined", node)

        initialized = False

        if node.value is not None:
            self.visit(node.value)
            initialized = True

        self.symbol_table.variables[node.name] = {"initialized": initialized}

    def visit_array_decl(self, node: ArrayDecl) -> None:
        if node.name in self.symbol_table.variables:
            self.error(f"Array '{node.name}' is already defined", node)

        if node.size <= 0:
            self.error(f"Array '{node.name}' must have a positive size", node)

        self.symbol_table.variables[node.name] = {
            "is_array": True,
            "size": node.size,
            "initialized": False,
        }

    def visit_assign(self, node: Assign) -> None:
        if isinstance(node.target, Var):
            name: str = node.target.name
            if name not in self.symbol_table.variables:
                self.error(f"Variable '{name}' is not defined", node.target)
            symbol: dict[str, Any] = self.symbol_table.variables[name]
            if symbol.get("is_array", False):
                self.error(
                    f"Cannot assign a value directly to array '{name}'", node.target
                )
            self.visit(node.value)
            symbol["initialized"] = True
        elif isinstance(node.target, ArrayAccess):
            name: str = node.target.name
            if name not in self.symbol_table.variables:
                self.error(f"Array '{name}' is not defined", node.target)
            symbol: dict[str, Any] = self.symbol_table.variables[name]
            if not symbol.get("is_array", False):
                self.error(f"Variable '{name}' is not an array", node.target)
            self.visit(node.target.index)
            if isinstance(node.target.index, Const):
                index: int = node.target.index.value
                if index < 0 or index >= symbol["size"]:
                    self.error(
                        f"Array index {index} is out of bounds for '{name}'",
                        node.target,
                    )
            self.visit(node.value)
        else:
            self.error("Invalid assignment target", node)

    def visit_print(self, node: Print) -> None:
        self.visit(node.value)

    def visit_if(self, node: If) -> None:
        self.visit(node.condition)
        self.visit(node.then_block)
        if node.else_branch is not None:
            self.visit(node.else_branch)

    def visit_while(self, node: While) -> None:
        self.visit(node.condition)
        self.visit(node.body)

    def visit_for(self, node: For) -> None:
        self.visit(node.init)
        self.visit(node.condition)
        self.visit(node.body)
        self.visit(node.update)

    def visit_return(self, node: Return) -> None:
        self.visit(node.value)

    def visit_const(self, node: Const) -> None:
        pass

    def visit_var(self, node: Var) -> None:
        name: str = node.name
        if name not in self.symbol_table.variables:
            self.error(f"Variable '{name}' is not defined", node)
        symbol: dict[str, Any] = self.symbol_table.variables[name]
        if symbol.get("is_array", False):
            self.error(f"Array '{name}' must be accessed using an index", node)
        if not symbol["initialized"]:
            self.error(f"Variable '{name}' is not initialized", node)

    def visit_array_access(self, node: ArrayAccess) -> None:
        name: str = node.name
        if name not in self.symbol_table.variables:
            self.error(f"Array '{name}' is not defined", node)
        symbol: dict[str, Any] = self.symbol_table.variables[name]
        if not symbol.get("is_array", False):
            self.error(f"Variable '{name}' is not an array", node)
        self.visit(node.index)
        if isinstance(node.index, Const):
            index: int = node.index.value
            if index < 0 or index >= symbol["size"]:
                self.error(f"Array index {index} is out of bounds for '{name}'", node)

    def visit_call(self, node: Call) -> None:
        name: str = node.name
        if name not in self.symbol_table.functions:
            self.error(f"Function '{name}' is not defined", node)

    def visit_add(self, node: Add) -> None:
        self.visit(node.left)
        self.visit(node.right)

    def visit_sub(self, node: Sub) -> None:
        self.visit(node.left)
        self.visit(node.right)

    def visit_mul(self, node: Mul) -> None:
        self.visit(node.left)
        self.visit(node.right)

    def visit_neg(self, node: Neg) -> None:
        self.visit(node.operand)

    def visit_compare(self, node: Compare) -> None:
        self.visit(node.left)
        self.visit(node.right)

    def visit_ternary(self, node: Ternary) -> None:
        self.visit(node.condition)
        self.visit(node.then_value)
        self.visit(node.else_value)
