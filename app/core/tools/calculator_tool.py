import ast
import operator
import math


class CalculatorTool:
    """Avalia expressões matemáticas e converte unidades, de forma segura."""

    # Operadores permitidos (nunca usa eval() puro, por segurança)
    OPERATORS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.Mod: operator.mod,
        ast.USub: operator.neg,
    }

    FUNCTIONS = {
        "sqrt": math.sqrt,
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "log": math.log,
        "abs": abs,
        "round": round,
    }

    # Fatores de conversão, todos normalizados para uma unidade base por categoria
    CONVERSIONS = {
        # comprimento (base: metro)
        "km": 1000, "m": 1, "cm": 0.01, "mm": 0.001, "milha": 1609.34, "milhas": 1609.34,
        # peso (base: kg)
        "kg": 1, "g": 0.001, "mg": 0.000001, "lb": 0.453592, "libra": 0.453592, "libras": 0.453592,
        # volume (base: litro)
        "l": 1, "ml": 0.001, "galao": 3.78541, "galão": 3.78541,
    }

    def _safe_eval(self, node):
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.BinOp):
            return self.OPERATORS[type(node.op)](
                self._safe_eval(node.left), self._safe_eval(node.right)
            )
        if isinstance(node, ast.UnaryOp):
            return self.OPERATORS[type(node.op)](self._safe_eval(node.operand))
        if isinstance(node, ast.Call):
            func_name = node.func.id
            if func_name not in self.FUNCTIONS:
                raise ValueError(f"Função '{func_name}' não permitida.")
            args = [self._safe_eval(arg) for arg in node.args]
            return self.FUNCTIONS[func_name](*args)
        raise ValueError("Expressão não permitida.")

    # Avalia uma expressão matemática (ex: "15 * 3 + 2", "sqrt(144)")
    def calculate(self, expression: str) -> dict:
        try:
            tree = ast.parse(expression, mode="eval")
            result = self._safe_eval(tree.body)
            return {"resultado": result}
        except Exception as error:
            return {"error": f"Não consegui calcular '{expression}': {error}"}

    # Converte um valor entre unidades da mesma categoria (ex: 5 km -> milhas)
    def convert(self, value: float, from_unit: str, to_unit: str) -> dict:
        from_unit = from_unit.lower().strip()
        to_unit = to_unit.lower().strip()

        if from_unit == "c" and to_unit == "f":
            return {"resultado": round(value * 9 / 5 + 32, 2)}
        if from_unit == "f" and to_unit == "c":
            return {"resultado": round((value - 32) * 5 / 9, 2)}

        if from_unit not in self.CONVERSIONS or to_unit not in self.CONVERSIONS:
            return {"error": f"Unidade não reconhecida: '{from_unit}' ou '{to_unit}'."}

        base_value = value * self.CONVERSIONS[from_unit]
        converted = base_value / self.CONVERSIONS[to_unit]

        return {"resultado": round(converted, 4)}