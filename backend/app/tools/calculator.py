"""Safe arithmetic tool."""

import ast
import operator

from app.tools.base import Tool


class CalculatorTool(Tool):
    name, description, permission = (
        "calculator",
        "Evaluate basic arithmetic expressions.",
        "calculator:execute",
    )
    parameters = {"expression": "string"}
    _operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
    }

    def _evaluate(self, node: ast.AST) -> float:
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.UnaryOp) and type(node.op) in self._operators:
            return self._operators[type(node.op)](self._evaluate(node.operand))
        if isinstance(node, ast.BinOp) and type(node.op) in self._operators:
            return self._operators[type(node.op)](
                self._evaluate(node.left), self._evaluate(node.right)
            )
        raise ValueError("Only numeric arithmetic is allowed.")

    async def execute(self, arguments: dict, context: dict) -> dict:
        expression = str(arguments.get("expression", ""))
        tree = ast.parse(expression, mode="eval")
        value = self._evaluate(tree.body)
        return {"value": value, "summary": f"Result: {value}"}
