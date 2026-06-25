# bad_python.py — sample file that triggers multiple Python analysis rules

def MyFunction(a, b, c, d, e, f):   # PY001: not snake_case | PY002: 6 params
    l = a + b                        # PY004: ambiguous variable name 'l'
    try:
        result = l / c
    except:                          # PY003: bare except
        pass
    return result


def good_function(x, y):
    """This function should produce zero violations."""
    try:
        return x / y
    except ZeroDivisionError:
        return 0


def calculate_total(price, tax):
    unused_var = 999               # PY005: assigned but never used
    total = price + tax
    return total


def divide(a, b):
    result = a / b
    return result
