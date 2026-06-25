"""
C static analyzer using ANTLR4 visitor pattern.

Rules:
  C001 - Function name not snake_case
  C002 - Too many parameters (> 6)
  C003 - Use of dangerous function
  C004 - Missing return statement in non-void function
  C005 - Empty if/else body
  C006 - Global variable detected
  C007 - Magic number used directly
  C008 - Nested function depth too high
  C009 - Variable declared far from use
  C010 - switch without default case
  C011 - Variable used before declaration
"""

import re
import sys
import os
from typing import List, Set

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from core.models import Violation, Severity
from generated.c.CVisitor import CVisitor
from generated.c.CParser import CParser
from antlr4 import TerminalNode


DANGEROUS_FUNCTIONS: Set[str] = {
    "gets", "strcpy", "strcat", "sprintf", "vsprintf",
    "scanf", "sscanf", "fscanf",
}

SAFE_MAGIC_VALUES = {0, 1, -1, 2}

SNAKE_RE = re.compile(r'^[a-z_][a-z0-9_]*$')


class CAnalyzer(CVisitor):

    def __init__(self):

        self.violations: List[Violation] = []

        self._in_function: bool = False
        self._function_name: str = ""
        self._function_return_type: str = ""
        self._has_return: bool = False

        self._nesting_depth: int = 0
        self._switch_stack: List[bool] = []

        # Variable tracking
        self.declared_variables = set()
        self.used_variables = []

    # ================================================================
    # Helper
    # ================================================================

    def _add(
        self,
        rule: str,
        message: str,
        line: int,
        severity: Severity = Severity.WARNING,
        col: int = None
    ):

        self.violations.append(
            Violation(
                rule,
                message,
                line,
                severity,
                col,
                language="c"
            )
        )

    def _get_all_text(self, ctx):

        if isinstance(ctx, TerminalNode):
            return ctx.getText()

        parts = []

        for i in range(ctx.getChildCount()):
            parts.append(self._get_all_text(ctx.getChild(i)))

        return "".join(parts)

    def _get_return_type(self, ctx):

        specs = ctx.declarationSpecifiers()

        if specs:
            return specs.getText()

        return ""

    # ================================================================
    # C001 / C004 / C008
    # ================================================================

    def visitFunctionDefinition(
        self,
        ctx: CParser.FunctionDefinitionContext
    ):

        declarator = ctx.declarator()

        direct = declarator.directDeclarator() if declarator else None

        func_name = ""

        if direct:

            node = direct

            while node is not None:

                inner = None

                for i in range(node.getChildCount()):

                    child = node.getChild(i)

                    if (
                        hasattr(child, 'getRuleIndex')
                        and child.getRuleIndex()
                        == CParser.RULE_directDeclarator
                    ):
                        inner = child
                        break

                if inner is None:

                    for i in range(node.getChildCount()):

                        child = node.getChild(i)

                        if isinstance(child, TerminalNode):

                            txt = child.getText()

                            if (
                                re.match(r'^[a-zA-Z_]\w*$', txt)
                                and txt not in (
                                    'void', 'int', 'char',
                                    'float', 'double',
                                    'long', 'short',
                                    'unsigned', 'signed'
                                )
                            ):
                                func_name = txt

                    break

                node = inner

        # C001
        if (
            func_name
            and not SNAKE_RE.match(func_name)
            and func_name != "main"
        ):

            self._add(
                "C001",
                f"'{func_name}' — use snake_case for function names",
                ctx.start.line
            )

        prev_in_fn = self._in_function
        prev_fn_name = self._function_name
        prev_ret_type = self._function_return_type
        prev_has_ret = self._has_return

        self._in_function = True
        self._function_name = func_name
        self._function_return_type = self._get_return_type(ctx)
        self._has_return = False

        prev_depth = self._nesting_depth
        self._nesting_depth = 0

        self.visitChildren(ctx)

        # C004
        ret_type = self._function_return_type

        if (
            self._in_function
            and not self._has_return
            and "void" not in ret_type
            and ret_type != ""
            and func_name not in ("main",)
        ):

            self._add(
                "C004",
                f"'{func_name}' ({ret_type}) looks like it's missing a return",
                ctx.start.line
            )

        self._in_function = prev_in_fn
        self._function_name = prev_fn_name
        self._function_return_type = prev_ret_type
        self._has_return = prev_has_ret

        self._nesting_depth = prev_depth

        return None

    # ================================================================
    # C002
    # ================================================================

    def visitParameterList(
        self,
        ctx: CParser.ParameterListContext
    ):

        count = sum(
            1 for i in range(ctx.getChildCount())
            if hasattr(ctx.getChild(i), 'getRuleIndex')
            and ctx.getChild(i).getRuleIndex()
            == CParser.RULE_parameterDeclaration
        )

        if count > 6:

            self._add(
                "C002",
                f"too many parameters ({count}), try to keep it under 6",
                ctx.start.line
            )

        return self.visitChildren(ctx)

    # ================================================================
    # C003
    # ================================================================

    def visitPostfixExpression(
        self,
        ctx: CParser.PostfixExpressionContext
    ):

        primary = ctx.primaryExpression()

        if primary:

            for i in range(primary.getChildCount()):

                child = primary.getChild(i)

                if isinstance(child, TerminalNode):

                    name = child.getText()

                    if name in DANGEROUS_FUNCTIONS:

                        self._add(
                            "C003",
                            f"'{name}()' is unsafe — use safer alternatives",
                            ctx.start.line,
                            Severity.ERROR
                        )

        return self.visitChildren(ctx)

    # ================================================================
    # C004 helper
    # ================================================================

    def visitJumpStatement(
        self,
        ctx: CParser.JumpStatementContext
    ):

        text = ctx.getText()

        if text.startswith("return"):
            self._has_return = True

        return self.visitChildren(ctx)

    # ================================================================
    # C005 / C010
    # ================================================================

    def visitSelectionStatement(
        self,
        ctx: CParser.SelectionStatementContext
    ):

        for i in range(ctx.getChildCount()):

            child = ctx.getChild(i)

            if hasattr(child, 'getRuleIndex'):

                if (
                    child.getRuleIndex()
                    == CParser.RULE_compoundStatement
                ):

                    if child.getChildCount() == 2:

                        self._add(
                            "C005",
                            "empty if/else body",
                            child.start.line
                        )

        # switch check
        if ctx.getChildCount() > 0:

            first = ctx.getChild(0)

            if (
                isinstance(first, TerminalNode)
                and first.getText() == "switch"
            ):

                self._switch_stack.append(False)

                self.visitChildren(ctx)

                has_default = self._switch_stack.pop()

                if not has_default:

                    self._add(
                        "C010",
                        "switch has no default case",
                        ctx.start.line
                    )

                return None

        return self.visitChildren(ctx)

    # ================================================================
    # C010 helper
    # ================================================================

    def visitLabeledStatement(
        self,
        ctx: CParser.LabeledStatementContext
    ):

        for i in range(ctx.getChildCount()):

            child = ctx.getChild(i)

            if (
                isinstance(child, TerminalNode)
                and child.getText() == "default"
            ):

                if self._switch_stack:
                    self._switch_stack[-1] = True

        return self.visitChildren(ctx)

    # ================================================================
    # C006
    # ================================================================

    def visitDeclaration(
        self,
        ctx: CParser.DeclarationContext
    ):

        # Global variable detection
        if not self._in_function:

            specs_text = (
                ctx.declarationSpecifiers().getText()
                if ctx.declarationSpecifiers()
                else ""
            )

            if (
                "typedef" not in specs_text
                and "extern" not in specs_text
            ):

                init_list = ctx.initDeclaratorList()

                if init_list:

                    self._add(
                        "C006",
                        "global variable detected",
                        ctx.start.line,
                        Severity.INFO
                    )

        # Variable declaration tracking
        text = ctx.getText()

        matches = re.findall(
            r'(?:int|float|double|char|long|short)\s+([a-zA-Z_][a-zA-Z0-9_]*)',
            text
        )

        for var in matches:
            self.declared_variables.add(var)

        return self.visitChildren(ctx)

    # ================================================================
    # C007 + Variable Usage
    # ================================================================

    def visitPrimaryExpression(
        self,
        ctx: CParser.PrimaryExpressionContext
    ):

        for i in range(ctx.getChildCount()):

            child = ctx.getChild(i)

            if isinstance(child, TerminalNode):

                text = child.getText()

                # Variable usage tracking
                if re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', text):

                    keywords = {
                        'if', 'else', 'while', 'for',
                        'return', 'switch', 'case',
                        'break', 'continue'
                    }

                    if text not in keywords:

                        self.used_variables.append(
                            (text, child.symbol.line)
                        )

                # Magic number check
                token_type = child.symbol.type

                if token_type == CParser.Constant:

                    try:

                        val = int(text, 0)

                        if val not in SAFE_MAGIC_VALUES:

                            self._add(
                                "C007",
                                f"magic number '{text}'",
                                child.symbol.line,
                                Severity.INFO
                            )

                    except ValueError:
                        pass

        return self.visitChildren(ctx)

    # ================================================================
    # C008
    # ================================================================

    def visitCompoundStatement(
        self,
        ctx: CParser.CompoundStatementContext
    ):

        self._nesting_depth += 1

        if self._nesting_depth > 3:

            self._add(
                "C008",
                f"nesting too deep (depth {self._nesting_depth})",
                ctx.start.line,
                Severity.WARNING
            )

        self.visitChildren(ctx)

        self._nesting_depth -= 1

        return None

    # ================================================================
    # C011
    # ================================================================

    def check_undefined_variables(self):

        for var, line in self.used_variables:

            if var not in self.declared_variables:

                self._add(
                    "C011",
                    f"'{var}' used before declaration",
                    line,
                    Severity.ERROR
                )