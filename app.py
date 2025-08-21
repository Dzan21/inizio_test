# app.py
# Jednoduchá webová aplikácia: 1 input -> organické výsledky Google (1. strana) -> export JSON/CSV.

import os
import json
import argparse
from flask import Flask, request, render_template, jsonify, make_response
from scraper import fetch_google_results

app = Flask(__name__)

@app.route("/", methods=["GET"])
def index():
    """
    Úvodná stránka s formulárom a výpisom výsledkov.
    """
    q = request.args.get("q", "").strip()
    hl = request.args.get("hl", "cs")
    results, error = [], None

    if q:
        try:
            results = fetch_google_results(q, hl=hl)
        except Exception as e:
            # Užívateľsky prívetivá hláška (napr. consent/429 z Googlu)
            error = f"Nepodařilo se načíst výsledky: {e}"

    return render_template("index.html", q=q, results=results, error=error)

@app.route("/api/search", methods=["GET"])
def api_search():
    """
    Jednoduché JSON API:
      GET /api/search?q=<dotaz>&hl=cs
    Vracia: { query, count, results[] }
    """
    q = request.args.get("q", "").strip()
    if not q:
        return jsonify({"error": "Chybí parametr 'q'."}), 400

    hl = request.args.get("hl", "cs")
    results = fetch_google_results(q, hl=hl)
    return jsonify({"query": q, "count": len(results), "results": results})

@app.route("/download", methods=["GET"])
def download():
    """
    Stiahnutie dát v strojovo čitateľnom formáte:
      /download?format=json&q=<dotaz>
      /download?format=csv&q=<dotaz>
    """
    q = request.args.get("q", "").strip()
    if not q:
        return jsonify({"error": "Chybí parametr 'q'."}), 400

    hl = request.args.get("hl", "cs")
    fmt = request.args.get("format", "json").lower()
    results = fetch_google_results(q, hl=hl)

    if fmt == "json":
        payload = json.dumps(results, ensure_ascii=False, indent=2)
        resp = make_response(payload)
        resp.headers["Content-Type"] = "application/json; charset=utf-8"
        resp.headers["Content-Disposition"] = f"attachment; filename=google_results_{q}.json"
        return resp

    if fmt == "csv":
        from io import StringIO
        import csv
        buf = StringIO()
        writer = csv.DictWriter(buf, fieldnames=["position", "title", "link", "snippet"])
        writer.writeheader()
        for r in results:
            writer.writerow({
                "position": r.get("position", ""),
                "title": r.get("title", ""),
                "link": r.get("link", ""),
                "snippet": r.get("snippet", ""),
            })
        resp = make_response(buf.getvalue())
        resp.headers["Content-Type"] = "text/csv; charset=utf-8"
        resp.headers["Content-Disposition"] = f"attachment; filename=google_results_{q}.csv"
        return resp

    return jsonify({"error": "Nepodporovaný formát. Použijte 'json' nebo 'csv'."}), 400

def _parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--port", type=int, default=int(os.environ.get("PORT", "5000")))
    return p.parse_args()

if __name__ == "__main__":
    args = _parse_args()
    app.run(host="0.0.0.0", port=args.port, debug=True)