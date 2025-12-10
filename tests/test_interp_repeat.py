import unittest
from transpiler.tokenizer import Tokenizer
from transpiler.parser import Parser
from transpiler.interpreter import Interpreter
from tests.test_interpreter_utils import capture_output


def run_prompt(src: str):
    tokenizer = Tokenizer(src)
    parser = Parser(tokenizer)
    program = parser.parse()
    interp = Interpreter()
    return capture_output(interp.run, program)


class TestRepeat(unittest.TestCase):

    def test_repeat_simple(self):
        src = """
        repeat 3 {
            do "tick";
        }
        """
        out = run_prompt(src)
        self.assertEqual(out.count("tick"), 3)

    def test_repeat_nested(self):
        src = """
        repeat 2 {
            repeat 3 {
                do "ping";
            }
        }
        """
        out = run_prompt(src)
        self.assertEqual(out.count("ping"), 6)


if __name__ == "__main__":
    unittest.main()
