import os
import json
import logging
import smtplib
import ssl
import time
from datetime import datetime, timezone
from email.message import EmailMessage
from functools import wraps
from pathlib import Path
from uuid import uuid4

from dotenv import load_dotenv
from flask import Flask, g, jsonify, request
from flask_cors import CORS
from firebase_admin import firestore
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

try:
    # Works when loaded as package module: backend.app
    from .firestore import db
except ImportError:
    # Works when loaded as top-level module: app
    from firestore import db

DOTENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=DOTENV_PATH, override=False)

app = Flask(__name__)
app.logger.setLevel(logging.INFO)
LOCAL_APPLICANTS_PATH = Path(__file__).resolve().parent / "local_applicants.json"


def _parse_cors_origins():
    raw_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173")
    values = [entry.strip() for entry in raw_origins.split(",")]
    return [entry for entry in values if entry]


def _load_local_applicants():
    if not LOCAL_APPLICANTS_PATH.exists():
        return {}
    try:
        payload = json.loads(LOCAL_APPLICANTS_PATH.read_text(encoding="utf-8"))
        return payload if isinstance(payload, dict) else {}
    except Exception:
        return {}


def _save_local_applicants(applicants):
    LOCAL_APPLICANTS_PATH.write_text(
        json.dumps(applicants, ensure_ascii=True, indent=2),
        encoding="utf-8",
    )


def _local_now_iso():
    return datetime.now(timezone.utc).isoformat()


def _normalize_location_name(name):
    text = str(name or "").strip()
    if text.startswith("El Pueblo Mexican Food & Bar - "):
        return text.replace("El Pueblo Mexican Food & Bar - ", "", 1).strip()
    if text.startswith("El Pueblo Mexican Food - "):
        return text.replace("El Pueblo Mexican Food - ", "", 1).strip()
    return text


def _normalize_location_review_key(location_id, location_name):
    key = str(location_id or "").strip()
    if key:
        return key
    return _normalize_location_name(location_name).lower()


def _application_locations_for_reviews(payload):
    locations = []
    primary_name = _normalize_location_name(payload.get("applyingLocation", ""))
    if primary_name:
        locations.append(
            {
                "key": _normalize_location_review_key(payload.get("locationId", ""), primary_name),
                "id": str(payload.get("locationId", "")).strip(),
                "name": primary_name,
                "address": "",
            }
        )

    for entry in payload.get("additionalApplicationLocations", []):
        if not isinstance(entry, dict):
            continue
        name = _normalize_location_name(entry.get("name", ""))
        if not name:
            continue
        locations.append(
            {
                "key": _normalize_location_review_key(entry.get("id", ""), name),
                "id": str(entry.get("id", "")).strip(),
                "name": name,
                "address": str(entry.get("address", "")).strip(),
            }
        )

    deduped = []
    seen = set()
    for location in locations:
        key = location["key"] or location["name"].lower()
        if key in seen:
            continue
        seen.add(key)
        deduped.append(location)
    return deduped


CORS(
    app,
    resources={r"/api/*": {"origins": _parse_cors_origins()}},
    supports_credentials=True,
)

ADMIN_SESSION_COOKIE = "hiringhub_session"
ADMIN_SESSION_SALT = "hiringhub-admin-session-v1"
ALLOWED_APPLICANT_STATUSES = {"New", "Reviewing", "Interview", "Offer", "Hired", "Rejected"}


def _env_flag(name, default=False):
    raw_value = str(os.getenv(name, str(default))).strip().lower()
    return raw_value in {"1", "true", "yes", "on"}


def _smtp_config():
    return {
        "host": str(os.getenv("SMTP_HOST", "")).strip(),
        "port": int(os.getenv("SMTP_PORT", "587")),
        "username": str(os.getenv("SMTP_USERNAME", "")).strip(),
        "password": str(os.getenv("SMTP_PASSWORD", "")).strip(),
        "from_email": str(os.getenv("SMTP_FROM_EMAIL", "")).strip(),
        "from_name": str(os.getenv("SMTP_FROM_NAME", "El Pueblo Mexican Food")).strip(),
        "reply_to": str(os.getenv("SMTP_REPLY_TO", "")).strip(),
        "use_tls": _env_flag("SMTP_USE_TLS", True),
        "use_ssl": _env_flag("SMTP_USE_SSL", False),
    }


