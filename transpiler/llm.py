# transpiler/llm.py
"""
LLM backends for the `ask` construct.

A backend is any function that takes a prompt (str) and returns a reply (str).
The interpreter only ever calls `llm(prompt)`, so swapping a fake backend for
a real one never changes the interpreter itself.
"""


def fake_llm(prompt: str) -> str:
    """
    Offline stand-in for a real model. It never touches the network, so
    tests and examples run anywhere, for free, with the same answer every time.
    """
    return f"[fake reply to: {prompt}]"