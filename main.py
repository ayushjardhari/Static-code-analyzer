"""
Static Code Analyzer — CLI entry point (Python + C)

Usage:
    python main.py <file.py>               Analyze Python file
    python main.py <file.c>                Analyze C file
    python main.py <file.py> --format json Output as JSON
    python main.py --help
"""

import sys
import os
import argparse

# Ensure we can import from the project root
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.runner import analyze_file
from core.report import generate_report


def parse_args():
    parser = argparse.ArgumentParser(
        description="Static Code Analyzer for Python and C using ANTLR4",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py samples/bad_python.py
  python main.py samples/bad_c.c
  python main.py samples/bad_c.c --format json
  python main.py mycode.py --format text
        """
    )
    parser.add_argument("filepath",
                        help="Path to the source file (.py, .c, or .h)")
    parser.add_argument("--format", choices=["text", "json"], default="text",
                        help="Output format (default: text)")
    return parser.parse_args()


def main():
    args = parse_args()
    filepath = args.filepath

    if not os.path.isfile(filepath):
        print(f"[ERROR] File not found: {filepath}")
        sys.exit(1)

    try:
        violations = analyze_file(filepath)
        generate_report(filepath, violations, fmt=args.format)
    except ValueError as e:
        print(f"[ERROR] {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