def _hiring_hub_applicants_url():
    return str(
        os.getenv("HIRING_HUB_URL", "https://hub.elpueblomex.com/admin/applicants")
    ).strip()


def _send_application_complete_email(to_email, subject, text_body):
    config = _smtp_config()
    if not config["host"] or not config["from_email"]:
        # SMTP not configured; skip quietly.
        return False

    message = EmailMessage()
    from_name = config["from_name"] or "El Pueblo Mexican Food"
    message["From"] = f"{from_name} <{config['from_email']}>"
    message["To"] = to_email
    message["Subject"] = subject
    if config["reply_to"]:
        message["Reply-To"] = config["reply_to"]
    message.set_content(text_body)

    smtp_timeout_seconds = int(os.getenv("SMTP_TIMEOUT_SECONDS", "20"))

    if config["use_ssl"]:
        with smtplib.SMTP_SSL(
            config["host"],
            config["port"],
            context=ssl.create_default_context(),
            timeout=smtp_timeout_seconds,
        ) as smtp:
            if config["username"] and config["password"]:
                smtp.login(config["username"], config["password"])
            smtp.send_message(message)
        return True

    with smtplib.SMTP(config["host"], config["port"], timeout=smtp_timeout_seconds) as smtp:
        if config["use_tls"]:
            smtp.starttls(context=ssl.create_default_context())
        if config["username"] and config["password"]:
            smtp.login(config["username"], config["password"])
        smtp.send_message(message)
    return True


def _notify_applicant_application_complete(payload, applicant_id):
    email = str(payload.get("email", "")).strip()
    if "@" not in email:
        return False

    first_name = str(payload.get("firstName", "")).strip()
    greeting_name = first_name or "Applicant"
    role = str(payload.get("jobTitle", "")).strip()
    locations = _application_locations_for_notifications(payload)

    role_line = f"Position: {role}\n" if role else ""
    location_lines = ""
    if locations:
        location_lines = "Applied Locations:\n" + "".join(f"- {location['name']}\n" for location in locations) + "\n"

    subject = "We received your application - El Pueblo Mexican Food"
    text_body = (
        f"Hello {greeting_name},\n\n"
        "We received your application to El Pueblo Mexican Food.\n"
        "\n"
        f"{role_line}"
        f"{location_lines}"
        "Our team will review your application and reach out to you soon with next steps.\n\n"
        "Thank you,\n"
        "\n"
        "El Pueblo Mexican Food Hiring Team"
    )

    try:
        _send_application_complete_email(email, subject, text_body)
        return True, ""
    except Exception as exc:
        message = str(exc)
        print(f"[email] Failed to send application completion email: {message}")
        return False, message


def _application_locations_for_notifications(payload):
    locations = []
    primary_name = _normalize_location_name(payload.get("applyingLocation", ""))
    if primary_name:
      locations.append(
          {
              "id": str(payload.get("locationId", "")).strip(),
              "name": primary_name,
              "address": "",
              "notificationEmail": os.getenv("LOCATION_NOTIFICATION_EMAIL", "rob@elpueblomex.com").strip(),
          }
      )

    for entry in payload.get("additionalApplicationLocations", []):
        if not isinstance(entry, dict):
            continue
        name = _normalize_location_name(entry.get("name", ""))
        if not name:
            continue
        locations.append(
            {
                "id": str(entry.get("id", "")).strip(),
                "name": name,
                "address": str(entry.get("address", "")).strip(),
                "notificationEmail": str(
                    entry.get("notificationEmail")
                    or os.getenv("LOCATION_NOTIFICATION_EMAIL", "rob@elpueblomex.com")
                ).strip(),
            }
        )

    deduped = []
    seen = set()
    for location in locations:
        key = location["id"] or location["name"].lower()
        if key in seen:
            continue
        seen.add(key)
        deduped.append(location)
    return deduped


