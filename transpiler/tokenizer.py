import re

class Token:
    def __init__(self, type_, value, line, col):
        self.type = type_
        self.value = value
        self.line = line
        self.col = col

    def __repr__(self):
        return f"Token({self.type}, {self.value}, {self.line}:{self.col})"

class Tokenizer:
    """
    PromptLang Tokenizer (Lexical Scanner)
    Converts raw text → stream of tokens.
    """
    def __init__(self, text):
        self.text = text
        self.pos = 0
        self.line = 1
        self.col = 1
        self.tokens = []
        self._compile_rules()
        self._tokenize()

        # Position in the processed token list
        self.current = 0

    # -------------------------------------------------
    # 1. TOKEN RULES
    # -------------------------------------------------
    def _compile_rules(self):
        """
        Regex rules for PromptLang tokens.
        """
        self.rules = [
            (r"[ \t]+", None),  # whitespace
            (r"\n", "NEWLINE"),  # track line/col
            (r"//.*", None),  # single-line comment

            # Operators
            (r"==", "EQ"),
            (r"!=", "NEQ"),
            (r"<=", "LTE"),
            (r">=", "GTE"),
            (r"<", "LT"),
            (r">", "GT"),
            (r"=", "ASSIGN"),
            (r"and\b", "AND"),
            (r"or\b", "OR"),

            # Punctuation
            (r"\{", "LBRACE"),
            (r"\}", "RBRACE"),
            (r";", "SEMICOLON"),
             (r",", "COMMA"),
            (r"\(", "LPAREN"),
            (r"\)", "RPAREN"),

            # Keywords
            (r"do\b", "DO"),
            (r"with\b", "WITH"),
            (r"if\b", "IF"),
            (r"else\b", "ELSE"),
            (r"repeat\b", "REPEAT"),
            (r"var\b", "VAR"),
            (r"func\b", "FUNC"),
            (r"ask\b", "ASK"),        # ask "prompt" -> send prompt to an LLM
            (r"true\b", "TRUE"),
            (r"false\b", "FALSE"),

            # Values
            (r"[0-9]+", "NUMBER"),

            # Identifiers
            (r"[A-Za-z_][A-Za-z0-9_]*", "IDENTIFIER"),
        ]

        # Precompile regex
        self.rules = [(re.compile(pattern), tag) for pattern, tag in self.rules]

    # -------------------------------------------------
    # 2. TOKENIZER CORE
    # -------------------------------------------------
    def _tokenize(self):
        """
        Convert input text into token list.
        """
        text = self.text
        length = len(text)

        while self.pos < length:
            ch = text[self.pos]

            # ---------------------------------------------------------
            # 1. Handle string literals with dedicated scan_string()
            # ---------------------------------------------------------
            if ch == '"':
                token = self.scan_string()
                self.tokens.append(token)
                continue

            match_found = False

            # ---------------------------------------------------------
            # 2. Regex-driven token scanning
            # ---------------------------------------------------------
            for regex, tag in self.rules:
                match = regex.match(text, self.pos)
                if match:
                    value = match.group(0)
                    match_found = True

                    if tag is None:
                        # whitespace/comment
                        self._update_position(value)
                        break

                    if tag == "NEWLINE":
                        # track line/col but do not emit token
                        self.line += 1
                        self.col = 1
                        self.pos += 1
                        break

                    token = Token(tag, value, self.line, self.col)
                    self.tokens.append(token)

                    self._update_position(value)
                    break

            if not match_found:
                raise SyntaxError(
                    f"Unknown token at line {self.line}, col {self.col}: "
                    f"'{text[self.pos:self.pos + 10]}'"
                )

        # End-of-file token
        self.tokens.append(Token("EOF", None, self.line, self.col))

    def _update_position(self, value):
        """
        Track line and column after consuming characters.
        """
        for ch in value:
            if ch == "\n":
                self.line += 1
                self.col = 1
            else:
                self.col += 1
        self.pos += len(value)

    # -------------------------------------------------
    # 3. PUBLIC API
    # -------------------------------------------------
    def peek(self):
        return self.tokens[self.current]

    def advance(self):
        tok = self.tokens[self.current]
        if tok.type != "EOF":
            self.current += 1
        return tok

    def expect(self, token_type):
        tok = self.peek()
        if tok.type != token_type:
            raise SyntaxError(
                f"Expected '{token_type}' but found '{tok.type}' "
                f"at line {tok.line}, col {tok.col}"
            )
        return self.advance()

    def match(self, token_type):
        if self.peek().type == token_type:
            return self.advance()
        return None

    def scan_string(self):
        """
        Scan string literal supporting escape sequences.
        """
        start_line = self.line
        start_col = self.col

        self.pos += 1  # skip opening quote
        self.col += 1

        chars = []
        text = self.text
        length = len(text)

        while self.pos < length:
            ch = text[self.pos]

            if ch == "\\":
                # Escape sequence
                if self.pos + 1 >= length:
                    raise SyntaxError(f"Unfinished escape at {self.line}:{self.col}")

                nxt = text[self.pos + 1]
                escapes = {
                    "n": "\n",
                    "t": "\t",
                    "\"": "\"",
                    "\\": "\\",
                }
                chars.append(escapes.get(nxt, nxt))  # unknown escapes = literal
                self.pos += 2
                self.col += 2
                continue

            if ch == "\"":
                # closing quote
                self.pos += 1
                self.col += 1
                return Token("STRING", "".join(chars), start_line, start_col)

            # Normal character
            chars.append(ch)
            self.pos += 1
            self.col += 1

        raise SyntaxError(f"Unterminated string literal at {start_line}:{start_col}")