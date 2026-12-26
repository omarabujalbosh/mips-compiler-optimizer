import argparse
from pathlib import Path
from lexer.lexer import tokenize
from parser.parser import Parser
from optimizations.cf import fold_constants
from codegen.mips import MIPSCodeGen

def main():
    ap = argparse.ArgumentParser(description="Mini-C to MIPS32 Compiler")
    ap.add_argument("input", help="Source file path")
    ap.add_argument("--tokens", action="store_true", help="Print tokens and exit")
    ap.add_argument("--ast", action="store_true", help="Print AST and exit")
    ap.add_argument("--opt", choices=["none", "cf"], default="cf", help="Optimization pass")
    ap.add_argument("-o", "--output", help="Output MIPS .asm file path")
    args = ap.parse_args()

    source = Path(args.input).read_text(encoding="utf-8")
    tokens = tokenize(source)

    if args.tokens:
        for t in tokens:
            print(f"{t.line:3d}: {t.type:10s} {t.value!r}")
        return

    ast = Parser(tokens).parse()

    if args.opt == "cf":
        ast = fold_constants(ast)

    if args.ast:
        print(ast)
        return

    mips_code = MIPSCodeGen().generate(ast)

    if args.output:
        Path(args.output).write_text(mips_code, encoding="utf-8")
        print(f"Generated MIPS32 assembly -> {args.output}")
    else:
        print(mips_code)

if __name__ == "__main__":
    main()
