# tests/test_interp_functions.py
import unittest
from transpiler.tokenizer import Tokenizer
from transpiler.parser import Parser
from transpiler.interpreter import Interpreter, InterpreterError
from tests.test_interpreter_utils import capture_output


def run_prompt(src: str):
    tokenizer = Tokenizer(src)
    parser = Parser(tokenizer)
    program = parser.parse()
    interp = Interpreter()
    return interp, capture_output(interp.run, program)


class TestFunctions(unittest.TestCase):

    def test_greet_uses_the_name_passed_in(self):
        src = '''
        func greet(name) {
            do "greet" with person = name;
        }
        greet("Maya");
        '''
        interp, out = run_prompt(src)
        self.assertIn("greet called with person=Maya", out)

    def test_same_function_different_names(self):
        src = '''
        func greet(name) {
            do "greet" with person = name;
        }
        greet("Maya");
        greet("Omar");
        '''
        interp, out = run_prompt(src)
        self.assertIn("person=Maya", out)
        self.assertIn("person=Omar", out)

    def test_definition_alone_does_not_run(self):
        src = '''
        func greet(name) {
            do "greet" with person = name;
        }
        '''
        interp, out = run_prompt(src)
        self.assertEqual(out, "")

    def test_function_with_no_parameters(self):
        src = '''
        func hello() {
            do "hello";
        }
        hello();
        '''
        interp, out = run_prompt(src)
        self.assertIn("[tool] hello", out)

    def test_parameter_is_private_to_the_call(self):
        src = '''
        func greet(name) {
            do "greet" with person = name;
        }
        greet("Maya");
        if name == "Maya" { do "leaked"; }
        '''
        with self.assertRaises(InterpreterError):
            run_prompt(src)

    def test_local_var_does_not_leak(self):
        src = '''
        func setup() {
            var secret = 1;
        }
        setup();
        if secret == 1 { do "leaked"; }
        '''
        with self.assertRaises(InterpreterError):
            run_prompt(src)

    def test_function_can_read_global(self):
        src = '''
        var greeting = "Hello";
        func greet(name) {
            do "greet" with word = greeting, person = name;
        }
        greet("Maya");
        '''
        interp, out = run_prompt(src)
        self.assertIn("word=Hello person=Maya", out)

    def test_assignment_inside_function_updates_global(self):
        src = '''
        var count = 0;
        func bump() {
            count = 1;
        }
        bump();
        if count == 1 { do "updated"; } else { do "unchanged"; }
        '''
        interp, out = run_prompt(src)
        self.assertIn("updated", out)
        self.assertNotIn("unchanged", out)

    def test_local_var_shadows_global(self):
        src = '''
        var mode = "global";
        func run() {
            var mode = "local";
            do "inside" with m = mode;
        }
        run();
        do "outside" with m = mode;
        '''
        interp, out = run_prompt(src)
        self.assertIn("inside called with m=local", out)
        self.assertIn("outside called with m=global", out)

    def test_unknown_function_is_error(self):
        with self.assertRaises(InterpreterError):
            run_prompt('greet("Maya");')

    def test_wrong_number_of_arguments_is_error(self):
        src = '''
        func greet(name) {
            do "greet" with person = name;
        }
        greet("Maya", "Omar");
        '''
        with self.assertRaises(InterpreterError):
            run_prompt(src)


if __name__ == "__main__":
    unittest.main()