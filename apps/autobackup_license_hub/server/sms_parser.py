"""
Central License Hub - Automated UPI Bank SMS Parser
Extracts UTR/Ref Number, Amount, Sender VPA/Phone & Bank from Indian Bank SMS Alerts
Author: Digvijay Satappa Pankar
"""

import re
from typing import Optional, Dict

def parse_upi_sms(sms_text: str) -> Optional[Dict]:
    """
    Parses bank transaction SMS text and extracts key UPI payment variables.
    Handles SMS from major banks (SBI, HDFC, ICICI, Axis, PNB, Kotak, PhonePe, Paytm, GPay).
    """
    if not sms_text:
        return None

    clean_text = " ".join(sms_text.split())

    # 1. Detect Bank
    bank = "Unknown Bank"
    bank_patterns = {
        "HDFC": r"(?:HDFC|HDFCBK)",
        "SBI": r"(?:SBI|State Bank)",
        "ICICI": r"(?:ICICI|ICICIB)",
        "Axis": r"(?:AXIS|AXISBK)",
        "Kotak": r"(?:KOTAK)",
        "PNB": r"(?:PNB|Punjab National)",
        "PhonePe": r"(?:PhonePe)",
        "Paytm": r"(?:Paytm|PYTM)"
    }
    for b_name, b_pat in bank_patterns.items():
        if re.search(b_pat, clean_text, re.IGNORECASE):
            bank = b_name
            break

    # 2. Extract Amount (INR or Rs.)
    amount = 0.0
    amt_match = re.search(r'(?:INR|Rs\.?|INR\.)\s*([\d,]+(?:\.\d{1,2})?)', clean_text, re.IGNORECASE)
    if amt_match:
        amt_str = amt_match.group(1).replace(',', '')
        try:
            amount = float(amt_str)
        except ValueError:
            amount = 0.0

    # 3. Extract 12-digit UTR / UPI Reference Number
    utr = None
    # Matches: UPI/412384918231 or Ref 412384918231 or UTR 412384918231 or UPI:412384918231
    utr_match = re.search(r'(?:UPI[:/]|Ref(?:erence)?\s*(?:no\.?)?[:\s]*|UTR[:\s]*|RRN[:\s]*)([0-9]{12})', clean_text, re.IGNORECASE)
    if utr_match:
        utr = utr_match.group(1)
    else:
        # Fallback: search any standalone 12-digit sequence
        raw_12 = re.search(r'\b([0-9]{12})\b', clean_text)
        if raw_12:
            utr = raw_12.group(1)

    # 4. Extract Sender VPA or Phone
    sender = "UPI Customer"
    vpa_match = re.search(r'(?:from|by)\s*([a-zA-Z0-9.\-_]+@[a-zA-Z]+)', clean_text, re.IGNORECASE)
    if vpa_match:
        sender = vpa_match.group(1)
    else:
        phone_match = re.search(r'(?:from|by)\s*(?:VPA|mobile)?\s*([6-9][0-9]{9})', clean_text, re.IGNORECASE)
        if phone_match:
            sender = phone_match.group(1)

    # Validate minimal requirement: UTR and Amount
    if not utr or amount <= 0:
        return None

    return {
        "bank_name": bank,
        "amount": amount,
        "utr_number": utr,
        "sender": sender,
        "raw_text": clean_text
    }

if __name__ == "__main__":
    sample_sms = "Dear Customer, INR 2,499.00 credited to A/C XX4921 on 23-Nov-26 via UPI:432891829381 from digvijay@okhdfcbank. Avl Bal INR 45,210.00 - HDFCBK"
    result = parse_upi_sms(sample_sms)
    print("Parsed SMS Result:", result)
