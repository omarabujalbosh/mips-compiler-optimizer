from typing import List, Set
from parser.ast_nodes import (
    Program, VarDecl, Assign, Print, If, While, BinOp, Number, Var, Node
)

class MIPSCodeGen:
    def __init__(self):
        self.lines: List[str] = []
        self.vars: Set[str] = set()
        self.label_count = 0

    def new_label(self, prefix: str = "L") -> str:
        self.label_count += 1
        return f"{prefix}_{self.label_count}"

    def emit(self, instr: str):
        self.lines.append(instr)

    def collect_vars(self, node: Node):
        if isinstance(node, Program):
            for s in node.statements: self.collect_vars(s)
        elif isinstance(node, (VarDecl, Assign)):
            self.vars.add(node.name)
            self.collect_vars(node.expr)
        elif isinstance(node, Print):
            self.collect_vars(node.expr)
        elif isinstance(node, If):
            self.collect_vars(node.cond)
            for s in node.then_body: self.collect_vars(s)
            if node.else_body:
                for s in node.else_body: self.collect_vars(s)
        elif isinstance(node, While):
            self.collect_vars(node.cond)
            for s in node.body: self.collect_vars(s)
        elif isinstance(node, BinOp):
            self.collect_vars(node.left)
            self.collect_vars(node.right)

    def gen_expr(self, node: Node):
        if isinstance(node, Number):
            self.emit(f"    li $t0, {node.value}")
        elif isinstance(node, Var):
            self.emit(f"    lw $t0, var_{node.name}")
        elif isinstance(node, BinOp):
            self.gen_expr(node.left)
            self.emit("    addi $sp, $sp, -4")
            self.emit("    sw $t0, 0($sp)")
            self.gen_expr(node.right)
            self.emit("    lw $t1, 0($sp)")
            self.emit("    addi $sp, $sp, 4")
            op = node.op
            if op == "+":   self.emit("    add $t0, $t1, $t0")
            elif op == "-": self.emit("    sub $t0, $t1, $t0")
            elif op == "*": self.emit("    mul $t0, $t1, $t0")
            elif op == "/":
                self.emit("    div $t1, $t0")
                self.emit("    mflo $t0")
            elif op == "==": self.emit("    seq $t0, $t1, $t0")
            elif op == "!=": self.emit("    sne $t0, $t1, $t0")
            elif op == "<":  self.emit("    slt $t0, $t1, $t0")
            elif op == "<=": self.emit("    sle $t0, $t1, $t0")
            elif op == ">":  self.emit("    sgt $t0, $t1, $t0")
            elif op == ">=": self.emit("    sge $t0, $t1, $t0")

    def gen_stmt(self, node: Node):
        if isinstance(node, (VarDecl, Assign)):
            self.gen_expr(node.expr)
            self.emit(f"    sw $t0, var_{node.name}")
        elif isinstance(node, Print):
            self.gen_expr(node.expr)
            self.emit("    move $a0, $t0")
            self.emit("    li $v0, 1")
            self.emit("    syscall")
            self.emit("    la $a0, nl")
            self.emit("    li $v0, 4")
            self.emit("    syscall")
        elif isinstance(node, If):
            else_lbl = self.new_label("else")
            end_lbl = self.new_label("endif")
            self.gen_expr(node.cond)
            self.emit(f"    beq $t0, $zero, {else_lbl}")
            for s in node.then_body: self.gen_stmt(s)
            self.emit(f"    j {end_lbl}")
            self.emit(f"{else_lbl}:")
            if node.else_body:
                for s in node.else_body: self.gen_stmt(s)
            self.emit(f"{end_lbl}:")
        elif isinstance(node, While):
            start_lbl = self.new_label("while_start")
            end_lbl = self.new_label("while_end")
            self.emit(f"{start_lbl}:")
            self.gen_expr(node.cond)
            self.emit(f"    beq $t0, $zero, {end_lbl}")
            for s in node.body: self.gen_stmt(s)
            self.emit(f"    j {start_lbl}")
            self.emit(f"{end_lbl}:")

    def generate(self, program: Program) -> str:
        self.collect_vars(program)
        out = [".data"]
        out.append('nl: .asciiz "\\n"')
        for v in sorted(self.vars):
            out.append(f"var_{v}: .word 0")
        out.append("")
        out.append(".text")
        out.append(".globl main")
        out.append("main:")
        for s in program.statements:
            self.gen_stmt(s)
        out.extend(self.lines)
        out.append("    li $v0, 10")
        out.append("    syscall")
        return "\n".join(out) + "\n"
