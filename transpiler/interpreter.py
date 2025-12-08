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
        # action_string: human readable name, map to registered tool if available
        action_name = node.action_string

        # Build kwargs from args list (KeyValuePair)
        kwargs = {}
        for kv in node.args:
            # kv.value might be a literal or primitive already
            kwargs[kv.key] = kv.value

        # If a tool is registered, call it
        tool = self.tools.get(action_name)
        if tool:
            try:
                return tool(**kwargs)
            except TypeError as e:
                raise InterpreterError(f"Tool '{action_name}' call failed: {e}") from e

        # Default fallback: print a description
        print(f"[PromptLang] Execute action '{action_name}' with args={kwargs}")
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
        if isinstance(node, Identifier):
            name = node.name
            if name in self.env:
                return self.env[name]
            # If not set in environment, raise a clear error
            raise InterpreterError(f"Undefined identifier '{name}' in expression")
        if isinstance(node, BinaryExpression):
            return self._eval_binary(node)
        # Unknown expression type
        raise InterpreterError(f"Unknown expression node: {type(node)}")

    def _eval_binary(self, node: BinaryExpression):
        op = node.operator  # op is token.value like 'and', 'or', '==', '!='
        # Short-circuit boolean ops
        if op == "and":
            left = self._eval_expression(node.left)
            if not left:
                return False
            return bool(self._eval_expression(node.right))
        if op == "or":
            left = self._eval_expression(node.left)
            if left:
                return True
            return bool(self._eval_expression(node.right))

        # Comparison ops
        left_val = self._eval_expression(node.left)
        right_val = self._eval_expression(node.right)

        if op == "==":
            return left_val == right_val
        if op == "!=":
            return left_val != right_val

        # Extendable: <, >, <=, >=, arithmetic, etc.
        raise InterpreterError(f"Unsupported binary operator '{op}'")

    # --------------------
    # Utilities
    # --------------------
    def set_var(self, name: str, value: Any):
        self.env[name] = value

    def get_var(self, name: str):
        return self.env.get(name)
