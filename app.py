import time

from flask import Flask, jsonify, render_template, request
from google.genai import errors
from pydantic import ValidationError
from werkzeug.exceptions import RequestEntityTooLarge
import httpx2

from ai_engine import analyze_email
from validators import validate_email_input


app = Flask(__name__)

# Limit incoming request size to 256 KB.
app.config["MAX_CONTENT_LENGTH"] = 256 * 1024


def error_response(message, status_code):
    """Return a consistent JSON error response."""
    return jsonify({
        "success": False,
        "error": message
    }), status_code


@app.route("/", methods=["GET"])
def index():
    """Render the Creator Intelligence interface."""
    return render_template("index.html")


@app.route("/api/health", methods=["GET"])
def health():
    """Check whether the application is running."""
    return jsonify({
        "status": "healthy",
        "application": "Creator Intelligence"
    })


@app.route("/api/analyze", methods=["POST"])
def analyze():
    """Analyze an incoming brand email."""

    if not request.is_json:
        return error_response(
            "Request must contain JSON data.", 415
        )

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return error_response(
            "Invalid JSON request.", 400
        )

    # Validate user input before calling Gemini.
    try:
        subject, sender, body = validate_email_input(
            data.get("subject", ""),
            data.get("sender", ""),
            data.get("body", "")
        )

    except ValueError as error:
        return error_response(str(error), 400)

    start_time = time.perf_counter()

    try:
        result = analyze_email(
            subject=subject,
            sender=sender,
            body=body
        )

        elapsed = time.perf_counter() - start_time

        return jsonify({
            "success": True,
            "processing_time": round(elapsed, 2),
            "analysis": result.model_dump(mode="json")
        })

    except errors.APIError as error:
        code = error.code

        app.logger.warning(
            "Gemini API request failed. Status: %s", code
        )

        if code == 429:
            return error_response(
                "AI service rate limit reached. "
                "Please try again later.", 429
            )

        if code in (500, 502, 503, 504):
            return error_response(
                "AI service is temporarily unavailable. "
                "Please try again later.", 503
            )

        if code in (401, 403, 404):
            return error_response(
                "AI service configuration error.", 500
            )

        return error_response(
            "Unable to complete AI analysis.", 502
        )

    except (TimeoutError, httpx2.TimeoutException):
        app.logger.warning("AI request timed out.")

        return error_response(
            "AI analysis timed out. Please try again.", 504
        )

    except (ValidationError, ValueError):
        app.logger.warning(
            "AI response failed output validation."
        )

        return error_response(
            "AI returned an invalid response. "
            "Please try again.", 502
        )

    except Exception as error:
        app.logger.error(
            "Unexpected analysis error: %s",
            type(error).__name__
        )

        return error_response(
            "An unexpected error occurred.", 500
        )


@app.errorhandler(RequestEntityTooLarge)
def handle_large_request(error):
    """Handle oversized HTTP requests."""
    return error_response(
        "Request is too large.", 413
    )


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
