from transpiler.tokenizer import Tokenizer

code = '''
do "clean the data" with input="file.csv";
repeat 3 {
    do "analyze" with mode="fast";
}
'''

t = Tokenizer(code)

for tok in t.tokens:
    print(tok)
