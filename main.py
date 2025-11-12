from fastapi import FastAPI, HTTPException
import ast
import operator

app = FastAPI(title="Simple Calculator API")

current_expression = ""


OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}


def safe_eval(node):
    if isinstance(node, ast.Constant):
        return node.value
    elif isinstance(node, ast.BinOp):
        left = safe_eval(node.left)
        right = safe_eval(node.right)
        op_type = type(node.op)
        if op_type not in OPERATORS:
            raise ValueError("Unsupported operation")
        return OPERATORS[op_type](left, right)
    elif isinstance(node, ast.Expression):
        return safe_eval(node.body)
    else:
        raise ValueError("Unsupported expression")


@app.post("/calculate/simple/")
def calculate_simple(a: float, op: str, b: float):
    ops = {
        '+': operator.add,
        '-': operator.sub,
        '*': operator.mul,
        '/': operator.truediv,
    }
    if op not in ops:
        raise HTTPException(status_code=400, detail="Unsupported operator")
    if op == '/' and b == 0:
        raise HTTPException(status_code=400, detail="Division by zero")

    result = ops[op](a, b)
    return {"result": result}


@app.post("/expression/set/")
def set_expression(expr: str):
    global current_expression
    current_expression = expr
    return {"status": "Expression set", "expression": expr}


@app.get("/expression/current/")
def get_current_expression():
    return {"expression": current_expression}


@app.get("/expression/evaluate/")
def evaluate_current_expression():
    global current_expression
    if not current_expression.strip():
        raise HTTPException(status_code=400, detail="No expression set")

    try:
        node = ast.parse(current_expression, mode='eval')
        result = safe_eval(node)
        return {"result": result}
    except (ValueError, SyntaxError, ZeroDivisionError) as e:
        raise HTTPException(status_code=400, detail=f"Invalid expression: {str(e)}")


@app.post("/calculate/complex/")
def calculate_complex(expr: str):
    try:
        node = ast.parse(expr, mode='eval')
        result = safe_eval(node)
        return {"result": result}
    except (ValueError, SyntaxError, ZeroDivisionError) as e:
        raise HTTPException(status_code=400, detail=f"Invalid expression: {str(e)}")
