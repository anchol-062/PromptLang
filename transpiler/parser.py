from transpiler.tokenizer import Tokenizer
from transpiler.ast_nodes import (
    Program,
    DoStatement,
    RepeatStatement,
    KeyValuePair,
    BinaryExpression,
    Literal,
    Identifier,
    IfStatement
)

class Parser:
    """
    PromptLang v0.1 Recursive-Descent Parser
    """

    def __init__(self, tokenizer: Tokenizer):
        self.tokens = tokenizer

    # -----------------------------------------------------
    # Entry Point
    # -----------------------------------------------------
    def parse(self):
        statements = []

        while self.tokens.peek().type != "EOF":
            stmt = self.parse_statement()
            if stmt:
                statements.append(stmt)

        return Program(statements)

    parse_program = parse   # alias for tests

    # -----------------------------------------------------
    # Statement Dispatcher
    # -----------------------------------------------------
    def parse_statement(self):
        tok = self.tokens.peek()

        if tok.type == "DO":
            return self.parse_do()

        if tok.type == "REPEAT":
            return self.parse_repeat()

        if tok.type == "IF":
            return self.parse_if()

        raise SyntaxError(
            f"Unexpected token '{tok.type}' at line {tok.line}, col {tok.col}"
        )

    # -----------------------------------------------------
    # do "task" with key=value;
    # -----------------------------------------------------
    def parse_do(self):
        self.tokens.expect("DO")

        string_tok = self.tokens.expect("STRING")
        args = []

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
            f"Expected a value but found '{tok.type}' at line {tok.line}"
        )

    # -----------------------------------------------------
    # repeat N { ... }
    # -----------------------------------------------------
    def parse_repeat(self):
        self.tokens.expect("REPEAT")

        count = int(self.tokens.expect("NUMBER").value)
        self.tokens.expect("LBRACE")

        body = []
        while self.tokens.peek().type != "RBRACE":
            body.append(self.parse_statement())

        self.tokens.expect("RBRACE")

        return RepeatStatement(count, body)

    # ------------------------------------------------------
    # BLOCKS USED BY IF & REPEAT
    # ------------------------------------------------------
    def parse_block(self):
        self.tokens.expect("LBRACE")
        statements = []

        while self.tokens.peek().type != "RBRACE":
            statements.append(self.parse_statement())

        self.tokens.expect("RBRACE")
        return statements

    # ------------------------------------------------------
    # Expression Parsing
    #
    #  or
    #    and
    #      ==, !=
    #        primary
    # ------------------------------------------------------
    def parse_expression(self):
        return self.parse_or()

    def parse_or(self):
        expr = self.parse_and()
        while self.tokens.peek().type == "OR":
            op = self.tokens.advance().value
            right = self.parse_and()
            expr = BinaryExpression(expr, op, right)
        return expr

    def parse_and(self):
        expr = self.parse_comparison()
        while self.tokens.peek().type == "AND":
            op = self.tokens.advance().value
            right = self.parse_comparison()
            expr = BinaryExpression(expr, op, right)
        return expr

    def parse_comparison(self):
        expr = self.parse_primary()
        while self.tokens.peek().type in ("EQ", "NEQ"):
            op = self.tokens.advance().value
            right = self.parse_primary()
            expr = BinaryExpression(expr, op, right)
        return expr

    def parse_primary(self):
        tok = self.tokens.peek()

        if tok.type == "NUMBER":
            return Literal(int(self.tokens.advance().value))

        if tok.type == "STRING":
            return Literal(self.tokens.advance().value)

        if tok.type == "TRUE":
            self.tokens.advance()
            return Literal(True)

        if tok.type == "FALSE":
            self.tokens.advance()
            return Literal(False)

        if tok.type == "IDENTIFIER":
            return Identifier(self.tokens.advance().value)

        raise SyntaxError(
            f"Unexpected token in expression: {tok.type} "
            f"at line {tok.line}, col {tok.col}"
        )

    # ------------------------------------------------------
    # if <expr> { } else { }
    # ------------------------------------------------------
    def parse_if(self):
        self.tokens.expect("IF")

        condition = self.parse_expression()

        then_body = self.parse_block()

        else_body = None
        if self.tokens.match("ELSE"):
            else_body = self.parse_block()

        return IfStatement(condition, then_body, else_body)
