"""Abstract syntax tree nodes for the mini-language."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Optional, Union


@dataclass
class Node:
    loc: Any


# Program and functions
@dataclass
class Program(Node):
    functions: list[Function]
    statements: list[Node]


@dataclass
class Function(Node):
    name: str
    body: Block


# Statements
@dataclass
class Block(Node):
    statements: list[Node]


@dataclass
class VarDecl(Node):
    name: str
    value: Optional[Node]


@dataclass
class ArrayDecl(Node):
    name: str
    size: int


@dataclass
class Assign(Node):
    target: Union[Var, ArrayAccess]
    value: Node


@dataclass
class Print(Node):
    value: Node


@dataclass
class If(Node):
    condition: Node
    then_block: Block
    else_branch: Optional[Union[If, Block]]


@dataclass
class While(Node):
    condition: Node
    body: Block


@dataclass
class For(Node):
    init: Assign
    condition: Node
    update: Assign
    body: Block


@dataclass
class Return(Node):
    value: Node


# Expressions
@dataclass
class Const(Node):
    value: int


@dataclass
class Var(Node):
    name: str


@dataclass
class ArrayAccess(Node):
    name: str
    index: Node


@dataclass
class Call(Node):
    name: str


@dataclass
class Add(Node):
    left: Node
    right: Node


@dataclass
class Sub(Node):
    left: Node
    right: Node


@dataclass
class Mul(Node):
    left: Node
    right: Node


@dataclass
class Neg(Node):
    operand: Node


@dataclass
class Compare(Node):
    op: str
    left: Node
    right: Node


@dataclass
class Ternary(Node):
    condition: Node
    then_value: Node
    else_value: Node
