# tests/test_scope.py
import unittest
from transpiler.interpreter import Scope, InterpreterError


class TestScope(unittest.TestCase):

    def test_local_checked_before_global(self):
        g = Scope()
        g.declare("name", "global")
        local = Scope(parent=g)
        local.declare("name", "local")
        self.assertEqual(local.lookup("name"), "local")
        self.assertEqual(g.lookup("name"), "global")   # global copy untouched

    def test_local_falls_back_to_global(self):
        g = Scope()
        g.declare("greeting", "Hello")
        local = Scope(parent=g)
        self.assertEqual(local.lookup("greeting"), "Hello")

    def test_global_cannot_see_local(self):
        g = Scope()
        local = Scope(parent=g)
        local.declare("secret", 1)
        with self.assertRaises(InterpreterError):
            g.lookup("secret")

    def test_assign_from_local_updates_global(self):
        g = Scope()
        g.declare("count", 1)
        local = Scope(parent=g)
        local.assign("count", 2)      # no `var`, so it finds the global one
        self.assertEqual(g.lookup("count"), 2)


if __name__ == "__main__":
    unittest.main()