import argparse
from pathlib import Path
from lexer.lexer import tokenize

def main():
    parser = argparse.ArgumentParser(description="MIPS Compiler")
    parser.add_argument("input_file", help="Path to source program (.txt)")
    parser.add_argument("-o", "--output", default="output.asm", help="Output .asm file")
    parser.add_argument("--opt", default="none", help="Optimization flag")
    parser.add_argument("--tokens", action="store_true", help="Print tokens and exit")
    args = parser.parse_args()

    source = Path(args.input_file).read_text(encoding="utf-8")
    tokens = tokenize(source)

    if args.tokens:
        for t in tokens:
            print(f"{t.line:3d}: {t.type:10s} {t.value!r}")
        return

    print(f"OK: {len(tokens)} tokens (--opt {args.opt})")

if __name__ == "__main__":
    main()
