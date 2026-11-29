#!/usr/bin/env python3
from urllib.parse import urlparse
from flask import Flask, render_template, request, url_for, redirect, send_from_directory
import requests

app = Flask(__name__)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
        "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "uk-UA,uk;q=0.9,en-US;q=0.8,en;q=0.7",
}


def normalize_url(raw_url: str) -> str:
    cleaned = raw_url.strip()
    if not cleaned:
        return ""
    if not cleaned.startswith(("http://", "https://")):
        cleaned = "https://" + cleaned
    return cleaned


@app.route("/favicon.ico")
def favicon():
    return send_from_directory(app.static_folder, "favicon.ico", mimetype="image/vnd.microsoft.icon")


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/result", methods=["POST", "GET"])
def final():
    if request.method == "POST":
        separator = request.form.get("separator", "")
        content = request.form.get("content", "")
        if separator:
            result = list(set(content.split(separator)))
        else:
            result = list(set(content.split()))
        return render_template("result.html", result=result)
    return redirect(url_for("index"))


@app.route("/join", methods=["POST", "GET"])
def join_text():
    if request.method == "POST":
        content = request.form.get("content", "")
        glue = request.form.get("glue", " ")
        if glue == "":
            glue = " "

        lines = [line.strip() for line in content.splitlines()]
        result = glue.join(line for line in lines if line)

        return render_template("join_result.html", result=result)
    return redirect(url_for("index"))


@app.route("/html", methods=["GET", "POST"])
def extract_html():
    target_url = ""
    html_code = ""
    size_kb = 0.0
    error = None

    if request.method == "POST":
        target_url = normalize_url(request.form.get("url", ""))
        parsed = urlparse(target_url)

        if not target_url or parsed.scheme not in ("http", "https") or not parsed.netloc:
            error = "Введіть коректне посилання на сайт (наприклад, https://example.com)."
        else:
            try:
                resp = requests.get(target_url, headers=HEADERS, timeout=10, allow_redirects=True)
                resp.raise_for_status()
                # Якщо сервер не вказав кодування явно, requests визначає його за заголовками/контентом
                if not resp.encoding or resp.encoding.lower() == "iso-8859-1":
                    resp.encoding = resp.apparent_encoding or "utf-8"
                html_code = resp.text
                size_kb = round(len(html_code.encode("utf-8")) / 1024, 1)
                target_url = resp.url
            except requests.RequestException as exc:
                error = f"Не вдалося завантажити сторінку: {exc}"

    return render_template(
        "html_result.html",
        url=target_url,
        html_code=html_code,
        size_kb=size_kb,
        error=error,
    )


if __name__ == "__main__":
    app.run(debug=True)
