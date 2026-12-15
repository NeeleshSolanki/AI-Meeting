import os
import requests

RED_ZONE_KEYWORDS = [
    "price", "pricing", "cost", "budget", "discount", "quotation", "quote",
    "invoice", "payment", "refund", "contract", "legal", "nda", "agreement",
    "guarantee", "penalty", "final deadline", "paisa", "kitna lagega", "kam kar do",
    "rate kam", "discount milega"
]

YELLOW_ZONE_KEYWORDS = [
    "extra feature", "change request", "scope", "delay", "postpone", "reschedule",
    "urgent", "jaldi", "extend", "timeline change", "kal tak ho jayega"
]


def classify_risk(user_text: str) -> str:
    text = user_text.lower()
    if any(kw in text for kw in RED_ZONE_KEYWORDS):
        return "RED"
    if any(kw in text for kw in YELLOW_ZONE_KEYWORDS):
        return "YELLOW"
    return "GREEN"


def send_escalation_ping(client_id: str, risk_level: str, transcript_line: str) -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    message = (
        f"[DIGITAL TWIN ALERT - {risk_level} ZONE]\n"
        f"Client: {client_id}\n"
        f"Said: \"{transcript_line}\"\n"
        f"Action: Twin stalled politely. Open dashboard to Take Over Live if needed."
    )
    print(f"\n>>> {message}\n")
    if token and chat_id:
        try:
            requests.post(
                f"https://api.telegram.org/bot{token}/sendMessage",
                json={"chat_id": chat_id, "text": message},
                timeout=3,
            )
        except Exception as e:
            print(f"[Telegram Ping Warning]: {e}")
