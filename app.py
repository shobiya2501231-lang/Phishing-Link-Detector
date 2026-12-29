
from flask import Flask, render_template, request
from urllib.parse import urlparse
import ipaddress
import re

app = Flask(__name__)

def check_url(url):

    if not url:
        return None

    if not re.match(r"^https?://", url, re.I):
        url = "http://" + url

    parsed = urlparse(url)
    domain = parsed.hostname

    if not domain:
        return {
            "score": 100,
            "status": "Invalid URL",
            "reasons": ["Invalid URL format"]
        }

    score = 0
    reasons = []

    if parsed.scheme != "https":
        score += 15
        reasons.append("Website does not use HTTPS")

    if len(url) > 75:
        score += 10
        reasons.append("URL is unusually long")

    keywords = [
        "login", "verify", "secure",
        "account", "password", "update"
    ]

    if any(word in url.lower() for word in keywords):
        score += 15
        reasons.append("Suspicious keywords found")

    try:
        ipaddress.ip_address(domain)
        score += 30
        reasons.append("IP address used instead of domain")
    except ValueError:
        pass

    if "@" in parsed.netloc:
        score += 25
        reasons.append("Unusual @ symbol found")

    if domain.count("-") >= 2:
        score += 10
        reasons.append("Multiple hyphens in domain")

    score = min(score, 100)

    if score >= 50:
        status = "Potentially Suspicious"
    elif score >= 25:
        status = "Needs Attention"
    else:
        status = "No Major Warning Signs"

    if not reasons:
        reasons.append("No warning signs detected")

    return {
        "score": score,
        "status": status,
        "reasons": reasons
    }


@app.route("/", methods=["GET", "POST"])
def home():

    result = None
    entered_url = ""

    if request.method == "POST":
        entered_url = request.form.get("url", "").strip()
        result = check_url(entered_url)

    return render_template(
        "index.html",
        result=result,
        entered_url=entered_url
    )


if __name__ == "__main__":
    app.run(debug=True)
