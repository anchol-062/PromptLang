# tests/test_interpreter_utils.py
import io
from contextlib import redirect_stdout


def capture_output(func, *args, **kwargs):
    """
    Helper: capture all printed output from a function call.
    Returns captured string.
    """
    buf = io.StringIO()
    with redirect_stdout(buf):
        func(*args, **kwargs)
    return buf.getvalue()
