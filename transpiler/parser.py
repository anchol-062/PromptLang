from transpiler.tokenizer import Tokenizer
from transpiler.ast_nodes import (
    Program,
    DoStatement,
    RepeatStatement,
    KeyValuePair
)

class Parser:
    """
    PromptLang v0.1 Recursive-Descent Parser
    Converts tokens → Abstract Syntax Tree (AST).
    """

    def __init__(self, tokenizer: Tokenizer):
        self.tokens = tokenizer

    # -----------------------------------------------------
    # ENTRY POINT
    # -----------------------------------------------------
    def parse(self):
        statements = []

        while self.tokens.peek().type != "EOF":
            stmt = self.parse_statement()
            if stmt:
                statements.append(stmt)

        return Program(statements)

    # -----------------------------------------------------
    # STATEMENT DISPATCHER
    # -----------------------------------------------------
    def parse_statement(self):
        tok = self.tokens.peek()

        if tok.type == "DO":
            return self.parse_do()

        if tok.type == "REPEAT":
            return self.parse_repeat()

        raise SyntaxError(
            f"Unexpected token '{tok.type}' "
            f"at line {tok.line}, col {tok.col}"
        )

    # -----------------------------------------------------
    # do "task" with key=value;
    # -----------------------------------------------------
    def parse_do(self):
        self.tokens.expect("DO")

        string_tok = self.tokens.expect("STRING")
        args = []

        # optional: with key=value
        if self.tokens.match("WITH"):
            args = self.parse_key_value_list()

        self.tokens.expect("SEMICOLON")

        return DoStatement(
            action_string=string_tok.value,
            args=args
        )

    def parse_key_value_list(self):
        pairs = []

        key = self.tokens.expect("IDENTIFIER").value
        self.tokens.expect("ASSIGN")
        value = self.parse_value()

        pairs.append(KeyValuePair(key, value))

        # Allow multiple: with a=1, b=2, c=3
        while self.tokens.match("COMMA"):
            key = self.tokens.expect("IDENTIFIER").value
            self.tokens.expect("ASSIGN")
            value = self.parse_value()
            pairs.append(KeyValuePair(key, value))

        return pairs

    def parse_value(self):
        tok = self.tokens.peek()

        if tok.type == "STRING":
            return self.tokens.advance().value

        if tok.type == "NUMBER":
            return int(self.tokens.advance().value)

        raise SyntaxError(
            f"Expected a value but found '{tok.type}' "
            f"at line {tok.line}"
        )

    # -----------------------------------------------------
    # repeat N { ... }
    # -----------------------------------------------------
    def parse_repeat(self):
        self.tokens.expect("REPEAT")

        count_tok = self.tokens.expect("NUMBER")
        count = int(count_tok.value)

        self.tokens.expect("LBRACE")

        body = []
        while self.tokens.peek().type != "RBRACE":
            stmt = self.parse_statement()
            body.append(stmt)

        self.tokens.expect("RBRACE")

        return RepeatStatement(count, body)
