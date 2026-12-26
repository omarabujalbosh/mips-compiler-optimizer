from dataclasses import dataclass
from typing import List, Optional

class Node:
    pass

@dataclass
class Program(Node):
    statements: List[Node]

@dataclass
class VarDecl(Node):
    name: str
    expr: Node

@dataclass
class Assign(Node):
    name: str
    expr: Node

@dataclass
class Print(Node):
    expr: Node

@dataclass
class If(Node):
    cond: Node
    then_body: List[Node]
    else_body: Optional[List[Node]] = None

@dataclass
class While(Node):
    cond: Node
    body: List[Node]

@dataclass
class BinOp(Node):
    op: str
    left: Node
    right: Node

@dataclass
class Number(Node):
    value: int

@dataclass
class Var(Node):
    name: str
