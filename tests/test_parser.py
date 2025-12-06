from transpiler.tokenizer import Tokenizer
from transpiler.parser import Parser

code = """
do "clean the data" with input="file.csv";
repeat 3 {
    do "analyze" with mode="fast";
}
"""

t = Tokenizer(code)
p = Parser(t)
ast = p.parse()

print(ast)