#format responses chung cho API
# app/responses.py
def success(data=None, message: str = "OK"):
    return {
        "success": True,
        "message": message,
        "data": data,
    }

def error(message: str, code: int | None = None):
    payload = {
        "success": False,
        "error": message,
    }
    if code:
        payload["code"] = code
    return payload
