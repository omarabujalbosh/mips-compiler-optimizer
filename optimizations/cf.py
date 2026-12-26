from parser.ast_nodes import (
    Program, VarDecl, Assign, Print, If, While, BinOp, Number, Node
)

def fold_constants(node: Node) -> Node:
    if isinstance(node, Program):
        return Program([fold_constants(s) for s in node.statements])
    if isinstance(node, VarDecl):
        return VarDecl(node.name, fold_constants(node.expr))
    if isinstance(node, Assign):
        return Assign(node.name, fold_constants(node.expr))
    if isinstance(node, Print):
        return Print(fold_constants(node.expr))
    if isinstance(node, If):
        else_b = [fold_constants(s) for s in node.else_body] if node.else_body else None
        return If(fold_constants(node.cond), [fold_constants(s) for s in node.then_body], else_b)
    if isinstance(node, While):
        return While(fold_constants(node.cond), [fold_constants(s) for s in node.body])
    if isinstance(node, BinOp):
        left = fold_constants(node.left)
        right = fold_constants(node.right)
        if isinstance(left, Number) and isinstance(right, Number):
            a, b = left.value, right.value
            if node.op == "+": return Number(a + b)
            if node.op == "-": return Number(a - b)
            if node.op == "*": return Number(a * b)
            if node.op == "/" and b != 0: return Number(a // b)
            if node.op == "==": return Number(int(a == b))
            if node.op == "!=": return Number(int(a != b))
            if node.op == "<":  return Number(int(a < b))
            if node.op == "<=": return Number(int(a <= b))
            if node.op == ">":  return Number(int(a > b))
            if node.op == ">=": return Number(int(a >= b))
        return BinOp(node.op, left, right)
    return node
