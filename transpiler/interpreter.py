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
    VarStatement,
    Assignment,
)


class InterpreterError(Exception):
    pass


class Interpreter:
    def __init__(self):
        # simple environment for variables (identifiers -> values)
        self.env: Dict[str, Any] = {}
        # tool registry: action_name -> callable(**kwargs)
        self.tools: Dict[str, Callable[..., Any]] = {}

    def _load_default_env(self):
        # Default test env; tests may override with set_var()
        self.env.setdefault("retries", 2)
        self.env.setdefault("mode", "fast")

    # Tool registration
    def register_tool(self, name: str, fn: Callable[..., Any]):
        self.tools[name] = fn

    # Run entry
    def run(self, program: Program):
        if not isinstance(program, Program):
            raise InterpreterError("Interpreter.run expects a Program node")
        for stmt in program.statements:
            self._exec_statement(stmt)

    # Statement dispatcher
    def _exec_statement(self, node):
        if isinstance(node, DoStatement):
            return self._exec_do(node)
        if isinstance(node, RepeatStatement):
            return self._exec_repeat(node)
        if isinstance(node, IfStatement):
            return self._exec_if(node)
        if isinstance(node, VarStatement):
            return self._exec_var(node)
        if isinstance(node, Assignment):
            return self._exec_assignment(node)
        raise InterpreterError(f"Unknown statement type: {type(node)}")

    # DoStatement
    def _exec_do(self, node: DoStatement):
        action_name = node.action_string
        kwargs = {}

        for kv in node.args:
            # Evaluate the value if it's an Expression node
            if isinstance(kv.value, (Literal, Identifier, BinaryExpression)):
                kwargs[kv.key] = self._eval_expression(kv.value)
            else:
                kwargs[kv.key] = kv.value  # raw value, like int/str

        tool = self.tools.get(action_name)
        if tool:
            try:
                return tool(**kwargs)
            except TypeError as e:
                raise InterpreterError(f"Tool '{action_name}' call failed: {e}") from e

        # Default fallback: print description
        if kwargs:
            args_str = " ".join(f"{k}={v}" for k, v in kwargs.items())
            print(f"[tool] {action_name} called with {args_str}")
        else:
            print(f"[tool] {action_name}")
        return None

    # RepeatStatement
    def _exec_repeat(self, node: RepeatStatement):
        count = int(node.count)
        for i in range(count):
            for stmt in node.body:
                self._exec_statement(stmt)
        return None

    # IfStatement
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

    # Var declaration
    def _exec_var(self, node: VarStatement):
        # Evaluate RHS expression/value
        value = node.value
        if isinstance(value, (Literal, Identifier, BinaryExpression)):
            value_eval = self._eval_expression(value)
        else:
            # If parser stored a raw literal, accept as-is
            value_eval = value
        self.env[node.name] = value_eval
        return None

    # Assignment to existing variable
    def _exec_assignment(self, node: Assignment):
        if node.name not in self.env:
            raise InterpreterError(
                f"Cannot assign to '{node.name}' before declaring it with 'var'"
            )
        value = node.value
        if isinstance(value, (Literal, Identifier, BinaryExpression)):
            value_eval = self._eval_expression(value)
        else:
            value_eval = value
        self.env[node.name] = value_eval
        return None

    # Expression evaluator
    def _eval_expression(self, node):
        if isinstance(node, Literal):
            return node.value
        if isinstance(node, Identifier):
            name = node.name
            # variable lookup precedence: env -> name as string
            if name not in self.env:
                raise InterpreterError(f"Unknown variable '{name}'")
            return self.env[name]
        if isinstance(node, BinaryExpression):
            return self._eval_binary(node)
        raise InterpreterError(f"Unknown expression node: {type(node)}")

    def _eval_binary(self, node: BinaryExpression):
        left_val = self._eval_expression(node.left)
        right_val = self._eval_expression(node.right)
        op = node.operator

        if op == "and":
            return bool(left_val) and bool(right_val)
        if op == "or":
            return bool(left_val) or bool(right_val)
        if op == "==":
            return left_val == right_val
        if op == "!=":
            return left_val != right_val
        if op == "<":
            return left_val < right_val
        if op == ">":
            return left_val > right_val
        if op == "<=":
            return left_val <= right_val
        if op == ">=":
            return left_val >= right_val

        raise InterpreterError(f"Unsupported binary operator '{op}'")

    # Utilities
    def set_var(self, name: str, value: Any):
        self.env[name] = value

    def get_var(self, name: str):
        return self.env.get(name)