def _notify_locations_application_complete(payload, applicant_id):
    locations = _application_locations_for_notifications(payload)
    if not locations:
        return True, ""

    hiring_hub_url = _hiring_hub_applicants_url()
    applicant_name = str(payload.get("fullName", "")).strip()
    if not applicant_name:
        applicant_name = f"{payload.get('firstName', '')} {payload.get('lastName', '')}".strip() or "Applicant"
    applicant_email = str(payload.get("email", "")).strip()
    applicant_phone = str(payload.get("phone", "")).strip()
    role = str(payload.get("jobTitle", "")).strip()

    errors = []
    for location in locations:
        recipient = location["notificationEmail"]
        if "@" not in recipient:
            continue

        subject = f"New application for the {location['name']} location"
        text_body = (
            f"A new application was completed for the {location['name']} location.\n\n"
            f"Applicant: {applicant_name}\n"
            f"Email: {applicant_email}\n"
            f"Phone: {applicant_phone}\n"
            f"Position: {role}\n\n"
            "View this on the Hiring Hub:\n"
            f"{hiring_hub_url}\n"
        )

        try:
            _send_application_complete_email(recipient, subject, text_body)
        except Exception as exc:
            errors.append(f"{location['name']}: {exc}")

    if errors:
        message = "; ".join(errors)
        print(f"[email] Failed to send location notification email: {message}")
        return False, message
    return True, ""


def _send_completion_email_once(doc_ref, applicant_id):
    snapshot = doc_ref.get()
    if not snapshot.exists:
        return

    payload = snapshot.to_dict() or {}
    applicant_already_sent = bool(payload.get("completionEmailSentAt"))
    locations_already_sent = bool(payload.get("locationNotificationEmailSentAt"))
    if applicant_already_sent and locations_already_sent:
        return {"sent": True, "error": ""}

    retries = max(int(os.getenv("SMTP_SEND_RETRIES", "3")), 1)
    retry_delay_seconds = float(os.getenv("SMTP_RETRY_DELAY_SECONDS", "1.5"))
    applicant_sent_ok = applicant_already_sent
    location_sent_ok = locations_already_sent
    last_error = ""
    if not applicant_already_sent:
        for attempt in range(retries):
            applicant_sent_ok, last_error = _notify_applicant_application_complete(payload, applicant_id)
            if applicant_sent_ok:
                break
            if attempt < retries - 1:
                time.sleep(retry_delay_seconds)

    if not locations_already_sent:
        for attempt in range(retries):
            location_sent_ok, last_error = _notify_locations_application_complete(payload, applicant_id)
            if location_sent_ok:
                break
            if attempt < retries - 1:
                time.sleep(retry_delay_seconds)

    email_updates = {
        "completionEmailLastTriedAt": firestore.SERVER_TIMESTAMP,
    }
    if applicant_sent_ok:
        email_updates["completionEmailSentAt"] = firestore.SERVER_TIMESTAMP
        email_updates["completionEmailError"] = ""
    else:
        email_updates["completionEmailError"] = last_error or "Failed to send completion email"
    if location_sent_ok:
        email_updates["locationNotificationEmailSentAt"] = firestore.SERVER_TIMESTAMP
        email_updates["locationNotificationEmailError"] = ""
    else:
        email_updates["locationNotificationEmailError"] = last_error or "Failed to send location notification email"

    doc_ref.set(email_updates, merge=True)
    return {
        "sent": applicant_sent_ok and location_sent_ok,
        "error": email_updates.get("completionEmailError") or email_updates.get("locationNotificationEmailError", ""),
    }


def _admin_config():
    raw_usernames = os.getenv("ADMIN_USERNAMES", "")
    usernames = [entry.strip().lower() for entry in raw_usernames.split(",") if entry.strip()]
    fallback_username = os.getenv("ADMIN_USERNAME", "").strip()
    if fallback_username and fallback_username not in usernames:
        usernames.append(fallback_username.lower())

    return {
        "usernames": usernames,
        "password": os.getenv("ADMIN_PASSWORD", ""),
        "password_required": _env_flag("ADMIN_PASSWORD_REQUIRED", True),
        "secret": os.getenv("ADMIN_SESSION_SECRET", ""),
        "max_age_seconds": int(os.getenv("ADMIN_SESSION_MAX_AGE_SECONDS", "28800")),
        "cookie_secure": os.getenv("ADMIN_COOKIE_SECURE", "auto").strip().lower(),
        "cookie_samesite": os.getenv("ADMIN_COOKIE_SAMESITE", "Lax"),
    }


