# ast_nodes.py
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
