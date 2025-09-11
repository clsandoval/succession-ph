from flask import Flask, request, jsonify
from flask_cors import CORS
from pydantic import ValidationError
from typing import Optional, List, Union, Any
from datetime import datetime
import os
import base64
import tempfile
from dotenv import load_dotenv
from decimal import Decimal
from pydantic import BaseModel
import requests

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Configure CORS
# Allow all origins for maximum flexibility
CORS(
    app,
    origins="*",  # Allow all origins
    methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization", "X-Requested-With"],
    supports_credentials=False,  # Must be False when using origins="*"
)

# Print CORS configuration for debugging
print("CORS configured to allow all origins (*)")

# Import Pydantic models from estate module
from models.estate import (
    WillDocument,
    GrayAreaRule,
    SurvivingSpouse,
    Relatives,
    Property,
    Estate,
    Metadata,
    EstatePlanningPayload,
)

# Import will processing utilities
from utils.will_utils import extract_items

# Import the enhanced WillValidator
from will_validator import WillValidator

# Import intestate calculator
from intestate_calculator import calculate_intestate_shares, Heir
from intestate_calculator import (
    calculate_intestate_shares_with_disqualifications,
)


def _serialize_heir(heir):
    """Recursively serialize a heir object including all descendants"""
    return {
        "name": heir.name,
        "relation": heir.relation,
        "degree": heir.degree,
        "blood": heir.blood,
        "disqualified": heir.disqualified,
        "disqualification_reason": heir.disqualification_reason,
        "descendants": [_serialize_heir(desc) for desc in (heir.descendants or [])],
    }


# Pydantic model for intestate calculation request
class IntestateCalculationRequest(BaseModel):
    net_estate: float
    heirs: List[Heir]