def _admin_config_is_ready():
    cfg = _admin_config()
    password_ready = (not cfg["password_required"]) or bool(cfg["password"])
    return bool(cfg["usernames"] and password_ready and cfg["secret"])


def _token_serializer():
    cfg = _admin_config()
    return URLSafeTimedSerializer(cfg["secret"], salt=ADMIN_SESSION_SALT)


def _serialize_for_json(value):
    if isinstance(value, datetime):
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return value.isoformat()
    if isinstance(value, dict):
        return {key: _serialize_for_json(val) for key, val in value.items()}
    if isinstance(value, list):
        return [_serialize_for_json(item) for item in value]
    return value


def _read_admin_from_token(token):
    cfg = _admin_config()
    if not token or not cfg["secret"]:
        return None
    try:
        payload = _token_serializer().loads(token, max_age=cfg["max_age_seconds"])
    except (BadSignature, SignatureExpired):
        return None

    username = str(payload.get("username", "")).strip()
    if not username:
        return None
    return username


def _read_admin_from_request():
    username = _read_admin_from_token(request.cookies.get(ADMIN_SESSION_COOKIE, ""))
    if username:
        return username

    auth_header = request.headers.get("Authorization", "")
    scheme, _, token = auth_header.partition(" ")
    if scheme.lower() != "bearer":
        return None
    return _read_admin_from_token(token.strip())


def _require_admin_auth(view_fn):
    @wraps(view_fn)
    def wrapped(*args, **kwargs):
        if not _admin_config_is_ready():
            return jsonify({"error": "Admin authentication is not configured"}), 500

        username = _read_admin_from_request()
        if not username:
            return jsonify({"error": "Unauthorized"}), 401

        g.admin_username = username
        return view_fn(*args, **kwargs)

    return wrapped


def _build_summary(applicant_id, payload):
    first_name = str(payload.get("firstName", "")).strip()
    last_name = str(payload.get("lastName", "")).strip()
    full_name = f"{first_name} {last_name}".strip()
    if not full_name:
        full_name = "Unknown Applicant"

    applied_locations = []
    primary_location = _normalize_location_name(payload.get("applyingLocation", ""))
    if primary_location:
        applied_locations.append(primary_location)

    for entry in payload.get("additionalApplicationLocations", []):
        if not isinstance(entry, dict):
            continue
        name = _normalize_location_name(entry.get("name", ""))
        if name and name not in applied_locations:
            applied_locations.append(name)

    return {
        "id": applicant_id,
        "fullName": full_name,
        "firstName": first_name,
        "lastName": last_name,
        "email": payload.get("email", ""),
        "phone": payload.get("phone", ""),
        "jobTitle": payload.get("jobTitle", ""),
        "applyingLocation": _normalize_location_name(payload.get("applyingLocation", "")),
        "additionalApplicationLocations": payload.get("additionalApplicationLocations", []),
        "appliedLocations": applied_locations,
        "selectedReviewLocationId": payload.get("selectedReviewLocationId", ""),
        "selectedReviewLocationName": _normalize_location_name(payload.get("selectedReviewLocationName", "")),
        "status": payload.get("status", "New"),
        "createdAt": payload.get("createdAt"),
        "step2Completed": bool(payload.get("step2Completed")),
        "declarationAccepted": bool(payload.get("declarationAccepted")),
    }


@app.route("/api/ping", methods=["GET"])
def ping():
    return jsonify({"message": "pong"})


@app.route("/api/applicants", methods=["POST"])
def create_applicant():
    data = request.get_json(silent=True)

    if not data or not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    created_at_iso = _local_now_iso()
    data["createdAt"] = firestore.SERVER_TIMESTAMP
    if not str(data.get("status", "")).strip():
        data["status"] = "New"
    doc_ref = db.collection("applicants").document()
    try:
        doc_ref.set(data)
        return jsonify({"id": doc_ref.id}), 201
    except Exception as exc:
        applicants = _load_local_applicants()
        applicant_id = uuid4().hex[:20]
        local_record = dict(data)
        local_record["createdAt"] = created_at_iso
        applicants[applicant_id] = local_record
        _save_local_applicants(applicants)
        print(f"[storage] Firestore unavailable, saved applicant {applicant_id} locally: {exc}")
        return jsonify({"id": applicant_id, "storage": "local-fallback"}), 201


