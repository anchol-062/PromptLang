# transpiler/parser.py
from transpiler.tokenizer import Tokenizer
from transpiler.ast_nodes import (
    Program,
    DoStatement,
    RepeatStatement,
    KeyValuePair,
    BinaryExpression,
    Literal,
    Identifier,
    IfStatement,
    VarStatement,
    Assignment,
    FunctionDef,
    FunctionCall,
    AskExpression,
)

class Parser:
    """
    PromptLang v0.2 Recursive-Descent Parser with var/assignment support.
    """

    def __init__(self, tokenizer: Tokenizer):
        self.tokens = tokenizer  # tokenizer also acts as cursor

    # -----------------------------------------------------
    # Public Entry Points
    # -----------------------------------------------------
    def parse(self):
        """Parse a sequence of statements until EOF."""
        statements = []

        while self.tokens.peek().type != "EOF":
            stmt = self.parse_statement()
            statements.append(stmt)

        return Program(statements)

    # Alias to maintain compatibility with older test code
    def parse_program(self):
        return self.parse()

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

        if tok.type == "VAR":
            return self.parse_var_declaration()

        if tok.type == "FUNC":
            return self.parse_function_def()

         # IDENTIFIER followed by '=' is an assignment, by '(' is a call
        if tok.type == "IDENTIFIER":
            # lookahead safely
            next_idx = self.tokens.current + 1
            if next_idx < len(self.tokens.tokens):
                next_type = self.tokens.tokens[next_idx].type
                if next_type == "ASSIGN":
                    return self.parse_assignment()
                if next_type == "LPAREN":
                    return self.parse_function_call()

        raise SyntaxError(
            f"Unexpected token '{tok.type}' at line {tok.line}, col {tok.col}"
        )

    # -----------------------------------------------------
    # do "task" with key=value;
    # -----------------------------------------------------
    def parse_do(self):
        self.tokens.expect("DO")

        action_tok = self.tokens.expect("STRING")
        action_string = action_tok.value

        args = []
        if self.tokens.match("WITH"):
            args = self.parse_key_value_list()

        self.tokens.expect("SEMICOLON")

        return DoStatement(action_string=action_string, args=args)

    def parse_key_value_list(self):
        pairs = []

        key = self.tokens.expect("IDENTIFIER").value
        self.tokens.expect("ASSIGN")
        value = self.parse_value()
        pairs.append(KeyValuePair(key, value))

        # Additional key=value, key=value ...
        while self.tokens.match("COMMA"):
            key = self.tokens.expect("IDENTIFIER").value
            self.tokens.expect("ASSIGN")
            value = self.parse_value()
            pairs.append(KeyValuePair(key, value))

        return pairs

    def parse_value(self):
        # Every value goes through the expression parser, so strings,
        # numbers and booleans come back wrapped in Literal nodes,
        # the same shape used everywhere else in the AST.
        return self.parse_expression()

    # -----------------------------------------------------
    # repeat N { ... }
    # -----------------------------------------------------
    def parse_repeat(self):
        self.tokens.expect("REPEAT")

        count = int(self.tokens.expect("NUMBER").value)

        self.tokens.expect("LBRACE")
        body = self.parse_block_contents()
        self.tokens.expect("RBRACE")

        return RepeatStatement(count=count, body=body)

    # -----------------------------------------------------
    # Block Parsing
    # -----------------------------------------------------
    def parse_block(self):
        self.tokens.expect("LBRACE")
        body = self.parse_block_contents()
        self.tokens.expect("RBRACE")
        return body

    def parse_block_contents(self):
        body = []
        while self.tokens.peek().type not in ("RBRACE", "EOF"):
            body.append(self.parse_statement())
        return body

    # -----------------------------------------------------
    # IF / ELSE
    # -----------------------------------------------------
    def parse_if(self):
        self.tokens.expect("IF")

        condition = self.parse_expression()

        then_body = self.parse_block()

        else_body = None
        if self.tokens.match("ELSE"):
            else_body = self.parse_block()

        return IfStatement(condition, then_body, else_body)

    # -----------------------------------------------------
    # VAR declaration: var name = expr;
    # -----------------------------------------------------
    def parse_var_declaration(self):
        self.tokens.expect("VAR")
        name = self.tokens.expect("IDENTIFIER").value
        self.tokens.expect("ASSIGN")
        value = self.parse_expression()
        self.tokens.expect("SEMICOLON")
        return VarStatement(name=name, value=value)

    # -----------------------------------------------------
    # Assignment: name = expr;
    # -----------------------------------------------------
    def parse_assignment(self):
        name = self.tokens.expect("IDENTIFIER").value
        self.tokens.expect("ASSIGN")
        value = self.parse_expression()
        self.tokens.expect("SEMICOLON")
        return Assignment(name=name, value=value)

    # -----------------------------------------------------
    # FUNC definition: func name(a, b) { ... }
    # -----------------------------------------------------
    def parse_function_def(self):
        self.tokens.expect("FUNC")
        name = self.tokens.expect("IDENTIFIER").value
        self.tokens.expect("LPAREN")

        params = []
        if self.tokens.peek().type != "RPAREN":
            params.append(self.tokens.expect("IDENTIFIER").value)
            while self.tokens.match("COMMA"):
                params.append(self.tokens.expect("IDENTIFIER").value)

        self.tokens.expect("RPAREN")
        body = self.parse_block()
        return FunctionDef(name=name, params=params, body=body)

    
    # -----------------------------------------------------
    # Function call statement: name(arg1, arg2);
    # -----------------------------------------------------
    def parse_function_call(self):
        name = self.tokens.expect("IDENTIFIER").value
        self.tokens.expect("LPAREN")

        args = []
        if self.tokens.peek().type != "RPAREN":
            args.append(self.parse_expression())
            while self.tokens.match("COMMA"):
                args.append(self.parse_expression())

        self.tokens.expect("RPAREN")
        self.tokens.expect("SEMICOLON")
        return FunctionCall(name=name, args=args)

    # ------------------------------------------------------
    # Expression Parsing (recursive descent)
    # Precedence:
    #   or
    #   and
    #   ==, !=
    #   primary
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
        while self.tokens.peek().type in ("EQ", "NEQ", "LT", "GT", "LTE", "GTE"):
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

        # ask "prompt": the prompt is one primary value (a string or a
        # variable), so `ask "hi" == x` compares the REPLY with x
        if tok.type == "ASK":
            self.tokens.advance()
            prompt = self.parse_primary()
            return AskExpression(prompt)

        raise SyntaxError(
            f"Unexpected token in expression: '{tok.type}' "
            f"at line {tok.line}, col {tok.col}"
        )
