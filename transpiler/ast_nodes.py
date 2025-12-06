from dataclasses import dataclass
from typing import List, Optional, Any

# -------------------------------
# Base class
# -------------------------------
@dataclass
class ASTNode:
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
    value: Any  # string, int, bool, etc.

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