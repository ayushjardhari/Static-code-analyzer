"""
Runner: parses source files with ANTLR4 and dispatches to the correct analyzer.
"""

import io
import os
import sys
import contextlib
from typing import List


@contextlib.contextmanager
def _suppress_antlr_version_warning():
    """ANTLR prints version-mismatch warnings to stderr; suppress them."""
    old_err = sys.stderr
    sys.stderr = io.StringIO()
    try:
        yield
    finally:
        captured = sys.stderr.getvalue()
        sys.stderr = old_err
        # Re-emit anything that isn't the known harmless warning
        for line in captured.splitlines():
            if "ANTLR runtime and generated code versions disagree" not in line:
                print(line, file=sys.stderr)

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from core.models import Violation


# ------------------------------------------------------------------ Python
def analyze_python(filepath: str) -> List[Violation]:
    try:
        from antlr4 import FileStream, CommonTokenStream
        from generated.python3.Python3Lexer  import Python3Lexer
        from generated.python3.Python3Parser import Python3Parser
        from analyzers.python_analyzer import PythonAnalyzer

        input_stream = FileStream(filepath, encoding="utf-8")
        lexer        = Python3Lexer(input_stream)
        stream       = CommonTokenStream(lexer)
        parser       = Python3Parser(stream)
        from core.error_listener import AnalyzerErrorListener

        error_listener = AnalyzerErrorListener("python")

        parser.removeErrorListeners()
        parser.addErrorListener(error_listener)

        tree = parser.file_input()

        analyzer = PythonAnalyzer()
        analyzer.visit(tree)
        analyzer.check_unused_variables()
        analyzer.check_undefined_variables()
        return   error_listener.violations + analyzer.violations

    except ImportError as e:
        print(f"[ERROR] Missing module: {e}")
        print("        Run: pip install antlr4-python3-runtime==4.13.1")
        return []
    except Exception as e:
        print(f"[ERROR] Failed to analyze {filepath}: {e}")
        return []


# ------------------------------------------------------------------ C
def analyze_c(filepath: str) -> List[Violation]:
    try:
        with _suppress_antlr_version_warning():
            from antlr4 import FileStream, CommonTokenStream
            from generated.c.CLexer  import CLexer
            from generated.c.CParser import CParser
            from analyzers.c_analyzer import CAnalyzer

        input_stream = FileStream(filepath, encoding="utf-8")
        lexer        = CLexer(input_stream)
        stream       = CommonTokenStream(lexer)
        parser       = CParser(stream)
        from core.error_listener import AnalyzerErrorListener

        error_listener = AnalyzerErrorListener("c")

        parser.removeErrorListeners()
        parser.addErrorListener(error_listener)

        tree = parser.compilationUnit()

        analyzer = CAnalyzer()
        analyzer.visit(tree)
        analyzer.check_undefined_variables()
        return error_listener.violations + analyzer.violations

    except ImportError as e:
        print(f"[ERROR] Missing module: {e}")
        print("        Run: pip install antlr4-python3-runtime==4.13.1")
        return []
    except Exception as e:
        print(f"[ERROR] Failed to analyze {filepath}: {e}")
        return []


# ------------------------------------------------------------------ Dispatch
def analyze_file(filepath: str) -> List[Violation]:
    ext = os.path.splitext(filepath)[1].lower()
    if ext == ".py":
        return analyze_python(filepath)
    elif ext == ".c" or ext == ".h":
        return analyze_c(filepath)
    else:
        raise ValueError(f"Unsupported file type: '{ext}'. Supported: .py  .c  .h")
