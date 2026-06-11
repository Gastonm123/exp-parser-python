from typing import *

# orden de precedencia creciente: mayor precedencia, mas fuerte enlaza
OP_PREC = {
    "|": 1,
    "^": 2,
    "&": 3,
    "+": 4,
    "-": 4,
    "*": 5,
    "//": 5,
    "/": 5,
    "%": 5,
    "**": 6
}

class Expr:
    def __init__(self, op=None, left=None, right=None):
        self.op = op
        self.left = left
        self.right = right

    def get_vars(self):
        vars = set()
        stack = [self]
        while len(stack)>0:
            node = stack[-1]
            stack.pop()
            for child in [node.left,node.right]:
                if isinstance(child,Expr):
                    stack.append(child)
                elif isinstance(child,Variable):
                    vars.add(child)
        return vars

    def solve(self, vars:Mapping[str,int|float]):
        if self.op is None: # dummy expressions
            return self.left or self.right
        values = []
        for child in [self.left,self.right]:
            if isinstance(child,Expr):
                values.append(child.solve(vars))
            elif isinstance(child,Variable):
                values.append(vars[str(child.get_token())])
            elif isinstance(child,Number):
                values.append(child.get_value())
        match str(self.op.get_token()):
            case "+":
                res = values[0] + values[1]
            case "-":
                res = values[0] + values[1]
            case "*":
                res = values[0] * values[1]
            case "//":
                res = values[0] // values[1]
            case "/":
                res = values[0] / values[1]
            case "%":
                res = values[0] % values[1]
            case "**":
                res = values[0] ** values[1] 
            case "|":
                res = values[0] | values[1]
            case "&":
                res = values[0] & values[1]
            case "^":
                res = values[0] ^ values[1]
        return res

class ASTNode:
    def __init__(self, tok):
        self.tok = tok
    
    def get_token(self):
        return self.tok

class Variable(ASTNode):
    def __eq__(self, other):
        return str(self.tok) == str(other.tok)

    def __hash__(self):
        return hash(str(self.tok))
    
    def __str__(self):
        return str(self.tok)

class Number(ASTNode):
    def get_value(self):
        decimal_point = -1
        value = 0
        for pos,ch in enumerate(str(self.tok)):
            if ch == '.':
                # dont double check
                decimal_point = pos
            else:
                value *= 10
                value += ord(ch)-ord('0')
        if decimal_point == -1:
            decimal_point = len(str(self.tok))-1
        while decimal_point < len(str(self.tok))-1:
            value /= 10
            decimal_point += 1
        return value

class Operation(ASTNode):
    def __lt__(self, op):
        return OP_PREC[str(self.tok)] < OP_PREC[str(op.tok)]
    
    def __le__(self, op):
        return OP_PREC[str(self.tok)] <= OP_PREC[str(op.tok)]

class Token:
    def __init__(self, str, pos=None):
        self.str = str
        self.pos = pos

    def __getitem__(self, index):
        return self.str[index]
    
    def __str__(self):
        return self.str

    def get_pos(self):
        return f"Ln {self.pos[0]+1}, Col {self.pos[1]+1}"
    
OPS = ["+","-","//","*","%","^","**","&","|","/"]
DIGITS = [chr(dig) for dig in range(ord('0'),ord('9')+1)]
NUMBER = DIGITS + \
    ["."]
VAR_START = [chr(ll) for ll in range(ord('a'),ord('z')+1)] + \
    [chr(ll) for ll in range(ord('A'),ord('Z')+1)] + \
    ["_"]
VAR_BODY = VAR_START + \
    DIGITS

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens

    def parse_expr(self):
        op_stack = []
        val_stack = []
        for tok in self.tokens:
            match tok:
                case _ if tok[0] in DIGITS:
                    decimal_point = False
                    def invalid_value():
                        nonlocal tok
                        raise ValueError(f"{tok.get_pos()} => Valor invalido para decimal: {tok}") 
                    for c in tok:
                        if c == '.':
                            if decimal_point:
                                invalid_value()
                            decimal_point=True
                        elif c not in DIGITS:
                            invalid_value()
                    val_stack.append(Number(tok))
                case _ if tok[0] in VAR_START:
                    for c in tok:
                        if c not in VAR_BODY:
                            raise ValueError(f"{tok.get_pos()} => Nombre de variable invalido: {tok}")
                    val_stack.append(Variable(tok))
                case _ if str(tok) in OPS:
                    op = Operation(tok)
                    while len(op_stack)>0 and op_stack[-1]>=op:
                        if len(val_stack) < 2:
                            raise SyntaxError(f"{tok.get_pos()} => Operandos faltantes")
                        op1 = op_stack[-1]
                        left = val_stack[-2]
                        right = val_stack[-1]
                        op_stack.pop()
                        val_stack.pop()
                        val_stack.pop()
                        val_stack.append(Expr(op1,left,right))
                    op_stack.append(op)
        # empty the op_stack
        while len(op_stack)>0:
            if len(val_stack) < 2:
                raise SyntaxError(f"{op_stack[-1].get_token().get_pos()} => Operandos faltantes")
            op = op_stack[-1]
            left = val_stack[-2]
            right = val_stack[-1]
            op_stack.pop()
            val_stack.pop()
            val_stack.pop()
            val_stack.append(Expr(op,left,right))
        if len(val_stack)==0:
            raise SyntaxError(f"Empty expression")
        if len(val_stack)>1:
            extra = val_stack[1]
            raise SyntaxError(f"{extra.get_token().get_pos()} => Extra value")
        if not isinstance(val_stack[0],Expr):
            val_stack[0] = Expr(None,val_stack[0],None) # dummy expression
        return val_stack[0]