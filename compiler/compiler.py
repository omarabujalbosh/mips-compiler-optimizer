import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lexer import Lexer
from parser import Parser
from errors import CompilerError
from semantic_analyzer import SemanticAnalyzer
from codegen import CodeGenerator

if len(sys.argv) < 2:
    print("Usage: python compiler.py <file> [output.asm]")
    sys.exit(1)

path = sys.argv[1]
output_path = sys.argv[2] if len(sys.argv) == 3 else f"{os.path.splitext(path)[0]}.asm"

enabled_optimizations: set[str] = set()
opt = False
for arg in sys.argv[1:]:
    if arg == "--opt":
        opt = True
        continue
    if opt:
        enabled_optimizations.add(arg)


try:
    with open(path, encoding="utf-8") as f:
        source = f.read()
except FileNotFoundError:
    print(f"File not found: {path}")
    sys.exit(1)

try:
    tokens = Lexer(source).lex()
    tree = Parser(tokens).parse()
    SemanticAnalyzer(tree).analyze()

    generator = CodeGenerator(tree, enabled_optimizations)
    asm_code = generator.generate()
except CompilerError as e:
    print(f"{type(e).__name__}: {e}")
    sys.exit(1)

try:
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(asm_code)
except OSError as e:
    print(f"Failed to write output file '{output_path}': {e}")
    sys.exit(1)

print(f"Generated assembly: {output_path}")
