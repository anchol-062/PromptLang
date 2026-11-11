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
    FunctionDef,
    FunctionCall,
)


class InterpreterError(Exception):
    pass

class Scope:
    """
    A symbol table: maps variable names to values for one region of code.

    Scopes form a chain through `parent`. The global scope has no parent.
    Each function call gets a new scope whose parent is the global scope,
    so a function sees its own variables first, then global ones, but
    never the variables of whoever called it.
    """

    def __init__(self, parent=None):
        self.vars: Dict[str, Any] = {}   # variables declared in this scope
        self.parent = parent             # next scope to search; None = global

    def declare(self, name: str, value: Any):
        """`var name = value;` always creates the variable in THIS scope."""
        self.vars[name] = value

    def lookup(self, name: str):
        """Return a variable's value, searching this scope, then its parents."""
        if name in self.vars:
            return self.vars[name]
        if self.parent is not None:
            return self.parent.lookup(name)
        raise InterpreterError(f"Unknown variable '{name}'")

    def assign(self, name: str, value: Any):
        """
        `name = value;` (no `var`) updates an EXISTING variable, wherever it
        lives in the chain. Assigning to a name never declared is an error.
        """
        if name in self.vars:
            self.vars[name] = value
        elif self.parent is not None:
            self.parent.assign(name, value)
        else:
            raise InterpreterError(
                f"Cannot assign to '{name}' before declaring it with 'var'"
            )


class Interpreter:
    def __init__(self):
        # global_scope holds top-level variables; self.scope always points to
        # the scope currently in use (global, or a function call's own scope)
        self.global_scope = Scope()
        self.scope = self.global_scope
        # tool registry: action_name -> callable(**kwargs)
        self.tools: Dict[str, Callable[..., Any]] = {}
        # function registry: function name -> its FunctionDef node
        self.functions: Dict[str, FunctionDef] = {}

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
        if isinstance(node, FunctionDef):
            return self._exec_function_def(node)
        if isinstance(node, FunctionCall):
            return self._exec_function_call(node)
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
        self.scope.declare(node.name, value_eval)
        return None

    # Assignment to existing variable
    def _exec_assignment(self, node: Assignment):
        
        value = node.value
        if isinstance(value, (Literal, Identifier, BinaryExpression)):
            value_eval = self._eval_expression(value)
        else:
            value_eval = value
        self.scope.assign(node.name, value_eval)
        return None

    # Function definition: register the function by name; the body runs
    # only when the function is called
    def _exec_function_def(self, node: FunctionDef):
        self.functions[node.name] = node
        return None

    # Function call: create a new local scope, bind parameters to argument
    # values, run the body in that scope, then restore the caller's scope
    def _exec_function_call(self, node: FunctionCall):
        func = self.functions.get(node.name)
        if func is None:
            raise InterpreterError(f"Unknown function '{node.name}'")
        if len(node.args) != len(func.params):
            raise InterpreterError(
                f"Function '{node.name}' expects {len(func.params)} "
                f"argument(s), got {len(node.args)}"
            )

        # evaluate arguments in the CALLER's scope, before switching scopes
        arg_values = [self._eval_expression(arg) for arg in node.args]

        # the local scope's parent is the global scope (not the caller's
        # scope), so a function can never read its caller's local variables
        local = Scope(parent=self.global_scope)
        for param, value in zip(func.params, arg_values):
            local.declare(param, value)

        saved_scope = self.scope
        self.scope = local
        try:
            for stmt in func.body:
                self._exec_statement(stmt)
        finally:
            self.scope = saved_scope   # always switch back, even after an error
        return None
    
    # Expression evaluator
    def _eval_expression(self, node):
        if isinstance(node, Literal):
            return node.value
        if isinstance(node, Identifier):
            return self.scope.lookup(node.name)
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
        self.global_scope.declare(name, value)

    def get_var(self, name: str):
        try:
            return self.scope.lookup(name)
        except InterpreterError:
            return None