@app.route("/api/applicants", methods=["GET"])
def list_applicants():
    try:
        docs = db.collection("applicants").stream()
        results = []

        for doc in docs:
            payload = _serialize_for_json(doc.to_dict() or {})
            payload["id"] = doc.id
            results.append(payload)

        return jsonify(results)
    except Exception:
        applicants = _load_local_applicants()
        results = []
        for applicant_id, payload in applicants.items():
            entry = dict(payload)
            entry["id"] = applicant_id
            results.append(entry)
        return jsonify(results)


@app.route("/api/applicants/<applicant_id>", methods=["PATCH"])
def update_applicant(applicant_id):
    data = request.get_json(silent=True)

    if not data or not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    applicant_id = str(applicant_id).strip()
    if not applicant_id:
        return jsonify({"error": "Applicant ID is required"}), 400

    updates = {}

    has_step_2 = "gender" in data or "ethnicity" in data
    if has_step_2:
        gender = str(data.get("gender", "")).strip()
        ethnicity = str(data.get("ethnicity", "")).strip()
        if not gender or not ethnicity:
            return jsonify({"error": "Both gender and ethnicity are required for Step 2"}), 400

        updates["gender"] = gender
        updates["ethnicity"] = ethnicity
        updates["step2Completed"] = True
        updates["step2CompletedAt"] = firestore.SERVER_TIMESTAMP

    if "declarationAccepted" in data:
        declaration_accepted = bool(data.get("declarationAccepted"))
        if not declaration_accepted:
            return jsonify({"error": "Step 4 declaration must be accepted"}), 400

        updates["declarationAccepted"] = True
        updates["declarationAcceptedAt"] = firestore.SERVER_TIMESTAMP

    location_review_updates = []
    raw_location_review_updates = data.get("locationReviewUpdates")
    if isinstance(raw_location_review_updates, list):
        for entry in raw_location_review_updates:
            if not isinstance(entry, dict):
                continue
            key = _normalize_location_review_key(entry.get("key") or entry.get("id"), entry.get("name", ""))
            status = str(entry.get("status", "")).strip()
            if not key or not status:
                continue
            location_review_updates.append(
                {
                    "key": key,
                    "id": str(entry.get("id", "")).strip(),
                    "name": _normalize_location_name(entry.get("name", "")),
                    "address": str(entry.get("address", "")).strip(),
                    "status": status,
                }
            )

    reject_all = bool(data.get("rejectAll"))
    reject_source_location_id = _normalize_location_review_key(
        data.get("rejectSourceLocationId") or data.get("rejectSourceLocationKey"),
        data.get("rejectSourceLocationName", ""),
    )
    reject_reason = str(data.get("closedReason", "")).strip()
    selected_review_location_id = _normalize_location_review_key(
        data.get("selectedReviewLocationId") or data.get("selectedReviewLocationKey"),
        data.get("selectedReviewLocationName", ""),
    )
    selected_review_location_name = _normalize_location_name(data.get("selectedReviewLocationName", ""))

    if selected_review_location_id and selected_review_location_name:
        updates["selectedReviewLocationId"] = selected_review_location_id
        updates["selectedReviewLocationName"] = selected_review_location_name

    if not updates and not location_review_updates and not reject_all and not selected_review_location_id:
        return jsonify({"error": "No supported fields provided"}), 400

    completion_email = {"sent": False, "error": "", "attempted": False}

    try:
        doc_ref = db.collection("applicants").document(applicant_id)
        snapshot = doc_ref.get()
        if not snapshot.exists:
            return jsonify({"error": "Applicant not found"}), 404

        payload = snapshot.to_dict() or {}

        if location_review_updates or reject_all:
            existing_reviews = payload.get("locationReviews", {})
            location_reviews = dict(existing_reviews) if isinstance(existing_reviews, dict) else {}
            now_marker = firestore.SERVER_TIMESTAMP

            if reject_all:
                for location in _application_locations_for_reviews(payload):
                    review_key = location["key"] or location["name"].lower()
                    existing_review = location_reviews.get(review_key, {})
                    review = dict(existing_review) if isinstance(existing_review, dict) else {}
                    review.update(
                        {
                            "key": review_key,
                            "id": location["id"],
                            "name": location["name"],
                            "address": location["address"],
                            "status": "Rejected",
                            "rejectedAt": now_marker,
                            "updatedAt": now_marker,
                        }
                    )
                    if reject_reason:
                        review["closedReason"] = reject_reason
                    if reject_source_location_id:
                        review["closedByLocationId"] = reject_source_location_id
                    location_reviews[review_key] = review

                updates["status"] = "Rejected"
                updates["rejectedAt"] = now_marker
                updates["closedAt"] = now_marker
                if reject_source_location_id:
                    updates["closedByLocationId"] = reject_source_location_id
                if reject_reason:
                    updates["closedReason"] = reject_reason

            for item in location_review_updates:
                review_key = item["key"] or item["name"].lower()
                existing_review = location_reviews.get(review_key, {})
                review = dict(existing_review) if isinstance(existing_review, dict) else {}
                review.update(
                    {
                        "key": review_key,
                        "id": item["id"],
                        "name": item["name"],
                        "address": item["address"],
                        "status": item["status"],
                        "updatedAt": now_marker,
                    }
                )
                if item["status"] == "Interviewing":
                    review["interviewingAt"] = now_marker
                elif item["status"] == "Offer":
                    review["offeredAt"] = now_marker
                elif item["status"] == "Hired":
                    review["hiredAt"] = now_marker
                location_reviews[review_key] = review

            updates["locationReviews"] = location_reviews

        if selected_review_location_id:
            updates["selectedReviewLocationId"] = selected_review_location_id
            updates["selectedReviewLocationName"] = selected_review_location_name

        updates["updatedAt"] = firestore.SERVER_TIMESTAMP
        doc_ref.set(updates, merge=True)

        # Attempt completion email whenever Step 4 acceptance is submitted.
        # Idempotency is enforced by checking completionEmailSentAt on the applicant doc.
        if "declarationAccepted" in data and bool(data.get("declarationAccepted")):
            completion_email = _send_completion_email_once(doc_ref, applicant_id)
            completion_email["attempted"] = True
    except Exception as exc:
        applicants = _load_local_applicants()
        payload = applicants.get(applicant_id)
        if not payload:
            return jsonify({"error": "Applicant not found"}), 404

        local_updates = dict(updates)
        if location_review_updates or reject_all:
            existing_reviews = payload.get("locationReviews", {})
            location_reviews = dict(existing_reviews) if isinstance(existing_reviews, dict) else {}
            now_iso = _local_now_iso()

            if reject_all:
                for location in _application_locations_for_reviews(payload):
                    review_key = location["key"] or location["name"].lower()
                    existing_review = location_reviews.get(review_key, {})
                    review = dict(existing_review) if isinstance(existing_review, dict) else {}
                    review.update(
                        {
                            "key": review_key,
                            "id": location["id"],
                            "name": location["name"],
                            "address": location["address"],
                            "status": "Rejected",
                            "rejectedAt": now_iso,
                            "updatedAt": now_iso,
                        }
                    )
                    if reject_reason:
                        review["closedReason"] = reject_reason
                    if reject_source_location_id:
                        review["closedByLocationId"] = reject_source_location_id
                    location_reviews[review_key] = review

                local_updates["status"] = "Rejected"
                local_updates["rejectedAt"] = now_iso
                local_updates["closedAt"] = now_iso
                if reject_source_location_id:
                    local_updates["closedByLocationId"] = reject_source_location_id
                if reject_reason:
                    local_updates["closedReason"] = reject_reason

            for item in location_review_updates:
                review_key = item["key"] or item["name"].lower()
                existing_review = location_reviews.get(review_key, {})
                review = dict(existing_review) if isinstance(existing_review, dict) else {}
                review.update(
                    {
                        "key": review_key,
                        "id": item["id"],
                        "name": item["name"],
                        "address": item["address"],
                        "status": item["status"],
                        "updatedAt": now_iso,
                    }
                )
                if item["status"] == "Interviewing":
                    review["interviewingAt"] = now_iso
                elif item["status"] == "Offer":
                    review["offeredAt"] = now_iso
                elif item["status"] == "Hired":
                    review["hiredAt"] = now_iso
                location_reviews[review_key] = review

            local_updates["locationReviews"] = location_reviews

        if selected_review_location_id:
            local_updates["selectedReviewLocationId"] = selected_review_location_id
            local_updates["selectedReviewLocationName"] = selected_review_location_name

        # Replace Firestore sentinel timestamps with concrete ISO strings for local storage.
        now_iso = _local_now_iso()
        for key in ("updatedAt", "step2CompletedAt", "declarationAcceptedAt"):
            if key in local_updates:
                local_updates[key] = now_iso
        local_updates["updatedAt"] = now_iso
        payload.update(local_updates)

        if "declarationAccepted" in data and bool(data.get("declarationAccepted")):
            completion_email["attempted"] = True
            if not payload.get("completionEmailSentAt") or not payload.get("locationNotificationEmailSentAt"):
                applicant_sent_ok = bool(payload.get("completionEmailSentAt"))
                location_sent_ok = bool(payload.get("locationNotificationEmailSentAt"))
                send_error = ""
                if not applicant_sent_ok:
                    applicant_sent_ok, send_error = _notify_applicant_application_complete(payload, applicant_id)
                if not location_sent_ok:
                    location_sent_ok, send_error = _notify_locations_application_complete(payload, applicant_id)
                payload["completionEmailLastTriedAt"] = _local_now_iso()
                if applicant_sent_ok:
                    payload["completionEmailSentAt"] = _local_now_iso()
                    payload["completionEmailError"] = ""
                else:
                    payload["completionEmailError"] = send_error or "Failed to send completion email"
                if location_sent_ok:
                    payload["locationNotificationEmailSentAt"] = _local_now_iso()
                    payload["locationNotificationEmailError"] = ""
                else:
                    payload["locationNotificationEmailError"] = send_error or "Failed to send location notification email"
                completion_email["sent"] = applicant_sent_ok and location_sent_ok
                completion_email["error"] = payload.get("completionEmailError", "") or payload.get("locationNotificationEmailError", "")
            else:
                completion_email["sent"] = True

        applicants[applicant_id] = payload
        _save_local_applicants(applicants)
        print(f"[storage] Firestore unavailable, updated applicant {applicant_id} locally: {exc}")

    return (
        jsonify(
            {
                "id": applicant_id,
                "updated": sorted(list(updates.keys())),
                "completionEmailSent": completion_email["sent"],
                "completionEmailError": completion_email["error"],
                "completionEmailAttempted": completion_email["attempted"],
            }
        ),
        200,
    )


