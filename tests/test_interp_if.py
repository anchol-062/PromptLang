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

class TestIf(unittest.TestCase):
    def test_if_then(self):
        src = """
        if true {
            do "ok";
        }
        """
        out = run(src)
        assert "ok" in out


    def test_if_else(self):
        src = """
        if false {
            do "yes";
        } else {
            do "no";
        }
        """
        out = run(src)
        assert "no" in out
        assert "yes" not in out


    def test_if_complex_condition(self):
        src = """
        var retries = 2;
        var mode = "fast";
        if retries != 3 and mode == "fast" {
            do "pass";
        } else {
            do "fail";
        }
        """
        out = run(src)
        assert "pass" in out

if __name__ == "__main__":
    unittest.main()