@app.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint"""
    return jsonify(
        {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "service": "succession-tool-backend",
        }
    )


@app.route("/cors-test", methods=["GET", "POST", "OPTIONS"])
def cors_test():
    """Simple CORS test endpoint"""
    return jsonify(
        {
            "status": "success",
            "message": "CORS is working correctly",
            "method": request.method,
            "origin": request.headers.get("Origin", "No origin header"),
            "timestamp": datetime.now().isoformat(),
        }
    )


@app.route("/validate-will", methods=["POST"])
def validate_will():
    """
    Comprehensive will validation using WillValidator class

    Accepts the estate planning payload and performs comprehensive will validation
    according to Philippine Civil Code requirements.
    """
    try:
        # Get JSON data from request
        if not request.is_json:
            return jsonify({"error": "Content-Type must be application/json"}), 400

        json_data = request.get_json()

        if not json_data:
            return jsonify({"error": "No JSON payload provided"}), 400

        # Validate the payload against our Pydantic model
        try:
            validated_payload = EstatePlanningPayload(**json_data)
        except ValidationError as e:
            return (
                jsonify({"error": "Invalid payload format", "details": e.errors()}),
                400,
            )

        # Process will document if present
        pdf_path = None
        if validated_payload.will.fileName and validated_payload.will.file:
            try:
                # Create temporary directory for file processing
                with tempfile.TemporaryDirectory() as temp_dir:
                    # Assume the file is base64 encoded in the payload
                    pdf_filename = validated_payload.will.fileName
                    pdf_path = os.path.join(temp_dir, pdf_filename)

                    # If file is base64 encoded, decode it
                    if isinstance(validated_payload.will.file, str):
                        # Remove data URL prefix if present
                        file_data = validated_payload.will.file
                        if file_data.startswith("data:"):
                            file_data = file_data.split(",", 1)[1]

                        # Decode base64 content
                        pdf_content = base64.b64decode(file_data)

                        # Write to temporary file
                        with open(pdf_path, "wb") as f:
                            f.write(pdf_content)

                        # Create WillValidator instance
                        validator = WillValidator.from_estate_payload(validated_payload)

                        # Perform comprehensive validation
                        validation_report = validator.validate_estate_payload(
                            payload=validated_payload, pdf_path=pdf_path
                        )

                        # Generate JSON report
                        json_report = validator.generate_json_report(validation_report)

                        return (
                            jsonify(
                                {
                                    "status": "success",
                                    "message": "Will validation completed successfully",
                                    "validationReport": validation_report,
                                    "jsonReport": json_report,
                                    "processedAt": datetime.now().isoformat(),
                                }
                            ),
                            200,
                        )

            except Exception as e:
                print(f"Error processing will validation: {str(e)}")
                return (
                    jsonify(
                        {
                            "status": "error",
                            "error_message": f"Failed to validate will: {str(e)}",
                            "processedAt": datetime.now().isoformat(),
                        }
                    ),
                    500,
                )

        else:
            # No will document provided, validate what we can
            validator = WillValidator.from_estate_payload(validated_payload)
            validation_report = validator.validate_estate_payload(
                payload=validated_payload
            )

            return (
                jsonify(
                    {
                        "status": "success",
                        "message": "Estate data validation completed (no will document provided)",
                        "validationReport": validation_report,
                        "processedAt": datetime.now().isoformat(),
                    }
                ),
                200,
            )

    except Exception as e:
        # Log the error (in production, use proper logging)
        print(f"Error processing will validation request: {str(e)}")

        return (
            jsonify(
                {
                    "error": "Internal server error",
                    "message": "An unexpected error occurred during will validation",
                    "details": str(e),
                }
            ),
            500,
        )


@app.route("/process-intestate", methods=["POST"])
def process_intestate():
    """
    Process intestate succession calculation

    Accepts a JSON payload with net estate value and list of heirs,
    calculates intestate succession shares according to Philippine Civil Code.
    """
    try:
        # Get JSON data from request
        if not request.is_json:
            return jsonify({"error": "Content-Type must be application/json"}), 400

        json_data = request.get_json()

        if not json_data:
            return jsonify({"error": "No JSON payload provided"}), 400

        # Validate the payload against our Pydantic model
        try:
            validated_request = IntestateCalculationRequest(**json_data)
        except ValidationError as e:
            return (
                jsonify({"error": "Invalid payload format", "details": e.errors()}),
                400,
            )

        # Convert net estate to Decimal for precise calculation
        net_estate_decimal = Decimal(str(validated_request.net_estate))

        # Calculate intestate shares with recursive disqualification handling
        shares, applied_combination = calculate_intestate_shares_with_disqualifications(
            net_estate_decimal, validated_request.heirs
        )

        # Convert Decimal shares to float for JSON serialization
        shares_float = {name: float(amount) for name, amount in shares.items()}

        # Calculate percentages
        total_amount = sum(shares.values())
        percentages = {}
        if total_amount > 0:
            percentages = {
                name: float((amount / net_estate_decimal) * 100)
                for name, amount in shares.items()
            }

        # Prepare response
        response_data = {
            "status": "success",
            "message": "Intestate succession calculation completed successfully",
            "processedAt": datetime.now().isoformat(),
            "input": {
                "net_estate": validated_request.net_estate,
                "heirs_count": len(validated_request.heirs),
                "heirs": [_serialize_heir(heir) for heir in validated_request.heirs],
            },
            "results": {
                "shares": shares_float,
                "percentages": percentages,
                "total_distributed": float(total_amount),
                "total_percentage": (
                    float((total_amount / net_estate_decimal) * 100)
                    if net_estate_decimal > 0
                    else 0
                ),
                "calculation_valid": abs(
                    float(total_amount) - float(net_estate_decimal)
                )
                < 0.01,
            },
            "applied_combination": {
                "number": applied_combination.number,
                "description": applied_combination.description,
                "applicable_articles": applied_combination.applicable_articles,
                "distribution_rule": applied_combination.distribution_rule,
            },
        }

        return jsonify(response_data), 200

    except Exception as e:
        # Log the error (in production, use proper logging)
        print(f"Error processing intestate calculation: {str(e)}")

        return (
            jsonify(
                {
                    "error": "Internal server error",
                    "message": "An unexpected error occurred while processing the intestate calculation",
                    "details": str(e),
                }
            ),
            500,
        )


# ---------- Payments (Magpie Checkout) ----------
@app.route("/create-checkout-session", methods=["POST"])
def create_checkout_session():
    """Create a Magpie Checkout Session and return { checkoutUrl }."""
    try:
        if request.is_json:
            body_in = request.get_json(silent=True) or {}
        else:
            body_in = {}

        plan = body_in.get("plan", "monthly")  # optional metadata for your use

        secret = os.getenv("MAGPIE_SECRET_KEY")
        api_host = os.getenv(
            "MAGPIE_CHECKOUT_API_HOST", "https://pay.magpie.im/api/v2/"
        )
        domain = os.getenv("DOMAIN", "http://localhost:3000")
        if not secret:
            return jsonify({"error": "Missing MAGPIE_SECRET_KEY on server"}), 500

        # Build the request to Magpie
        checkout_payload = {
            "currency": "php",
            "payment_method_types": ["card", "gcash", "paymaya"],
            "line_items": [
                {
                    "name": f"Succession+ ({plan})",
                    "amount": (
                        99900 if plan == "yearly" else 99900
                    ),  # example amount in centavos
                    "currency": "php",
                    "image": "https://picsum.photos/280/320?random=9",
                    "quantity": 1,
                }
            ],
            "success_url": f"{domain}/upgrade/success",
            "cancel_url": f"{domain}/upgrade",
            "metadata": {"plan": plan},
        }

        auth_header = "Basic " + base64.b64encode(f"{secret}:".encode()).decode()
        url = api_host.rstrip("/") + "/sessions"

        resp = requests.post(
            url,
            json=checkout_payload,
            headers={
                "Authorization": auth_header,
                "Content-Type": "application/json",
            },
            timeout=20,
        )

        if not resp.ok:
            return (
                jsonify({"error": "Failed to create session", "details": resp.text}),
                500,
            )

        data = resp.json()
        checkout_url = data.get("checkoutUrl") or data.get("payment_url")
        if not checkout_url:
            return jsonify({"error": "No checkout URL returned", "raw": data}), 500

        return jsonify({"checkoutUrl": checkout_url}), 200
    except Exception as e:
        return jsonify({"error": "Unexpected error", "details": str(e)}), 500


@app.route("/checkout-session", methods=["GET"])
def get_checkout_session():
    """Retrieve a Checkout Session by ID and return the JSON."""
    try:
        session_id = request.args.get("sessionId")
        if not session_id:
            return jsonify({"error": "Missing sessionId"}), 400

        secret = os.getenv("MAGPIE_SECRET_KEY")
        api_host = os.getenv(
            "MAGPIE_CHECKOUT_API_HOST", "https://pay.magpie.im/api/v2/"
        )
        if not secret:
            return jsonify({"error": "Missing MAGPIE_SECRET_KEY on server"}), 500

        auth_header = "Basic " + base64.b64encode(f"{secret}:".encode()).decode()
        url = api_host.rstrip("/") + f"/sessions/{session_id}"

        resp = requests.get(url, headers={"Authorization": auth_header}, timeout=20)
        if not resp.ok:
            return (
                jsonify({"error": "Failed to retrieve session", "details": resp.text}),
                500,
            )

        return jsonify(resp.json()), 200
    except Exception as e:
        return jsonify({"error": "Unexpected error", "details": str(e)}), 500


# ---------- End Payments ----------


@app.errorhandler(404)
def not_found(error):
    return (
        jsonify(
            {
                "error": "Endpoint not found",
                "message": "The requested endpoint does not exist",
            }
        ),
        404,
    )


@app.errorhandler(405)
def method_not_allowed(error):
    return (
        jsonify(
            {
                "error": "Method not allowed",
                "message": "The HTTP method is not allowed for this endpoint",
            }
        ),
        405,
    )


if __name__ == "__main__":
    # Get port from environment variable or default to 5000
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_ENV") == "development"

    print(f"Starting succession-tool backend on port {port}")
    print(f"Debug mode: {debug}")
    print("Available endpoints:")
    print("  GET  /health  - Health check")
    print("  GET/POST /cors-test - CORS test endpoint")
    print("  POST /process - Process estate planning data")
    print("  POST /validate-will - Comprehensive will validation")
    print("  POST /process-intestate - Process intestate succession calculation")

    app.run(host="0.0.0.0", port=port, debug=debug)
