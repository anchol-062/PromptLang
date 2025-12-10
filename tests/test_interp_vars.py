# tests/test_interp_vars.py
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
    return interp, capture_output(interp.run, program)

class TestVars(unittest.TestCase):

    def test_var_declaration_and_use(self):
        src = '''
        var x = 5;
        if x == 5 {
            do "ok";
        } else {
            do "no";
        }
        '''
        interp, out = run_prompt(src)
        self.assertIn("ok", out)
        self.assertNotIn("no", out)

    def test_assignment_updates_env(self):
        src = '''
        var m = "fast";
        m = "slow";
        if m == "slow" {
            do "changed";
        } else {
            do "unchanged";
        }
        '''
        interp, out = run_prompt(src)
        self.assertIn("changed", out)
        self.assertNotIn("unchanged", out)

    def test_var_used_in_do_args(self):
        src = '''
        var file = "data.csv";
        do "process" with input = file;
        '''
        interp, out = run_prompt(src)
        self.assertIn("process called with input=data.csv", out)


if __name__ == "__main__":
    unittest.main()
