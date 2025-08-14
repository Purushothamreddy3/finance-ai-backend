import os
from flask import Flask, request, jsonify
from dotenv import load_dotenv
import requests
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# … inside categorize_expense():
resp = requests.post(
    url,
    headers=headers,
    json=payload,
    verify=False
)

# Load .env
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))
AI_KEY = os.getenv("GOOGLE_AI_API_KEY")
if not AI_KEY:
    raise RuntimeError("Missing GOOGLE_AI_API_KEY in .env")

app = Flask(__name__)

@app.route("/", methods=["GET"])
def health_check():
    return jsonify(status="healthy", message="Finance AI API is running!")

@app.route("/categorize-expense", methods=["POST"])
def categorize_expense():
    data = request.get_json()
    description = data.get("description", "")
    amount = data.get("amount", 0.0)

    prompt = (
        f"Categorize this expense: \"{description}\" costing ${amount:.2f}\n"
        "Possible categories: Food, Transport, Entertainment, Healthcare, Shopping, Bills\n"
        "Respond with JSON: {\"category\": \"<Category>\", \"confidence\": <0.0-1.0>}"
    )
    url = "https://api.generativelanguage.googleapis.com/v1beta2/models/text-bison-001:generateText"
    headers = {"Authorization": f"Bearer {AI_KEY}"}
    payload = {"prompt": {"text": prompt}, "temperature": 0.2, "maxOutputTokens": 256}
    resp = requests.post(url, headers=headers, json=payload)
    if resp.status_code != 200:
        return jsonify(error="AI service error"), 502

    try:
        result = resp.json()["candidates"][0]["output"]
        result_dict = eval(result)
    except Exception:
        return jsonify(error="Invalid AI response format"), 500

    return jsonify(
        description=description,
        amount=amount,
        category=result_dict.get("category", "Unknown"),
        confidence=result_dict.get("confidence", 0.0),
    )

if __name__ == "__main__":
    app.run()
