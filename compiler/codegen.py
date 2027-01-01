from optimizations.isel import select_immediate, optimize_array_addressing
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
)


class CodeGenerator:
    def __init__(self, tree: Program, optimizations: set[str]) -> None:
        self.tree: Program = tree
        self.optimizations: set[str] = optimizations
        self.data_section: list[str] = []
        self.text_section: list[str] = []
        self.temp_available: list[str] = [f"$t{i}" for i in reversed(range(10))]
        self.label_counter: int = 0
        self.active_temps: set[str] = set()
        self.current_function: str | None = None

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
        if self.tree.functions:
            self.emit_text("j main")
            for fn in self.tree.functions:
                self.generate_function(fn)

        self.emit_text("main:")
        for stmt in getattr(self.tree, "statements", []):
            self.generate_statement(stmt)

        self.emit_text("li $v0, 10")
        self.emit_text("syscall")

        data: list[str] = [".data"] + self.data_section
        text: list[str] = [".text", ".globl main"] + self.text_section
        return "\n".join(data + [""] + text)

    def generate_statement(self, node) -> None:
        if isinstance(node, Block):
            for s in node.statements:
                self.generate_statement(s)
        elif isinstance(node, VarDecl):
            self.generate_var_decl(node)
        elif isinstance(node, ArrayDecl):
            self.generate_array_decl(node)
        elif isinstance(node, Assign):
            self.generate_assign(node)
        elif isinstance(node, Print):
            self.generate_print(node)
        elif isinstance(node, If):
            self.generate_if(node)
        elif isinstance(node, While):
            self.generate_while(node)
        elif isinstance(node, For):
            self.generate_for(node)
        elif isinstance(node, Return):
            self.generate_return(node)
        else:
            raise TypeError(f"Unsupported statement: {type(node).__name__}")

    def generate_expression(self, node):
        if isinstance(node, Const):
            return self.generate_const(node)

        elif isinstance(node, Var):
            return self.generate_var(node)

        elif isinstance(node, ArrayAccess):
            return self.generate_array_access(node)

        elif isinstance(node, Call):
            return self.generate_call(node)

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
        register: str = self.new_temp()
        if (
            isinstance(node.left, Const)
            and not isinstance(node.right, Const)
            and "isel" in self.optimizations
        ):
            source = self.generate_expression(node.right)
            result = select_immediate("add", register, source, node.left.value)
            if result is not None:
                self.emit_text(result)
                self.free_temp(source)
                return register
            self.free_temp(source)
        elif (
            isinstance(node.right, Const)
            and not isinstance(node.left, Const)
            and "isel" in self.optimizations
        ):
            source = self.generate_expression(node.left)
            result = select_immediate("add", register, source, node.right.value)
            if result is not None:
                self.emit_text(result)
                self.free_temp(source)
                return register
            self.free_temp(source)
        left = self.generate_expression(node.left)
        right = self.generate_expression(node.right)
        self.emit_text(f"add {register}, {left}, {right}")
        self.free_temp(left)
        self.free_temp(right)
        return register

    def generate_sub(self, node: Sub):
        register: str = self.new_temp()
        if (
            isinstance(node.right, Const)
            and not isinstance(node.left, Const)
            and "isel" in self.optimizations
        ):
            source = self.generate_expression(node.left)
            result = select_immediate("sub", register, source, node.right.value)
            if result is not None:
                self.emit_text(result)
                self.free_temp(source)
                return register
            self.free_temp(source)
        left = self.generate_expression(node.left)
        right = self.generate_expression(node.right)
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
    def generate_array_decl(self, node: ArrayDecl) -> None:
        self.emit_data(f"{node.name}: .space {node.size * 4}")

    def generate_array_access(self, node: ArrayAccess) -> str:
        val_reg = self.new_temp()
        if isinstance(node.index, Const) and "isel" in self.optimizations:
            index = optimize_array_addressing(node.index.value)
            if index is not None:
                addr_reg = self.new_temp()
                self.emit_text(f"la {addr_reg}, {node.name}")
                self.emit_text(f"lw {val_reg}, {index}({addr_reg})")
                self.free_temp(addr_reg)
                return val_reg
        idx_reg = self.generate_expression(node.index)
        offset_reg = self.new_temp()
        self.emit_text(f"sll {offset_reg}, {idx_reg}, 2")
        self.free_temp(idx_reg)

        addr_reg = self.new_temp()
        self.emit_text(f"la {addr_reg}, {node.name}")
        self.emit_text(f"add {addr_reg}, {addr_reg}, {offset_reg}")
        self.free_temp(offset_reg)

        self.emit_text(f"lw {val_reg}, 0({addr_reg})")
        self.free_temp(addr_reg)
        return val_reg

    def generate_array_assign(self, node: ArrayAccess, register: str) -> None:
        if isinstance(node.index, Const) and "isel" in self.optimizations:
            index = optimize_array_addressing(node.index.value)
            if index is not None:
                addr_reg = self.new_temp()
                self.emit_text(f"la {addr_reg}, {node.name}")
                self.emit_text(f"sw {register}, {index}({addr_reg})")
                self.free_temp(addr_reg)
                return
        idx_reg = self.generate_expression(node.index)
        offset_reg = self.new_temp()
        self.emit_text(f"sll {offset_reg}, {idx_reg}, 2")
        self.free_temp(idx_reg)

        addr_reg = self.new_temp()
        self.emit_text(f"la {addr_reg}, {node.name}")
        self.emit_text(f"add {addr_reg}, {addr_reg}, {offset_reg}")
        self.free_temp(offset_reg)

        self.emit_text(f"sw {register}, 0({addr_reg})")
        self.free_temp(addr_reg)

    # Control Flow
    def generate_if(self, node: If) -> None:
        cond_reg = self.generate_expression(node.condition)
        else_label = self.new_label()
        end_label = self.new_label()

        self.emit_text(f"beq {cond_reg}, $zero, {else_label}")
        self.free_temp(cond_reg)

        self.generate_statement(node.then_block)
        self.emit_text(f"j {end_label}")

        self.emit_text(f"{else_label}:")
        if node.else_branch is not None:
            self.generate_statement(node.else_branch)

        self.emit_text(f"{end_label}:")

    def generate_while(self, node: While) -> None:
        start_label = self.new_label()
        end_label = self.new_label()

        self.emit_text(f"{start_label}:")
        cond_reg = self.generate_expression(node.condition)
        self.emit_text(f"beq {cond_reg}, $zero, {end_label}")
        self.free_temp(cond_reg)

        self.generate_statement(node.body)
        self.emit_text(f"j {start_label}")
        self.emit_text(f"{end_label}:")

    def generate_for(self, node: For) -> None:
        start_label = self.new_label()
        end_label = self.new_label()

        self.generate_statement(node.init)
        self.emit_text(f"{start_label}:")

        cond_reg = self.generate_expression(node.condition)
        self.emit_text(f"beq {cond_reg}, $zero, {end_label}")
        self.free_temp(cond_reg)

        self.generate_statement(node.body)
        self.generate_statement(node.update)
        self.emit_text(f"j {start_label}")
        self.emit_text(f"{end_label}:")

    # Output
    def generate_print(self, node: Print) -> None:
        val_reg = self.generate_expression(node.value)
        self.emit_text(f"move $a0, {val_reg}")
        self.emit_text("li $v0, 1")
        self.emit_text("syscall")
        self.free_temp(val_reg)

        self.emit_text("li $a0, 10")
        self.emit_text("li $v0, 11")
        self.emit_text("syscall")

    # Functions
    def generate_function(self, node: Function) -> None:
        self.current_function = node.name
        self.emit_text(f"{node.name}:")
        self.emit_text("addi $sp, $sp, -4")
        self.emit_text("sw $ra, 0($sp)")

        self.generate_statement(node.body)

        self.emit_text(f"end_{node.name}:")
        self.emit_text("lw $ra, 0($sp)")
        self.emit_text("addi $sp, $sp, 4")
        self.emit_text("jr $ra")
        self.current_function = None

    def generate_call(self, node: Call) -> str:
        sorted_regs = sorted(self.active_temps)
        if sorted_regs:
            self.emit_text(f"addi $sp, $sp, -{len(sorted_regs) * 4}")
            for index, register in enumerate(sorted_regs):
                self.emit_text(f"sw {register}, {index * 4}($sp)")
        self.emit_text(f"jal {node.name}")
        res_reg = self.new_temp()
        self.emit_text(f"move {res_reg}, $v0")
        if sorted_regs:
            for index, register in enumerate(sorted_regs):
                self.emit_text(f"lw {register}, {index * 4}($sp)")
            self.emit_text(f"addi $sp, $sp, {len(sorted_regs) * 4}")
        return res_reg

    def generate_return(self, node: Return) -> None:
        val_reg = self.generate_expression(node.value)
        self.emit_text(f"move $v0, {val_reg}")
        self.free_temp(val_reg)
        if self.current_function is not None:
            self.emit_text(f"j end_{self.current_function}")
        else:
            self.emit_text("jr $ra")
