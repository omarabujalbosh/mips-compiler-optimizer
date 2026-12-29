from ast_nodes import ArrayAccess, Program

from ast_nodes import Const, Var, Add, Sub, Mul, Neg, Compare, Ternary, VarDecl, Assign


class CodeGenerator:
    def __init__(self, tree: Program) -> None:
        self.tree: Program = tree
        self.data_section: list[str] = []
        self.text_section: list[str] = []
        self.temp_available: list[str] = [f"$t{i}" for i in reversed(range(10))]
        self.label_counter: int = 0
        self.active_temps: set[str] = set()

    def emit_text(self, instruction: str) -> None:
        self.text_section.append(instruction)

    def emit_data(self, declaration: str) -> None:
        self.data_section.append(declaration)

    def new_label(self) -> str:
        label: str = f"L{self.label_counter}"
        self.label_counter += 1
        return label

    def new_temp(self) -> str:
        if not self.temp_available:
            raise RuntimeError("No temporary registers available")

        register: str = self.temp_available.pop()
        self.active_temps.add(register)
        return register

    def free_temp(self, register: str) -> None:
        if register not in self.active_temps:
            raise RuntimeError(f"Register {register} is not active")

        self.active_temps.remove(register)
        self.temp_available.append(register)

    def generate(self) -> str:
        data: list[str] = [".data"] + self.data_section
        text: list[str] = [".text", ".globl main", "main:"] + self.text_section
        return "\n".join(data + [""] + text)

    def generate_expression(self, node):
        if isinstance(node, Const):
            return self.generate_const(node)

        elif isinstance(node, Var):
            return self.generate_var(node)

        elif isinstance(node, Add):
            return self.generate_add(node)

        elif isinstance(node, Sub):
            return self.generate_sub(node)

        elif isinstance(node, Mul):
            return self.generate_mul(node)

        elif isinstance(node, Neg):
            return self.generate_neg(node)

        elif isinstance(node, Compare):
            return self.generate_compare(node)

        elif isinstance(node, Ternary):
            return self.generate_ternary(node)

        raise TypeError(f"Unsupported expression: {type(node).__name__}")

    # ==================== Yanal's Work ====================

    def generate_const(self, node: Const) -> str:
        register: str = self.new_temp()
        self.emit_text(f"li {register}, {node.value}")
        return register

    def generate_var(self, node: Var) -> str:
        register: str = self.new_temp()
        self.emit_text(f"lw {register}, {node.name}")
        return register

    def generate_add(self, node: Add):
        left = self.generate_expression(node.left)
        right = self.generate_expression(node.right)
        register: str = self.new_temp()
        self.emit_text(f"add {register}, {left}, {right}")
        self.free_temp(left)
        self.free_temp(right)
        return register

    def generate_sub(self, node: Sub):
        left = self.generate_expression(node.left)
        right = self.generate_expression(node.right)
        register: str = self.new_temp()
        self.emit_text(f"sub {register}, {left}, {right}")
        self.free_temp(left)
        self.free_temp(right)
        return register

    def generate_mul(self, node: Mul):
        left = self.generate_expression(node.left)
        right = self.generate_expression(node.right)
        register: str = self.new_temp()
        self.emit_text(f"mul {register}, {left}, {right}")
        self.free_temp(left)
        self.free_temp(right)
        return register

    def generate_neg(self, node: Neg):
        operand = self.generate_expression(node.operand)
        register: str = self.new_temp()
        self.emit_text(f"neg {register}, {operand}")
        self.free_temp(operand)
        return register

    def generate_compare(self, node: Compare):
        left = self.generate_expression(node.left)
        right = self.generate_expression(node.right)
        register: str = self.new_temp()
        if node.op == "<":
            self.emit_text(f"slt {register}, {left}, {right}")

        elif node.op == ">":
            self.emit_text(f"slt {register}, {right}, {left}")

        elif node.op == "<=":
            self.emit_text(f"slt {register}, {right}, {left}")
            self.emit_text(f"xori {register}, {register}, 1")

        elif node.op == ">=":
            self.emit_text(f"slt {register}, {left}, {right}")
            self.emit_text(f"xori {register}, {register}, 1")

        elif node.op == "==":
            self.emit_text(f"seq {register}, {left}, {right}")

        elif node.op == "!=":
            self.emit_text(f"sne {register}, {left}, {right}")

        else:
            raise ValueError(f"Unsupported comparison operator: {node.op}")

        self.free_temp(left)
        self.free_temp(right)
        return register

    def generate_ternary(self, node: Ternary):
        condition = self.generate_expression(node.condition)
        else_label: str = self.new_label()
        end_label: str = self.new_label()
        register = self.new_temp()
        self.emit_text(f"beq {condition}, $zero, {else_label}")
        then_value = self.generate_expression(node.then_value)
        self.emit_text(f"move {register}, {then_value}")
        self.free_temp(then_value)
        self.emit_text(f"j    {end_label}")
        self.emit_text(f"{else_label}:")
        else_value = self.generate_expression(node.else_value)
        self.emit_text(f"move {register}, {else_value}")
        self.free_temp(else_value)
        self.emit_text(f"{end_label}:")
        self.free_temp(condition)
        return register

    def generate_var_decl(self, node: VarDecl):
        name: str = node.name
        self.emit_data(f"{name}: .word 0")
        if node.value is not None:
            register = self.generate_expression(node.value)
            self.emit_text(f"sw {register}, {name}")
            self.free_temp(register)

    def generate_assign(self, node: Assign):
        register = self.generate_expression(node.value)
        if isinstance(node.target, Var):
            self.emit_text(f"sw {register}, {node.target.name}")
        elif isinstance(node.target, ArrayAccess):
            self.generate_array_assign(node.target, register)
        else:
            self.free_temp(register)
            raise TypeError(
                f"Unsupported assignment target: {type(node.target).__name__}"
            )

        self.free_temp(register)

    # ==================== Saif's Work ====================

    # Arrays
    def generate_array_decl(self, node):
        pass

    def generate_array_access(self, node):
        pass

    def generate_array_assign(self, node: ArrayAccess, register: str):
        pass

    # Control Flow
    def generate_if(self, node):
        pass

    def generate_while(self, node):
        pass

    def generate_for(self, node):
        pass

    # Output
    def generate_print(self, node):
        pass

    # Functions
    def generate_function(self, node):
        pass

    def generate_call(self, node):
        pass

    def generate_return(self, node):
        pass
