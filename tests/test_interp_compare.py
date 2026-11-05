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


class TestCompare(unittest.TestCase):

    def test_less_than(self):
        out = run('if 3 < 5 { do "yes"; } else { do "no"; }')
        assert "[tool] yes" in out

    def test_greater_than(self):
        out = run('if 3 > 5 { do "yes"; } else { do "no"; }')
        assert "[tool] no" in out

    def test_less_or_equal(self):
        out = run('if 5 <= 5 { do "yes"; } else { do "no"; }')
        assert "[tool] yes" in out

    def test_greater_or_equal(self):
        out = run('if 4 >= 5 { do "yes"; } else { do "no"; }')
        assert "[tool] no" in out

    def test_with_variable(self):
        out = run('var x = 7; if x > 5 { do "big"; } else { do "small"; }')
        assert "[tool] big" in out

    def test_with_and(self):
        out = run('var x = 3; if x >= 1 and x < 10 { do "in range"; }')
        assert "[tool] in range" in out


if __name__ == "__main__":
    unittest.main()