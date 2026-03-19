import re


def extract_ip(text: str) -> str | None:
    match = re.search(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", text)
    return match.group(0) if match else None


def extract_user(text: str) -> str | None:
    match = re.search(r"User:\s*([A-Za-z0-9._-]+)", text, re.IGNORECASE)
    return match.group(1) if match else None


def get_ip_reputation(ip: str | None) -> str:
    if not ip:
        return "No IP found in the alert."
    if ip == "1.2.3.4":
        return "Malicious IP linked to brute force campaigns."
    return "No known malicious activity."


def get_user_activity(user: str | None) -> str:
    if not user:
        return "No user found in the alert."
    return f"{user} had 20 failed logins in 10 minutes."


def query_siem_logs(alert: str) -> str:
    if "failed login" in alert.lower() or "failed logins" in alert.lower():
        return "Multiple failed login attempts from the same IP across accounts."
    return "Related events show low additional context in this mock SIEM dataset."
