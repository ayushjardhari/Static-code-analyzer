"""
Python static analyzer using ANTLR4 visitor pattern.

Rules:
  PY001 - Function name not snake_case
  PY002 - Too many parameters (> 5)
  PY003 - Bare except clause
  PY004 - Ambiguous variable name (l, O, I)
  PY005 - Variable assigned but never used
  PY006 - Variable used but never defined
"""

import re
import sys
import os
from typing import List

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from core.models import Violation, Severity
from generated.python3.Python3Visitor import Python3Visitor
from generated.python3.Python3Parser import Python3Parser

BUILTINS = {
    "print", "len", "range", "int", "str", "float", "list", "dict", "set",
    "tuple", "bool", "type", "isinstance", "hasattr", "getattr", "setattr",
    "enumerate", "zip", "map", "filter", "sorted", "reversed", "sum", "min",
    "max", "abs", "round", "open", "input", "super", "object", "None",
    "True", "False", "self", "cls", "Exception", "ValueError", "TypeError",
    "KeyError", "IndexError", "AttributeError", "NotImplementedError",
    "StopIteration", "RuntimeError", "OSError", "IOError", "FileNotFoundError",
}

AMBIGUOUS_NAMES = {"l", "O", "I"}


class PythonAnalyzer(Python3Visitor):

    def __init__(self):
        self.violations: List[Violation] = []
        self.assigned_vars: dict = {}   # var_name -> line
        self.used_vars: dict = {}       # var_name -> line

    def _add(self, rule: str, message: str, line: int,
             severity: Severity = Severity.WARNING, col: int = None):
        v = Violation(rule, message, line, severity, col, language="python")
        self.violations.append(v)

    # ------------------------------------------------------------------ PY001
    def visitFuncdef(self, ctx):
        name = ctx.name().getText()

        if not re.match(r'^[a-z_][a-z0-9_]*$', name):
            self._add("PY001",
                      f"'{name}' — use snake_case for function names",
                      ctx.start.line)

        # Register parameters so they aren't flagged as undefined
        params_ctx = ctx.parameters()
        if params_ctx:
            typed_args = params_ctx.typedargslist()
            if typed_args:
                for child in typed_args.getChildren():
                    try:
                        if child.getRuleIndex() == Python3Parser.RULE_tfpdef:
                            param_name = child.getChild(0).getText()
                            self.assigned_vars[param_name] = ctx.start.line
                    except Exception:
                        pass

        return super().visitChildren(ctx)

    # ------------------------------------------------------------------ PY002
    def visitTypedargslist(self, ctx):
        from antlr4 import TerminalNode

        typed_params = [
            c for c in ctx.children
            if hasattr(c, 'getRuleIndex')
            and c.getRuleIndex() == Python3Parser.RULE_tfpdef
        ]
        bare_params = [
            c for c in ctx.children
            if isinstance(c, TerminalNode)
            and c.symbol.type == Python3Parser.NAME
        ]
        total = len(typed_params) + len(bare_params)

        if total > 5:
            self._add("PY002",
                      f"too many parameters ({total}), try to keep it under 5",
                      ctx.start.line)

        return super().visitChildren(ctx)

    # ------------------------------------------------------------------ PY003
    def visitExcept_clause(self, ctx):
        if ctx.getChildCount() == 1:   # just 'except' with no type
            self._add("PY003",
                      "bare except: will swallow everything — add an exception type",
                      ctx.start.line, Severity.ERROR)
        return super().visitChildren(ctx)

    # ------------------------------------------------------------------ PY004 + variable tracking
    def visitExpr_stmt(self, ctx):
        from antlr4 import TerminalNode

        lhs_node = None

        if "=" in ctx.getText():
            lhs_node = ctx.getChild(0)

            def extract_names(node):
                names = []
                if isinstance(node, TerminalNode):
                    if node.symbol.type == Python3Parser.NAME:
                        names.append((node.getText(), node.symbol.line))
                else:
                    for i in range(node.getChildCount()):
                        names.extend(extract_names(node.getChild(i)))
                return names

            for var_name, var_line in extract_names(lhs_node):
                self.assigned_vars[var_name] = var_line
                # PY004
                if var_name in AMBIGUOUS_NAMES:
                    self._add("PY004",
                              f"'{var_name}' is hard to read — looks too similar to a digit",
                              var_line)

        # Track usage on the right-hand side
        def walk(node):
            if node is lhs_node:
                return
            if isinstance(node, TerminalNode):
                if node.symbol.type == Python3Parser.NAME:
                    name = node.getText()
                    if name not in BUILTINS:
                        self.used_vars[name] = node.symbol.line
            else:
                for i in range(node.getChildCount()):
                    walk(node.getChild(i))

        walk(ctx)
        return None

    def visitReturn_stmt(self, ctx):
        from antlr4 import TerminalNode

        def walk(node):
            if isinstance(node, TerminalNode):
                if node.symbol.type == Python3Parser.NAME:
                    name = node.getText()
                    if name not in BUILTINS:
                        self.used_vars[name] = node.symbol.line
            else:
                for i in range(node.getChildCount()):
                    walk(node.getChild(i))

        walk(ctx)
        return None

    # ------------------------------------------------------------------ PY005 / PY006
    def check_unused_variables(self):
        for var, line in self.assigned_vars.items():
            if var not in self.used_vars and var not in BUILTINS:
                self._add("PY005",
                          f"'{var}' is never used after assignment",
                          line)

    def check_undefined_variables(self):
        for var, line in self.used_vars.items():
            if var not in self.assigned_vars and var not in BUILTINS:
                self._add("PY006",
                          f"'{var}' used but never defined",
                          line)