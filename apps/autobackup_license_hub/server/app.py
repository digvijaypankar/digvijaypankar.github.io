"""
Central License Hub - Flask Web Portal & API
Hardware-Locked HMAC-SHA256 Licensing & Automated UPI Payment Reconciliation
Author: Digvijay Satappa Pankar
"""

import os
import sys
import uuid
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, render_template, redirect, url_for, flash

from models import init_db, get_db
from sms_parser import parse_upi_sms

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "DEV_SECRET_KEY_DIGVIJAY_2026")

# Ensure DB tables exist
init_db()

# ----------------------------------------------------
# REST API ENDPOINTS FOR CLIENT (AutoBackupCopier.exe)
# ----------------------------------------------------

@app.route("/api/license/heartbeat", methods=["POST"])
def license_heartbeat():
    """
    Heartbeat endpoint called by client desktop apps.
    Validates license key, hardware lock, expiration, and killswitch status.
    """
    data = request.get_json(force=True, silent=True) or {}
    hwid = data.get("hwid")
    license_key = data.get("license_key")
    hostname = data.get("hostname", "Unknown")
    os_info = data.get("os", "Windows")
    client_ip = request.remote_addr

    if not hwid or not license_key:
        return jsonify({"status": "error", "message": "Missing hwid or license_key", "is_valid": False}), 400

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM licenses WHERE license_key = ?", (license_key,))
    lic = cursor.fetchone()

    if not lic:
        cursor.execute(
            "INSERT INTO telemetry_logs (hwid, license_key, action, client_ip, details, timestamp) VALUES (?, ?, ?, ?, ?, ?)",
            (hwid, license_key, "HEARTBEAT_REJECTED", client_ip, "License key not found", datetime.utcnow().isoformat())
        )
        conn.commit()
        conn.close()
        return jsonify({"status": "error", "message": "Invalid license key", "is_valid": False}), 404

    # Check Killswitch
    if lic["killswitch_revoked"] == 1 or lic["is_active"] == 0:
        cursor.execute(
            "INSERT INTO telemetry_logs (hwid, license_key, action, client_ip, details, timestamp) VALUES (?, ?, ?, ?, ?, ?)",
            (hwid, license_key, "KILLSWITCH_TRIGGERED", client_ip, "Access blocked by admin killswitch", datetime.utcnow().isoformat())
        )
        conn.commit()
        conn.close()
        return jsonify({
            "status": "error",
            "message": "License has been revoked remotely by administrator.",
            "is_valid": False,
            "killswitch_active": True
        }), 403

    # Check Expiration
    exp_date = datetime.fromisoformat(lic["expires_at"].replace("Z", ""))
    if datetime.utcnow() > exp_date:
        return jsonify({"status": "error", "message": "License expired", "is_valid": False}), 403

    # Check Hardware Lock & Seat Allocation
    cursor.execute("SELECT * FROM activations WHERE license_key = ? AND hwid = ?", (license_key, hwid))
    act = cursor.fetchone()

    if act:
        cursor.execute("UPDATE activations SET last_heartbeat = ?, hostname = ?, os_info = ? WHERE id = ?",
                       (datetime.utcnow().isoformat(), hostname, os_info, act["id"]))
    else:
        cursor.execute("SELECT COUNT(*) as count FROM activations WHERE license_key = ?", (license_key,))
        active_seats = cursor.fetchone()["count"]

        if active_seats >= lic["max_seats"]:
            cursor.execute(
                "INSERT INTO telemetry_logs (hwid, license_key, action, client_ip, details, timestamp) VALUES (?, ?, ?, ?, ?, ?)",
                (hwid, license_key, "SEAT_EXCEEDED", client_ip, f"Exceeded max seats ({lic['max_seats']})", datetime.utcnow().isoformat())
            )
            conn.commit()
            conn.close()
            return jsonify({"status": "error", "message": f"Maximum seats ({lic['max_seats']}) exceeded for this license.", "is_valid": False}), 403

        cursor.execute("""
            INSERT INTO activations (license_key, hwid, hostname, os_info, activated_at, last_heartbeat)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (license_key, hwid, hostname, os_info, datetime.utcnow().isoformat(), datetime.utcnow().isoformat()))

    # Telemetry Log
    cursor.execute(
        "INSERT INTO telemetry_logs (hwid, license_key, action, client_ip, details, timestamp) VALUES (?, ?, ?, ?, ?, ?)",
        (hwid, license_key, "HEARTBEAT_OK", client_ip, f"Active on {hostname}", datetime.utcnow().isoformat())
    )
    conn.commit()
    conn.close()

    return jsonify({
        "status": "success",
        "is_valid": True,
        "killswitch_active": False,
        "license": {
            "license_key": lic["license_key"],
            "customer_name": lic["customer_name"],
            "seats": lic["max_seats"],
            "expires_at": lic["expires_at"]
        }
    })

# Automated UPI Webhook Endpoints (/api/upi-verify & /api/payments/webhook_sms)
@app.route("/api/upi-verify", methods=["POST"])
@app.route("/api/payments/webhook_sms", methods=["POST"])
def webhook_sms():
    """
    Automated Webhook endpoint for incoming bank SMS.
    Parses transaction and logs payment automatically, auto-extending license if matched.
    """
    data = request.get_json(force=True, silent=True) or {}
    sms_text = data.get("sms") or data.get("text") or data.get("message")
    customer_phone = data.get("phone", "")

    if not sms_text:
        return jsonify({"status": "error", "message": "No SMS content provided"}), 400

    parsed = parse_upi_sms(sms_text)
    if not parsed:
        return jsonify({"status": "error", "message": "SMS could not be parsed as valid UPI transaction"}), 422

    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO payments (utr_number, amount, sender_vpa_or_phone, bank_name, raw_sms, status, created_at)
            VALUES (?, ?, ?, ?, ?, 'APPROVED', ?)
        """, (parsed["utr_number"], parsed["amount"], parsed["sender"], parsed["bank_name"], parsed["raw_text"], datetime.utcnow().isoformat()))
        conn.commit()

        # Check if customer has a license by phone or sender VPA to auto-extend
        cursor.execute("SELECT license_key, expires_at FROM licenses WHERE customer_phone = ? OR customer_email = ?", 
                       (customer_phone, parsed["sender"]))
        matched_lic = cursor.fetchone()
        extended = False
        if matched_lic:
            # Add 365 days
            cur_exp = datetime.fromisoformat(matched_lic["expires_at"].replace("Z", ""))
            new_exp = max(datetime.utcnow(), cur_exp) + timedelta(days=365)
            cursor.execute("UPDATE licenses SET expires_at = ?, is_active = 1, killswitch_revoked = 0 WHERE license_key = ?",
                           (new_exp.isoformat(), matched_lic["license_key"]))
            cursor.execute("UPDATE payments SET matched_license_key = ? WHERE utr_number = ?", 
                           (matched_lic["license_key"], parsed["utr_number"]))
            conn.commit()
            extended = True

        return jsonify({
            "status": "success",
            "message": "Payment verified and recorded",
            "data": parsed,
            "license_extended": extended
        })
    except Exception as e:
        return jsonify({"status": "error", "message": f"Transaction already recorded or DB error ({str(e)})"}), 409
    finally:
        conn.close()


