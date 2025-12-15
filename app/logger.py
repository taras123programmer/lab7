import requests

LOGSTASH_URL = "http://logstash:5044"

def send_log(level, message):
    log_entry = {
        "level": level,
        "message": message
    }
    
    try:
        requests.post(LOGSTASH_URL, json=log_entry, timeout=1)
    except Exception as e:
        print(f"Не вдалося відправити лог: {e}")
