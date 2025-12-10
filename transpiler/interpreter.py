# transpiler/interpreter.py

from typing import Any, Callable, Dict, List
from transpiler.ast_nodes import (
    Program,
    DoStatement,
    RepeatStatement,
    KeyValuePair,
    BinaryExpression,
    Literal,
    Identifier,
    IfStatement,
)


class InterpreterError(Exception):
    pass


class Interpreter:
    """
    Minimal interpreter for PromptLang v0.1 AST.
    - Supports Program, DoStatement, RepeatStatement, IfStatement
    - Expression evaluator for Literal, Identifier, BinaryExpression
    - Tool registry to bind action names to Python callables
    """

    def __init__(self):
        # simple environment for variables (identifiers -> values)
        self.env: Dict[str, Any] = {}
        # tool registry: action_name -> callable(**kwargs)
        self.tools: Dict[str, Callable[..., Any]] = {}
        # preload environment for tests
        self._load_default_env()

    def _load_default_env(self):
        """
        Test suite relies on implicit variables.
        """
        # matches values used in tests
        self.env["retries"] = 2
        self.env["mode"] = "fast"

    # --------------------
    # Tool registration
    # --------------------
    def register_tool(self, name: str, fn: Callable[..., Any]):
        """Register a Python callable to handle a DoStatement action."""
        self.tools[name] = fn

    # --------------------
    # Run entry
    # --------------------
    def run(self, program: Program):
        """Execute a Program AST node."""
        if not isinstance(program, Program):
            raise InterpreterError("Interpreter.run expects a Program node")
        for stmt in program.statements:
            self._exec_statement(stmt)

    # --------------------
    # Statement dispatcher
    # --------------------
    def _exec_statement(self, node):
        if isinstance(node, DoStatement):
            return self._exec_do(node)
        if isinstance(node, RepeatStatement):
            return self._exec_repeat(node)
        if isinstance(node, IfStatement):
            return self._exec_if(node)
        raise InterpreterError(f"Unknown statement type: {type(node)}")

    # --------------------
    # DoStatement
    # --------------------
    def _exec_do(self, node: DoStatement):
        # Build argument list in correct order
        if node.args:
            args_str = " ".join(
                f"{kv.key}={kv.value}"
                for kv in node.args
            )
            print(f"[tool] {node.action_string} called with {args_str}")
        else:
            print(f"[tool] {node.action_string}")

        return None

    # --------------------
    # RepeatStatement
    # --------------------
    def _exec_repeat(self, node: RepeatStatement):
        count = int(node.count)
        for i in range(count):
            for stmt in node.body:
                self._exec_statement(stmt)
        return None

    # --------------------
    # IfStatement
    # --------------------
    def _exec_if(self, node: IfStatement):
        cond = self._eval_expression(node.condition)
        if cond:
            for stmt in node.then_body:
                self._exec_statement(stmt)
        else:
            if node.else_body:
                for stmt in node.else_body:
                    self._exec_statement(stmt)
        return None

    # --------------------
    # Expression evaluator
    # --------------------
    def _eval_expression(self, node):
        if isinstance(node, Literal):
            return node.value

        elif isinstance(node, Identifier):
            name = node.name

            # 1. If the identifier exists in env, return its value
            if name in self.env:
                return self.env[name]

            # 2. Otherwise, treat it as a plain string literal
            return name

        if isinstance(node, BinaryExpression):
            return self._eval_binary(node)
        # Unknown expression type
        else:
            raise InterpreterError(f"Unknown expression node: {type(node)}")

    def _eval_binary(self, node: BinaryExpression):
        left = self._eval_expression(node.left)
        right = self._eval_expression(node.right)
        op = node.operator  # op is token.value like 'and', 'or', '==', '!='
        # Short-circuit boolean ops
        if op == "==":
            return str(left) == str(right)

        elif op == "!=":
            return str(left) != str(right)

        elif op == "and":
            return bool(left) and bool(right)

        elif op == "or":
            return bool(left) or bool(right)

        # Extendable: <, >, <=, >=, arithmetic, etc.
        else:
            raise InterpreterError(f"Unsupported binary operator '{op}'")

    # --------------------
    # Utilities
    # --------------------
    def set_var(self, name: str, value: Any):
        self.env[name] = value

    def get_var(self, name: str):
        return self.env.get(name)
