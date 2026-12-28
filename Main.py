import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "status": "online",
        "name": "Roblox Talk AI"
    })

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = data.get("message", "")

    if not isinstance(message, str) or not message.strip():
        return jsonify({"error": "Message required"}), 400

    if len(message) > 2000:
        return jsonify({"error": "Message too long"}), 400

    if not GROQ_API_KEY:
        return jsonify({"error": "AI key not configured"}), 503

    try:
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "llama-3.3-70b-versatile",
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a friendly Roblox chatbot. Only chat with users. Be helpful and concise."
                    },
                    {
                        "role": "user",
                        "content": message
                    }
                ],
                "max_tokens": 300
            },
            timeout=30
        )

        response.raise_for_status()
        result = response.json()

        return jsonify({
            "reply": result["choices"][0]["message"]["content"]
        })

    except requests.RequestException:
        return jsonify({"error": "AI service unavailable"}), 502

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