# ----------------------------------------------------
# ADMIN WEB INTERFACE
# ----------------------------------------------------

@app.route("/")
def dashboard():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) as total_licenses FROM licenses")
    total_licenses = cursor.fetchone()["total_licenses"]

    cursor.execute("SELECT COUNT(*) as total_activations FROM activations")
    total_activations = cursor.fetchone()["total_activations"]

    cursor.execute("SELECT COUNT(*) as revoked_count FROM licenses WHERE killswitch_revoked = 1")
    revoked_count = cursor.fetchone()["revoked_count"]

    cursor.execute("SELECT COALESCE(SUM(amount), 0) as total_revenue FROM payments WHERE status = 'APPROVED'")
    total_revenue = cursor.fetchone()["total_revenue"]

    cursor.execute("SELECT * FROM telemetry_logs ORDER BY id DESC LIMIT 10")
    recent_logs = cursor.fetchall()

    cursor.execute("SELECT * FROM activations ORDER BY id DESC LIMIT 5")
    recent_activations = cursor.fetchall()

    conn.close()

    return render_template(
        "dashboard.html",
        total_licenses=total_licenses,
        total_activations=total_activations,
        revoked_count=revoked_count,
        total_revenue=total_revenue,
        recent_logs=recent_logs,
        recent_activations=recent_activations
    )

