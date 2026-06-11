import argparse
from parser import *
from pathlib import Path

MAX_FILE_SIZE = 1<<26

def tokenize(contents):
    tokens = []
    for line_num,line in enumerate(contents.splitlines()):
        start = -1
        for col_num,ll in enumerate(line):
            if ll == " " and start!=-1:
                tokens.append(Token(line[start:col_num],(line_num,start)))
                start = -1
            if ll != " " and start==-1:
                start = col_num
        if start != -1:
            tokens.append(Token(line[start:],(line_num,start)))
    return tokens


def main():
    parser = argparse.ArgumentParser(prog="ExpressionParser",
        description="""Tiny expression parser with the same syntax as python. An
        expression is any mathematical expression with operators, numbers and variables.
        Values for the variables are read from stdin.""")
    parser.add_argument('filename')
    args = parser.parse_args()

    file = Path(args.filename)
    if not file.exists():
        raise FileNotFoundError(f"{file} does not exist")
    if not file.is_file():
        raise FileNotFoundError(f"{file} is not a file")
    if file.stat().st_size > MAX_FILE_SIZE:
        print("File is too big. Sorry...")
        exit(1)

    with file.open("r") as f:
        contents = f.read()
    tokens = tokenize(contents)
    parser = Parser(tokens)
    ast = parser.parse_expr()
    vars = ast.get_vars()
    vals = {}
    for var in vars:
        while True:
            val = input(f"Valor de {var}=")
            toks = tokenize(val)
            if len(toks)!=1:
                print("Valor invalido.")
                continue
            try:
                pars = Parser(toks)
                ast = pars.parse_expr()
            except:
                print("Valor invalido.")
                continue
            if not isinstance(ast,Number):
                print("Valor invalido.")
                continue
            vals[var] = ast.get_value()
    print(f"\nEvaluando el archivo:\n{contents}")
    print(f"\nVariables:")
    for i in range(len(vars)):
        print(f"{vars[i]}={vals[vars[i]]}", end="\t" if i%4<3 else "\n")
    print(f"\nResultado: {ast.solve(vals)}")

if __name__ == "__main__":
    main()