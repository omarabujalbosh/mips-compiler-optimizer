"""Recursive-descent parser for grammar_.ebnf: one method per grammar rule."""

from ast_nodes import (
    Program, Function, Block, VarDecl, ArrayDecl, Assign, Print, If, While, For,
    Return, Const, Var, ArrayAccess, Call, Add, Sub, Mul, Neg, Compare, Ternary,
)
from errors import ParserError
from lexer import Token, TokenType as T

COMPARISONS = (T.Less, T.LessEq, T.Greater, T.GreaterEq, T.Equal, T.NotEqual)

# How each expected token is written in error messages
SYMBOLS = {
    T.Semicolon: "';'", T.Assign: "'='", T.Colon: "':'",
    T.LParen: "'('", T.RParen: "')'", T.LBrace: "'{'", T.RBrace: "'}'",
    T.LBracket: "'['", T.RBracket: "']'",
    T.Identifier: "a name", T.Number: "a number",
}


class Parser:
    def __init__(self, tokens: list[Token]) -> None:
        self.tokens = tokens
        self.pos = 0

    # ---------- Helpers ----------

    @property
    def current(self) -> Token:
        return self.tokens[self.pos]

    def peek_type(self, offset: int):
        index = min(self.pos + offset, len(self.tokens) - 1)
        return self.tokens[index]._type

    def check(self, token_type) -> bool:
        return self.current._type == token_type

    def advance(self) -> Token:
        token = self.current
        if token._type != T.Eof:
            self.pos += 1
        return token

    def match(self, token_type) -> bool:
        if self.check(token_type):
            self.advance()
            return True
        return False

    def expect(self, token_type) -> Token:
        if self.check(token_type):
            return self.advance()

        if token_type == T.Semicolon:
            # Report a missing ';' where the statement ended, not at the next token
            last = self.tokens[self.pos - 1]
            raise ParserError(f"Expected ';' after '{last.value}'",
                              last.location.row,
                              last.location.column + len(last.value))

        self.error(f"Expected {SYMBOLS.get(token_type, token_type.name)}")

    def error(self, message: str):
        token = self.current
        found = f"'{token.value}'" if token.value else "end of file"
        raise ParserError(f"{message}, found {found}",
                          token.location.row, token.location.column)

    # ---------- Program and functions ----------

    def parse(self):
        location = self.current.location
        functions = []
        while self.check(T.Int) and self.peek_type(2) == T.LParen:
            functions.append(self.function())

        statements = []
        while not self.check(T.Eof):
            statements.append(self.statement())

        if not functions and not statements:
            self.error("Empty program")
        return Program(location, functions, statements)

    def function(self):
        location = self.expect(T.Int).location
        name = self.expect(T.Identifier).value
        self.expect(T.LParen)
        self.expect(T.RParen)
        return Function(location, name, self.block())

    # ---------- Statements ----------

    def statement(self):
        handler = {
            T.LBrace: self.block,
            T.Int: self.declaration,
            T.Identifier: self.assignment_statement,
            T.Print: self.print_statement,
            T.If: self.if_statement,
            T.While: self.while_statement,
            T.For: self.for_statement,
            T.Return: self.return_statement,
        }.get(self.current._type)

        if handler is None:
            self.error("Expected a statement")
        return handler()

    def block(self):
        location = self.expect(T.LBrace).location
        statements = []
        while not self.check(T.RBrace) and not self.check(T.Eof):
            statements.append(self.statement())
        self.expect(T.RBrace)
        return Block(location, statements)

    def declaration(self):
        location = self.expect(T.Int).location
        name = self.expect(T.Identifier).value

        if self.match(T.LBracket):
            size = int(self.expect(T.Number).value)
            self.expect(T.RBracket)
            self.expect(T.Semicolon)
            return ArrayDecl(location, name, size)

        if self.check(T.LParen):
            self.error("Functions must be defined before all main statements")

        value = self.expression() if self.match(T.Assign) else None
        self.expect(T.Semicolon)
        return VarDecl(location, name, value)

    def assignment(self):
        """An assignment without ';' (also used inside 'for')."""
        location = self.current.location
        target = self.variable()
        self.expect(T.Assign)
        return Assign(location, target, self.expression())

    def assignment_statement(self):
        node = self.assignment()
        self.expect(T.Semicolon)
        return node

    def print_statement(self):
        location = self.expect(T.Print).location
        self.expect(T.LParen)
        value = self.expression()
        self.expect(T.RParen)
        self.expect(T.Semicolon)
        return Print(location, value)

    def if_statement(self):
        location = self.expect(T.If).location
        condition = self.paren_condition()
        then_block = self.block()
        else_branch = None
        if self.match(T.Else):
            else_branch = self.if_statement() if self.check(T.If) else self.block()
        return If(location, condition, then_block, else_branch)

    def while_statement(self):
        location = self.expect(T.While).location
        condition = self.paren_condition()
        return While(location, condition, self.block())

    def for_statement(self):
        location = self.expect(T.For).location
        self.expect(T.LParen)
        init = self.assignment()
        self.expect(T.Semicolon)
        condition = self.condition()
        self.expect(T.Semicolon)
        update = self.assignment()
        self.expect(T.RParen)
        return For(location, init, condition, update, self.block())

    def return_statement(self):
        location = self.expect(T.Return).location
        value = self.expression()
        self.expect(T.Semicolon)
        return Return(location, value)

    # ---------- Conditions ----------

    def condition(self):
        left = self.arithmetic()
        if self.current._type not in COMPARISONS:
            self.error("Expected a comparison operator")
        operator = self.advance()
        return Compare(operator.location, operator.value, left, self.arithmetic())

    def paren_condition(self):
        self.expect(T.LParen)
        condition = self.condition()
        self.expect(T.RParen)
        return condition

    # ---------- Expressions ----------

    def expression(self):
        """General expression: a ternary is allowed."""
        location = self.current.location

        if self.check(T.LParen) and self.type_after_parens() == T.Question:
            condition = self.paren_condition()          # (a > b) ? x : y
        else:
            start = self.pos
            value = self.additive(ternary_ok=True)
            if self.current._type not in COMPARISONS:
                if self.check(T.Question):
                    self.error("A ternary condition needs a comparison")
                return value                            # not a ternary
            self.pos = start                            # go back, parse as a condition
            condition = self.condition()                # a > b ? x : y

        if not self.match(T.Question):
            self.error("A comparison here must be followed by '?'")
        then_value = self.expression()
        self.expect(T.Colon)
        return Ternary(location, condition, then_value, self.expression())

    def type_after_parens(self):
        """Type of the token after the ')' that matches the current '('."""
        depth = 0
        for index in range(self.pos, len(self.tokens)):
            if self.tokens[index]._type == T.LParen:
                depth += 1
            elif self.tokens[index]._type == T.RParen:
                depth -= 1
                if depth == 0:
                    return self.tokens[index + 1]._type
        return T.Eof

    def arithmetic(self):
        """Arithmetic expression: no ternary (conditions and array indexes)."""
        return self.additive(ternary_ok=False)

    def additive(self, ternary_ok: bool):
        node = self.multiplicative(ternary_ok)
        while self.current._type in (T.Plus, T.Minus):
            operator = self.advance()
            node_class = Add if operator._type == T.Plus else Sub
            node = node_class(operator.location, node, self.multiplicative(ternary_ok))
        return node

    def multiplicative(self, ternary_ok: bool):
        node = self.unary(ternary_ok)
        while self.check(T.Mul):
            operator = self.advance()
            node = Mul(operator.location, node, self.unary(ternary_ok))
        return node

    def unary(self, ternary_ok: bool):
        if self.check(T.Minus):
            operator = self.advance()
            return Neg(operator.location, self.unary(ternary_ok))
        return self.primary(ternary_ok)

    def primary(self, ternary_ok: bool):
        token = self.current

        if self.match(T.Number):
            return Const(token.location, int(token.value))

        if self.check(T.Identifier):
            if self.peek_type(1) != T.LParen:
                return self.variable()
            self.advance()                              # function call: name()
            self.expect(T.LParen)
            self.expect(T.RParen)
            return Call(token.location, token.value)

        if self.match(T.LParen):
            node = self.expression() if ternary_ok else self.arithmetic()
            self.expect(T.RParen)
            return node

        self.error("Expected an expression")

    def variable(self):
        """A variable or an array access: x  or  a[i]."""
        name = self.expect(T.Identifier)
        if not self.match(T.LBracket):
            return Var(name.location, name.value)
        index = self.arithmetic()
        self.expect(T.RBracket)
        return ArrayAccess(name.location, name.value, index)
