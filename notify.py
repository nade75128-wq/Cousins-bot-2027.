import urllib.parse
import urllib.request

def telegram(token, chat_id, text):
    """Send a Telegram message. Returns True on success, False if not configured or failed."""
    if not token or not chat_id:
        return False
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    body = urllib.parse.urlencode({"chat_id": chat_id, "text": text}).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=body), timeout=10):
            return True
    except Exception:
        return False
