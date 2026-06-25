"""
Flask backend for the Static Analyzer web frontend.

Endpoints:
  POST /analyze   — analyze uploaded or pasted code
  GET  /          — serve the single-page frontend
"""

import os
import sys
import tempfile
import json
from flask import Flask, request, jsonify, send_from_directory

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.runner import analyze_file
from core.models import Severity

app = Flask(__name__, static_folder="frontend", static_url_path="")


@app.route("/")
def index():
    return send_from_directory("frontend", "index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json(force=True)
    code    = data.get("code", "")
    language = data.get("language", "python").lower()   # "python" | "c"

    if not code.strip():
        return jsonify({"error": "No code provided"}), 400

    ext = ".py" if language == "python" else ".c"

    # Write to a temp file so ANTLR FileStream can read it
    with tempfile.NamedTemporaryFile(mode="w", suffix=ext,
                                     delete=False, encoding="utf-8") as f:
        f.write(code)
        tmp_path = f.name

    try:
        violations = analyze_file(tmp_path)
    except Exception as e:
        os.unlink(tmp_path)
        return jsonify({"error": str(e)}), 500

    os.unlink(tmp_path)

    result = {
        "language": language,
        "total":    len(violations),
        "errors":   sum(1 for v in violations if v.severity == Severity.ERROR),
        "warnings": sum(1 for v in violations if v.severity == Severity.WARNING),
        "info":     sum(1 for v in violations if v.severity == Severity.INFO),
        "violations": [v.to_dict() for v in sorted(violations, key=lambda x: x.line)],
    }
    return jsonify(result)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5050))
    print(f"Static Analyzer running at http://localhost:{port}")
    app.run(host="0.0.0.0", port=port, debug=False)
