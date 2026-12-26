# MIPS Compiler & Optimizer

Mini-C to MIPS32 compiler written in Python (MARS compatible).

## Structure
- `lexer/lexer.py` — Tokenizer
- `parser/ast_nodes.py`, `parser/parser.py` — Recursive-descent parser & AST
- `optimizations/cf.py` — Constant folding pass
- `codegen/mips.py` — MIPS32 assembly generator
- `compiler.py` — CLI entry point
- `tests/` — Sample input programs

## Usage
```bash
# View tokens
python3 compiler.py tests/sample2.txt --tokens

# View AST (with constant folding)
python3 compiler.py tests/sample2.txt --ast --opt cf

# Generate MIPS32 assembly file for MARS
python3 compiler.py tests/sample2.txt -o out.asm

