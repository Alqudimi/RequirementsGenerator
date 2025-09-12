
import ast
from typing import Set, Dict, Tuple, Any

from core.models import ImportType

class AdvancedASTVisitor(ast.NodeVisitor):
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.imports = set()
        self.dynamic_imports = set()
        self.relative_imports = set()
        self.import_aliases = {}
        self.import_contexts = []
        self.function_calls = set()
        self.class_definitions = set()
        self.import_lines = {}
        
    def visit_Import(self, node):
        for alias in node.names:
            # استخراج جميع أجزاء اسم الوحدة النمطية
            parts = alias.name.split(".")
            for i in range(1, len(parts) + 1):
                module_name = ".".join(parts[:i])
                import_info = (module_name, ImportType.STANDARD, alias.name, alias.asname, node.lineno)
                self.imports.add(import_info)
                self.import_lines[module_name] = node.lineno
            if alias.asname:
                self.import_aliases[alias.asname] = alias.name
        self.generic_visit(node)
        
    def visit_ImportFrom(self, node):
        if node.module:
            # استخراج جميع أجزاء اسم الوحدة النمطية
            parts = node.module.split(".")
            for i in range(1, len(parts) + 1):
                module_name = ".".join(parts[:i])
                import_type = ImportType.RELATIVE if node.level > 0 else ImportType.FROM_IMPORT
                import_info = (module_name, import_type, node.module, None, node.lineno)
                self.imports.add(import_info)
                self.import_lines[module_name] = node.lineno
        self.generic_visit(node)
        
    def visit_Call(self, node):
        self._detect_dynamic_imports(node)
        self._record_function_calls(node)
        self.generic_visit(node)
    
    def visit_Try(self, node):
        # Detect try-except import patterns
        for handler in node.handlers:
            if isinstance(handler, ast.ExceptHandler):
                for item in node.body:
                    if isinstance(item, ast.Import) or isinstance(item, ast.ImportFrom):
                        for alias in (item.names if isinstance(item, ast.Import) else [ast.alias(name=item.module, asname=None)]):
                            parts = alias.name.split(".")
                            for i in range(1, len(parts) + 1):
                                module_name = ".".join(parts[:i])
                                import_info = (module_name, ImportType.TRY_EXCEPT, alias.name, None, item.lineno)
                                self.imports.add(import_info)
                                self.import_lines[module_name] = item.lineno
        self.generic_visit(node)
    
    def visit_If(self, node):
        # Detect conditional imports
        for item in node.body:
            if isinstance(item, (ast.Import, ast.ImportFrom)):
                for alias in (item.names if isinstance(item, ast.Import) else [ast.alias(name=item.module, asname=None)]):
                    parts = alias.name.split(".")
                    for i in range(1, len(parts) + 1):
                        module_name = ".".join(parts[:i])
                        import_info = (module_name, ImportType.CONDITIONAL, alias.name, None, item.lineno)
                        self.imports.add(import_info)
                        self.import_lines[module_name] = item.lineno
        self.generic_visit(node)
    
    def _detect_dynamic_imports(self, node):
        dynamic_patterns = [
            (["__import__"], 0),
            (["importlib", "import_module"], 0),
            (["importlib", "util", "find_spec"], 0),
            (["pkgutil", "find_loader"], 0),
            (["pkg_resources", "require"], 0),
            (["importlib", "reload"], 0),
        ]
        
        for pattern, arg_index in dynamic_patterns:
            if self._matches_pattern(node, pattern) and len(node.args) > arg_index:
                arg = node.args[arg_index]
                if isinstance(arg, ast.Str):
                    module_name = arg.s.split(".")[0]
                    import_info = (module_name, ImportType.DYNAMIC, arg.s, None, node.lineno)
                    self.dynamic_imports.add(import_info)
                    self.import_lines[module_name] = node.lineno
                elif isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    module_name = arg.value.split(".")[0]
                    import_info = (module_name, ImportType.DYNAMIC, arg.value, None, node.lineno)
                    self.dynamic_imports.add(import_info)
                    self.import_lines[module_name] = node.lineno

    
    def _record_function_calls(self, node):
        if isinstance(node.func, ast.Name):
            self.function_calls.add(node.func.id)
        elif isinstance(node.func, ast.Attribute):
            self.function_calls.add(node.func.attr)
    
    def _matches_pattern(self, node, pattern):
        current = node.func
        for part in reversed(pattern):
            if isinstance(current, ast.Attribute) and current.attr == part:
                current = current.value
            elif isinstance(current, ast.Name) and current.id == part:
                return True
            else:
                return False
        return isinstance(current, ast.Name)






