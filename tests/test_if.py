from transpiler.tokenizer import Tokenizer
from transpiler.parser import Parser

def test_if():
    src = """
    if retries != 3 and mode == "fast" {
        do "retry" with count = 3;
    } else {
        do "abort";
    }
    """

    tokenizer = Tokenizer(src)
    parser = Parser(tokenizer)
    ast = parser.parse_program()

    print(ast)

if __name__ == "__main__":
    test_if()

