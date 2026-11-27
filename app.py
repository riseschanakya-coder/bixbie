import os

from flask import Flask, jsonify, render_template, request
from dotenv import load_dotenv

from assistant import create_assistant
from commands import handle_command

load_dotenv()

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024
assistant = create_assistant()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()
    if not message:
        return jsonify({"error": "Please enter a message."}), 400

    response = handle_command(message)
    if response is not None:
        return jsonify({"reply": response})

    return jsonify({"reply": assistant.chat(message)})


@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "mode": assistant.mode})


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=os.getenv("FLASK_DEBUG", "0") == "1")
