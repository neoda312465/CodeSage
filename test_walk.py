import ast

code = """
def hello():
    print("hi")

class Greeter:
    def greet(self):
        print("hello")
"""

tree = ast.parse(code)

for node in ast.walk(tree):
    if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
        print(type(node).__name__, node.name, "starts at line", node.lineno)