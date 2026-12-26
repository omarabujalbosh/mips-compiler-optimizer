import re
from dataclasses import dataclass

@dataclass
class Token:
    type: str
    value: str
    line: int

TOKEN_SPEC = [
    ("SKIP",     r"[ \t\r]+"),
    ("NEWLINE",  r"\n"),
    ("COMMENT",  r"//[^\n]*"),
    ("LE",       r"<="),
    ("GE",       r">="),
    ("EQ",       r"=="),
    ("NE",       r"!="),
    ("ASSIGN",   r"="),
    ("PLUS",     r"\+"),
    ("MINUS",    r"-"),
    ("STAR",     r"\*"),
    ("LT",       r"<"),
    ("GT",       r">"),
    ("QUES",     r"\?"),
    ("COLON",    r":"),
    ("SEMI",     r";"),
    ("COMMA",    r","),
    ("LPAREN",   r"\("),
    ("RPAREN",   r"\)"),
    ("LBRACE",   r"\{"),
    ("RBRACE",   r"\}"),
    ("LBRACKET", r"\["),
    ("RBRACKET", r"\]"),
    ("INT",      r"\d+"),
    ("IDENT",    r"[A-Za-z_][A-Za-z0-9_]*"),
    ("MISMATCH", r"."),
]

KEYWORDS = {"int", "if", "else", "for", "while", "return", "print"}
MASTER_RE = re.compile("|".join(f"(?P<{name}>{pat})" for name, pat in TOKEN_SPEC))

def tokenize(source: str) -> list[Token]:
    tokens: list[Token] = []
    line = 1
    for m in MASTER_RE.finditer(source):
        kind = m.lastgroup
        val = m.group()
        if kind == "NEWLINE":
            line += 1
        elif kind in ("SKIP", "COMMENT"):
            continue
        elif kind == "MISMATCH":
            raise SyntaxError(f"Unexpected character {val!r} at line {line}")
        else:
            if kind == "IDENT" and val in KEYWORDS:
                kind = val.upper()
            tokens.append(Token(kind, val, line))
    return tokens
