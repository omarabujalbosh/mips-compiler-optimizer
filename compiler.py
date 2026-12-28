import sys
from lexer import Lexer
from parser import Parser
from errors import CompilerError
from semantic_analyzer import SemanticAnalyzer

if len(sys.argv) != 2:
    print("Usage: python compiler.py <file>")
    sys.exit(1)

path = sys.argv[1]

try:
    with open(path) as f:
        source = f.read()
except FileNotFoundError:
    print(f"File not found: {path}")
    sys.exit(1)

try:
    tokens = Lexer(source).lex()
    tree = Parser(tokens).parse()
    SemanticAnalyzer(tree).analyze()
except CompilerError as e:
    print(f"{type(e).__name__}: {e}")
    sys.exit(1)

# print(tree)
# print(type(tree))
# print(tree.functions)
# print(tree.statements)