@app.route("/api/admin/login", methods=["POST"])
def admin_login():
    if not _admin_config_is_ready():
        return jsonify({"error": "Admin authentication is not configured"}), 500

    data = request.get_json(silent=True)
    if not data or not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    username = str(data.get("username", "")).strip().lower()
    password = str(data.get("password", "")).strip()
    cfg = _admin_config()
    password_ok = (not cfg["password_required"]) or password == cfg["password"]
    if username not in cfg["usernames"] or not password_ok:
        app.logger.info(
            "Admin login failed username=%r username_allowed=%s password_length=%s configured_password_length=%s origin=%s",
            username,
            username in cfg["usernames"],
            len(password),
            len(cfg["password"]),
            request.headers.get("Origin", ""),
        )
        return jsonify({"error": "Invalid username or password"}), 401

    token = _token_serializer().dumps({"username": username})
    secure_cookie = request.is_secure if cfg["cookie_secure"] == "auto" else cfg["cookie_secure"] == "true"

    response = jsonify({"ok": True, "username": username, "token": token})
    response.set_cookie(
        ADMIN_SESSION_COOKIE,
        token,
        max_age=cfg["max_age_seconds"],
        httponly=True,
        secure=secure_cookie,
        samesite=cfg["cookie_samesite"],
        path="/",
    )
    return response, 200


