"""
Run a PromptLang program file.

Usage (from the repo's top-level folder):
    python -m transpiler.run examples/greet.promptl

The file goes through the full pipeline:
    source text -> Tokenizer (tokens) -> Parser (AST) -> Interpreter (runs it)

Note: transpiler/main.py is a separate placeholder for the future
PromptLang -> Python transpiler. This file executes programs directly.
"""
import sys

from transpiler.tokenizer import Tokenizer
from transpiler.parser import Parser
from transpiler.interpreter import Interpreter


def run_file(file_path: str):
    # Read the whole program as text (UTF-8 so non-English names work)
    with open(file_path, "r", encoding="utf-8") as f:
        source = f.read()

    tokenizer = Tokenizer(source)        # split text into tokens
    program = Parser(tokenizer).parse()  # build the AST
    Interpreter().run(program)           # execute the AST


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python -m transpiler.run <file.promptl>")
        sys.exit(1)
    run_file(sys.argv[1])