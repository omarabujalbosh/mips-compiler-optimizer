import os
import sys
from lexer import Lexer
from parser import Parser
from errors import CompilerError
from semantic_analyzer import SemanticAnalyzer
from codegen import CodeGenerator

if len(sys.argv) not in (2, 3):
    print("Usage: python compiler.py <file> [output.asm]")
    sys.exit(1)

path = sys.argv[1]
output_path = sys.argv[2] if len(sys.argv) == 3 else f"{os.path.splitext(path)[0]}.asm"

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

    generator = CodeGenerator(tree)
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