@app.route("/api/admin/logout", methods=["POST"])
def admin_logout():
    response = jsonify({"ok": True})
    response.delete_cookie(ADMIN_SESSION_COOKIE, path="/")
    return response, 200


@app.route("/api/admin/session", methods=["GET"])
@_require_admin_auth
def admin_session():
    return jsonify({"ok": True, "username": g.admin_username}), 200


@app.route("/api/admin/applicants", methods=["GET"])
@_require_admin_auth
def admin_list_applicants():
    try:
        docs = db.collection("applicants").stream()
        results = []

        for doc in docs:
            payload = _serialize_for_json(doc.to_dict() or {})
            results.append(_build_summary(doc.id, payload))

        results.sort(key=lambda entry: entry.get("createdAt", ""), reverse=True)
        return jsonify(results), 200
    except Exception as exc:
        # Gracefully fall back to local JSON storage if Firestore is unavailable / not created.
        print(f"[admin] Firestore unavailable, falling back to local applicants: {exc}")
        applicants = _load_local_applicants()
        results = []
        for applicant_id, payload in applicants.items():
            results.append(_build_summary(applicant_id, payload))
        results.sort(key=lambda entry: entry.get("createdAt", ""), reverse=True)
        return jsonify(results), 200


@app.route("/api/admin/applicants/<applicant_id>", methods=["GET"])
@_require_admin_auth
def admin_get_applicant(applicant_id):
    applicant_id = str(applicant_id).strip()
    if not applicant_id:
        return jsonify({"error": "Applicant ID is required"}), 400

    try:
        doc_ref = db.collection("applicants").document(applicant_id)
        snapshot = doc_ref.get()
        if not snapshot.exists:
            return jsonify({"error": "Applicant not found"}), 404

        payload = _serialize_for_json(snapshot.to_dict() or {})
        payload["id"] = snapshot.id
    except Exception:
        applicants = _load_local_applicants()
        if applicant_id not in applicants:
            return jsonify({"error": "Applicant not found"}), 404
        payload = dict(applicants[applicant_id])
        payload["id"] = applicant_id

    if not str(payload.get("status", "")).strip():
        payload["status"] = "New"
    return jsonify(payload), 200


