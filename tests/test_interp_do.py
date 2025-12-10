import unittest
from transpiler.tokenizer import Tokenizer
from transpiler.parser import Parser
from transpiler.interpreter import Interpreter
from tests.test_interpreter_utils import capture_output


def run(src: str):
    tokenizer = Tokenizer(src)
    parser = Parser(tokenizer)
    program = parser.parse()
    interp = Interpreter()
    return capture_output(interp.run, program)

class TestDo(unittest.TestCase):
    def test_do_basic(self):
        out = run('do "hello";')
        assert "[tool] hello" in out


    def test_do_with_args(self):
        out = run('do "process" with mode="fast", retries=3;')
        assert "[tool] process called with mode=fast retries=3" in out

if __name__ == "__main__":
    unittest.main()