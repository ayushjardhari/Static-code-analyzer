from antlr4.error.ErrorListener import ErrorListener

from core.models import Violation, Severity


class AnalyzerErrorListener(ErrorListener):

    def __init__(self, language="unknown"):

        super().__init__()

        self.language = language
        self.violations = []

    def syntaxError(
        self,
        recognizer,
        offendingSymbol,
        line,
        column,
        msg,
        e
    ):

        self.violations.append(

            Violation(
                rule="SYNTAX",
                message=msg,
                line=line,
                col=column,
                severity=Severity.ERROR,
                language=self.language
            )
        )