@app.route("/api/admin/applicants/<applicant_id>", methods=["DELETE"])
@_require_admin_auth
def admin_delete_applicant(applicant_id):
    applicant_id = str(applicant_id).strip()
    if not applicant_id:
        return jsonify({"error": "Applicant ID is required"}), 400

    doc_ref = db.collection("applicants").document(applicant_id)
    snapshot = doc_ref.get()
    if not snapshot.exists:
        return jsonify({"error": "Applicant not found"}), 404

    doc_ref.delete()
    return jsonify({"ok": True, "id": applicant_id}), 200


@app.route("/api/admin/applicants/<applicant_id>", methods=["PATCH"])
@_require_admin_auth
def admin_update_applicant(applicant_id):
    data = request.get_json(silent=True)

    if not data or not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    applicant_id = str(applicant_id).strip()
    if not applicant_id:
        return jsonify({"error": "Applicant ID is required"}), 400

    updates = {}
    if "status" in data:
        status = str(data.get("status", "")).strip()
        if status not in ALLOWED_APPLICANT_STATUSES:
            return jsonify({"error": "Invalid status value"}), 400
        updates["status"] = status

    selected_review_location_id = _normalize_location_review_key(
        data.get("selectedReviewLocationId") or data.get("selectedReviewLocationKey"),
        data.get("selectedReviewLocationName", ""),
    )
    selected_review_location_name = _normalize_location_name(data.get("selectedReviewLocationName", ""))
    if selected_review_location_id and selected_review_location_name:
        updates["selectedReviewLocationId"] = selected_review_location_id
        updates["selectedReviewLocationName"] = selected_review_location_name

    if not updates:
        return jsonify({"error": "No supported fields provided"}), 400

    try:
        doc_ref = db.collection("applicants").document(applicant_id)
        snapshot = doc_ref.get()
        if not snapshot.exists:
            return jsonify({"error": "Applicant not found"}), 404

        updates["updatedAt"] = firestore.SERVER_TIMESTAMP
        doc_ref.set(updates, merge=True)
    except Exception as exc:
        applicants = _load_local_applicants()
        if applicant_id not in applicants:
            return jsonify({"error": "Applicant not found"}), 404
        updates["updatedAt"] = _local_now_iso()
        applicants[applicant_id].update(updates)
        _save_local_applicants(applicants)
        print(f"[admin] Firestore unavailable, updated local applicant {applicant_id}: {exc}")

    return jsonify({"ok": True, "id": applicant_id, "updated": sorted(list(updates.keys()))}), 200


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
