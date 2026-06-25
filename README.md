# Static Analyzer — Python & C (ANTLR4)

A static code analyzer for **Python** and **C** built with ANTLR4 visitor patterns,
with a web frontend served by Flask.

## Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the web frontend
```bash
python server.py
# Open http://localhost:5050
```

### 3. Use the CLI
```bash
python main.py samples/bad_python.py
python main.py samples/bad_c.c
python main.py myfile.py --format json
```

---

## Project Structure

```
static-analyzer-v2/
├── main.py                    ← CLI entry point
├── server.py                  ← Flask web server
├── requirements.txt
├── core/
│   ├── models.py              ← Violation / Severity dataclasses
│   ├── runner.py              ← Dispatches .py / .c to the right analyzer
│   └── report.py             ← Text + JSON report output
├── analyzers/
│   ├── python_analyzer.py    ← ANTLR4 visitor for Python (PY001–PY006)
│   └── c_analyzer.py         ← ANTLR4 visitor for C (C001–C010)
├── generated/
│   ├── python3/               ← ANTLR-generated Python3 lexer/parser
│   └── c/                     ← ANTLR-generated C lexer/parser
├── grammars/
│   ├── C.g4                   ← C grammar (ANTLR4)
│   ├── Python3Lexer.g4
│   └── Python3Parser.g4
├── samples/
│   ├── bad_python.py
│   └── bad_c.c
└── frontend/
    └── index.html             ← Single-page web UI
```

---

## Rules

### Python
| Rule  | Severity | Description |
|-------|----------|-------------|
| PY001 | WARNING  | Function name not `snake_case` |
| PY002 | WARNING  | More than 5 parameters |
| PY003 | ERROR    | Bare `except:` clause |
| PY004 | WARNING  | Ambiguous variable name (`l`, `O`, `I`) |
| PY005 | WARNING  | Variable assigned but never used |
| PY006 | WARNING  | Variable used but never defined |

### C
| Rule  | Severity | Description |
|-------|----------|-------------|
| C001  | WARNING  | Function name not `snake_case` |
| C002  | WARNING  | More than 6 parameters |
| C003  | ERROR    | Dangerous function (`gets`, `strcpy`, `sprintf`…) |
| C004  | WARNING  | Non-void function missing return statement |
| C005  | WARNING  | Empty `if`/`else` body |
| C006  | INFO     | Global variable detected |
| C007  | INFO     | Magic number — define a named constant |
| C008  | WARNING  | Nesting depth exceeds 3 levels |
| C010  | WARNING  | `switch` missing `default` case |

---

## Regenerating the Parsers

You need the ANTLR 4.13.1 jar and Java 11+.

```bash
# C grammar
java -jar antlr-4.13.1-complete.jar -Dlanguage=Python3 -visitor -o generated/c grammars/C.g4

# Python3 grammar
java -jar antlr-4.13.1-complete.jar -Dlanguage=Python3 -visitor \
     -lib generated/python3 -o generated/python3 \
     grammars/Python3Lexer.g4 grammars/Python3Parser.g4
```
