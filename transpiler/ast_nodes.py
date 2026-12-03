# transpiler/ast_nodes.py
from dataclasses import dataclass
from typing import List, Optional, Any

# -------------------------------
# Base class
# -------------------------------
@dataclass
class ASTNode:
    """Base class for all AST nodes."""
    pass


# -------------------------------
# Program
# -------------------------------
@dataclass
class Program(ASTNode):
    statements: List[ASTNode]


# -------------------------------
# do "task" with key=value;
# -------------------------------
@dataclass
class KeyValuePair(ASTNode):
    key: str
    value: Any


@dataclass
class DoStatement(ASTNode):
    action_string: str
    args: List[KeyValuePair]


# -------------------------------
# repeat N { ... }
# -------------------------------
@dataclass
class RepeatStatement(ASTNode):
    count: int
    body: List[ASTNode]


# -------------------------------
# Variable / Assignment
# -------------------------------
@dataclass
class VarStatement(ASTNode):
    """Declaration: var name = expr;"""
    name: str
    value: Any  # Expression node or literal; parser will store Expression

@dataclass
class Assignment(ASTNode):
    """Assignment to existing variable: name = expr;"""
    name: str
    value: Any  # Expression node or literal


# -------------------------------
# Expressions
# -------------------------------
@dataclass
class Expression(ASTNode):
    """Base class for all expressions."""
    pass


@dataclass
class Literal(Expression):
    value: Any


@dataclass
class Identifier(Expression):
    name: str


@dataclass
class BinaryExpression(Expression):
    left: Expression
    operator: str
    right: Expression


# -------------------------------
# if ... else ...
# -------------------------------
@dataclass
class IfStatement(ASTNode):
    condition: Expression
    then_body: List[ASTNode]
    else_body: Optional[List[ASTNode]] = None

# -------------------------------
# Functions
# -------------------------------
@dataclass
class FunctionDef(ASTNode):
    """Definition: func name(param1, param2) { ... }"""
    name: str
    params: List[str]       # parameter names, e.g. ["name"]
    body: List[ASTNode]     # statements inside the braces


@dataclass
class FunctionCall(ASTNode):
    """Call used as a statement: name(arg1, arg2);"""
    name: str
    args: List[Any]         # expression nodes, e.g. [Literal("Tasmia")]

# -------------------------------
# LLM call
# -------------------------------
@dataclass
class AskExpression(Expression):
    """ask "prompt"  -> sends the prompt to an LLM; the value is the reply text."""
    prompt: Expression      # usually a Literal string, but any expression works