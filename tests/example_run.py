# example_run.py
from transpiler.tokenizer import Tokenizer
from transpiler.parser import Parser
from transpiler.interpreter import Interpreter

src = """
if retries != 3 and mode == "fast" {
    do "retry" with count = 3;
} else {
    do "abort";
}
"""

tok = Tokenizer(src)
parser = Parser(tok)
program = parser.parse_program()   # or parser.parse()

interp = Interpreter()

# Register simple tools
def retry(count=1):
    print(f"[tool] retry called with count={count}")

def abort():
    print("[tool] abort called")

interp.register_tool("retry", retry)
interp.register_tool("abort", abort)

# Provide environment values so identifiers resolve
interp.set_var("retries", 2)
interp.set_var("mode", "fast")

interp.run(program)
