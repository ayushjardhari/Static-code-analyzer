# Alias — analyzer imports CVisitor but ANTLR generates CParserVisitor
from generated.c.CParserVisitor import CParserVisitor as CVisitor

__all__ = ["CVisitor"]
