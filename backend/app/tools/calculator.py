
import ast
import operator


# Only allow these mathematical operations.
ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def evaluate_expression(node):
    """Safely evaluate an allowed mathematical expression."""

    if isinstance(node, ast.Constant):
        if type(node.value) not in (int, float):
            raise ValueError("Only numbers are allowed.")
        return node.value

    if isinstance(node, ast.BinOp):
        operator_type = type(node.op)

        if operator_type not in ALLOWED_OPERATORS:
            raise ValueError("This mathematical operator is not allowed.")

        left = evaluate_expression(node.left)
        right = evaluate_expression(node.right)

        if operator_type == ast.Pow and abs(right) > 10:
            raise ValueError("Exponent is too large.")

        result = ALLOWED_OPERATORS[operator_type](left, right)

        if abs(result) > 1e100:
            raise ValueError("Result is too large.")

        return result

    if isinstance(node, ast.UnaryOp):
        operator_type = type(node.op)

        if operator_type not in ALLOWED_OPERATORS:
            raise ValueError("This operation is not allowed.")

        return ALLOWED_OPERATORS[operator_type](
            evaluate_expression(node.operand)
        )

    raise ValueError("Invalid mathematical expression.")


def calculate(expression: str):
    """Calculate a basic mathematical expression."""

    try:
        if not expression or len(expression) > 200:
            raise ValueError("Expression is empty or too long.")

        tree = ast.parse(expression, mode="eval")

        result = evaluate_expression(tree.body)

        return {
            "success": True,
            "expression": expression,
            "result": result
        }

    except (ValueError, SyntaxError, ZeroDivisionError, OverflowError) as error:
        return {
            "success": False,
            "expression": expression,
            "error": str(error)
        }