@app.route("/licenses")
def licenses_view():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT l.*, 
               (SELECT COUNT(*) FROM activations a WHERE a.license_key = l.license_key) as used_seats
        FROM licenses l
        ORDER BY l.created_at DESC
    """)
    licenses = cursor.fetchall()
    conn.close()
    return render_template("licenses.html", licenses=licenses)

@app.route("/licenses/create", methods=["POST"])
def create_license():
    customer_name = request.form.get("customer_name")
    customer_email = request.form.get("customer_email")
    customer_phone = request.form.get("customer_phone")
    max_seats = int(request.form.get("max_seats", 1))
    validity_days = int(request.form.get("validity_days", 365))

    raw_key = uuid.uuid4().hex.upper()
    license_key = f"ENTP-{raw_key[:4]}-{raw_key[4:8]}-{raw_key[8:12]}-{raw_key[12:16]}"
    expires_at = (datetime.utcnow() + timedelta(days=validity_days)).isoformat()

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO licenses (license_key, customer_name, customer_email, customer_phone, max_seats, is_active, killswitch_revoked, expires_at, created_at)
        VALUES (?, ?, ?, ?, ?, 1, 0, ?, datetime('now'))
    """, (license_key, customer_name, customer_email, customer_phone, max_seats, expires_at))
    conn.commit()
    conn.close()

    flash(f"License Key generated: {license_key}", "success")
    return redirect(url_for("licenses_view"))

@app.route("/licenses/<license_key>/toggle_killswitch", methods=["POST"])
def toggle_killswitch(license_key):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT killswitch_revoked FROM licenses WHERE license_key = ?", (license_key,))
    lic = cursor.fetchone()
    if lic:
        new_state = 0 if lic["killswitch_revoked"] == 1 else 1
        cursor.execute("UPDATE licenses SET killswitch_revoked = ? WHERE license_key = ?", (new_state, license_key))
        conn.commit()
    conn.close()
    return redirect(url_for("licenses_view"))

@app.route("/payments", methods=["GET", "POST"])
def payments_view():
    conn = get_db()
    cursor = conn.cursor()

    if request.method == "POST":
        raw_sms = request.form.get("raw_sms", "").strip()
        parsed = parse_upi_sms(raw_sms)
        if parsed:
            try:
                cursor.execute("""
                    INSERT INTO payments (utr_number, amount, sender_vpa_or_phone, bank_name, raw_sms, status, created_at)
                    VALUES (?, ?, ?, ?, ?, 'APPROVED', datetime('now'))
                """, (parsed["utr_number"], parsed["amount"], parsed["sender"], parsed["bank_name"], parsed["raw_text"]))
                conn.commit()
                flash(f"Successfully reconciled UPI payment! UTR: {parsed['utr_number']} (INR {parsed['amount']})", "success")
            except Exception:
                flash(f"Payment with UTR {parsed['utr_number']} already exists in database.", "warning")
        else:
            flash("Could not parse UTR or Amount from the provided SMS text.", "danger")

    cursor.execute("SELECT * FROM payments ORDER BY id DESC")
    payments = cursor.fetchall()
    conn.close()

    return render_template("payments.html", payments=payments)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
