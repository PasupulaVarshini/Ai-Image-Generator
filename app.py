
import os
import base64
import requests

from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")
API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")

MODEL = "@cf/black-forest-labs/flux-1-schnell"

API_URL = (
    f"https://api.cloudflare.com/client/v4/accounts/"
    f"{ACCOUNT_ID}/ai/run/{MODEL}"
)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate_image():

    try:
        data = request.get_json()
        prompt = data.get("prompt", "").strip()

        if not prompt:
            return jsonify({"error": "Please enter an image prompt."}), 400

        if len(prompt) > 2048:
            return jsonify({"error": "Prompt must be under 2048 characters."}), 400

        if not ACCOUNT_ID or not API_TOKEN:
            return jsonify({"error": "API credentials are missing."}), 500

        headers = {
            "Authorization": f"Bearer {API_TOKEN}",
            "Content-Type": "application/json"
        }

        payload = {
            "prompt": prompt
        }

        response = requests.post(
            API_URL,
            headers=headers,
            json=payload,
            timeout=180
        )

        if not response.ok:
            return jsonify({
                "error": "Image generation failed. Please try again."
            }), response.status_code

        content_type = response.headers.get("Content-Type", "")

        if "image/" in content_type:
            image_data = base64.b64encode(response.content).decode("utf-8")
        else:
            result = response.json().get("result", {})
            image_data = result.get("image") if isinstance(result, dict) else result

        if not image_data:
            return jsonify({"error": "No image received from AI."}), 500

        return jsonify({
            "success": True,
            "image": image_data
        })

    except requests.exceptions.Timeout:
        return jsonify({"error": "Request timed out. Please try again."}), 504

    except requests.exceptions.RequestException:
        return jsonify({"error": "Unable to connect to AI service."}), 502

    except Exception:
        app.logger.exception("Image generation error")
        return jsonify({"error": "Something went wrong."}), 500


if __name__ == "__main__":
    app.run(debug=True)
