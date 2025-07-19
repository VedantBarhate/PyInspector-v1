# import ast

# class PythonCodeAnalyzer(ast.NodeVisitor):
#     def __init__(self):
#         self.imports = []
#         self.functions = []
#         self.classes = {}
#         self.docstrings = {}

#     def visit_Import(self, node):
#         self.imports.append(ast.unparse(node))
#         self.generic_visit(node)

#     def visit_ImportFrom(self, node):
#         self.imports.append(ast.unparse(node))
#         self.generic_visit(node)

#     def visit_FunctionDef(self, node):
#         self.functions.append(node.name)
#         doc = ast.get_docstring(node)
#         if doc:
#             self.docstrings[node.name] = doc
#         self.generic_visit(node)

#     def visit_ClassDef(self, node):
#         methods = [n.name for n in node.body if isinstance(n, ast.FunctionDef)]
#         self.classes[node.name] = methods
#         doc = ast.get_docstring(node)
#         if doc:
#             self.docstrings[node.name] = doc
#         self.generic_visit(node)

# def analyze_python_file(filepath):
#     with open(filepath, "r", encoding="utf-8") as f:
#         source = f.read()
#     tree = ast.parse(source)
#     analyzer = PythonCodeAnalyzer()
#     analyzer.visit(tree)
#     return {
#         "file": filepath,
#         "imports": analyzer.imports,
#         "functions": analyzer.functions,
#         "classes": analyzer.classes,
#         "docstrings": analyzer.docstrings,
#         "source": source  # Store full source for interactive viewing
#     }


import ast

class PythonCodeAnalyzer(ast.NodeVisitor):
    def __init__(self):
        self.imports = []
        self.functions = []
        self.classes = []

    def visit_Import(self, node):
        self.imports.append(ast.unparse(node))
        self.generic_visit(node)

    def visit_ImportFrom(self, node):
        self.imports.append(ast.unparse(node))
        self.generic_visit(node)

    def visit_FunctionDef(self, node):
        # Skip functions inside classes — they'll be handled in visit_ClassDef
        if not isinstance(getattr(node, 'parent', None), ast.ClassDef):
            self.functions.append({
                "name": node.name,
                "args": [arg.arg for arg in node.args.args],
                "docstring": ast.get_docstring(node)
            })
        self.generic_visit(node)

    def visit_ClassDef(self, node):
        class_info = {
            "name": node.name,
            "bases": [ast.unparse(base) for base in node.bases],
            "methods": [],
            "docstring": ast.get_docstring(node)
        }

        for item in node.body:
            if isinstance(item, ast.FunctionDef):
                method_info = {
                    "name": item.name,
                    "args": [arg.arg for arg in item.args.args],
                    "docstring": ast.get_docstring(item)
                }
                class_info["methods"].append(method_info)
                item.parent = node  # explicitly set parent

        self.classes.append(class_info)
        self.generic_visit(node)

def add_parents(tree):
    """Utility to annotate parent references in AST nodes."""
    for node in ast.walk(tree):
        for child in ast.iter_child_nodes(node):
            child.parent = node

def analyze_python_file(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        source = f.read()
    tree = ast.parse(source)
    add_parents(tree)
    analyzer = PythonCodeAnalyzer()
    analyzer.visit(tree)
    return {
        "file": filepath,
        "imports": analyzer.imports,
        "functions": analyzer.functions,
        "classes": analyzer.classes,
        "source": source
    }
