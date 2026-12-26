from typing import List
from lexer.lexer import Token
from parser.ast_nodes import (
    Program, VarDecl, Assign, Print, If, While, BinOp, Number, Var, Node
)

class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0

    def peek(self) -> Token:
        return self.tokens[self.pos]

    def match(self, tok_type: str) -> bool:
        if self.peek().type == tok_type:
            self.pos += 1
            return True
        return False

    def expect(self, tok_type: str) -> Token:
        tok = self.peek()
        if tok.type != tok_type:
            raise SyntaxError(f"Expected {tok_type} but got {tok.type} ({tok.value!r}) on line {tok.line}")
        self.pos += 1
        return tok

    def parse(self) -> Program:
        stmts = []
        while self.peek().type != "EOF":
            stmts.append(self.parse_stmt())
        return Program(stmts)

    def parse_block(self) -> List[Node]:
        self.expect("LBRACE")
        stmts = []
        while self.peek().type != "RBRACE":
            if self.peek().type == "EOF":
                raise SyntaxError("Unclosed '{'")
            stmts.append(self.parse_stmt())
        self.expect("RBRACE")
        return stmts

    def parse_stmt(self) -> Node:
        tok = self.peek()
        if tok.type == "INT":
            self.expect("INT")
            name = self.expect("IDENT").value
            self.expect("ASSIGN")
            expr = self.parse_expr()
            self.expect("SEMI")
            return VarDecl(name, expr)
        elif tok.type == "IDENT":
            name = self.expect("IDENT").value
            self.expect("ASSIGN")
            expr = self.parse_expr()
            self.expect("SEMI")
            return Assign(name, expr)
        elif tok.type == "PRINT":
            self.expect("PRINT")
            self.expect("LPAREN")
            expr = self.parse_expr()
            self.expect("RPAREN")
            self.expect("SEMI")
            return Print(expr)
        elif tok.type == "IF":
            self.expect("IF")
            self.expect("LPAREN")
            cond = self.parse_expr()
            self.expect("RPAREN")
            then_body = self.parse_block()
            else_body = None
            if self.match("ELSE"):
                else_body = self.parse_block()
            return If(cond, then_body, else_body)
        elif tok.type == "WHILE":
            self.expect("WHILE")
            self.expect("LPAREN")
            cond = self.parse_expr()
            self.expect("RPAREN")
            body = self.parse_block()
            return While(cond, body)
        else:
            raise SyntaxError(f"Unexpected token {tok.type} ({tok.value!r}) on line {tok.line}")

    def parse_expr(self) -> Node:
        return self.parse_comparison()

    def parse_comparison(self) -> Node:
        node = self.parse_additive()
        while self.peek().type in ("EQ", "NE", "LT", "LE", "GT", "GE"):
            op = self.tokens[self.pos].value
            self.pos += 1
            right = self.parse_additive()
            node = BinOp(op, node, right)
        return node

    def parse_additive(self) -> Node:
        node = self.parse_term()
        while self.peek().type in ("PLUS", "MINUS"):
            op = self.tokens[self.pos].value
            self.pos += 1
            right = self.parse_term()
            node = BinOp(op, node, right)
        return node

    def parse_term(self) -> Node:
        node = self.parse_factor()
        while self.peek().type in ("STAR", "SLASH"):
            op = self.tokens[self.pos].value
            self.pos += 1
            right = self.parse_factor()
            node = BinOp(op, node, right)
        return node

    def parse_factor(self) -> Node:
        tok = self.peek()
        if tok.type == "NUMBER":
            self.pos += 1
            return Number(int(tok.value))
        elif tok.type == "IDENT":
            self.pos += 1
            return Var(tok.value)
        elif tok.type == "LPAREN":
            self.pos += 1
            node = self.parse_expr()
            self.expect("RPAREN")
            return node
        elif tok.type == "MINUS":
            self.pos += 1
            return BinOp("-", Number(0), self.parse_factor())
        else:
            raise SyntaxError(f"Unexpected token {tok.type} ({tok.value!r}) on line {tok.line}")
