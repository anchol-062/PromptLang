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

class TestCombined(unittest.TestCase):

    def test_script_flow(self):
        src = """
        do "start";
    
        repeat 2 {
            if true {
                do "loop";
            }
        }
    
        do "end";
        """

        out = run(src)
        assert "start" in out
        assert out.count("loop") == 2
        assert "end" in out

if __name__ == "__main__":
    unittest.main()