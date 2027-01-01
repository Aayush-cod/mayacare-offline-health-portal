import httpx
from app import config


class ModelUnavailable(RuntimeError):
    pass


def call(path: str, body: dict) -> dict:
    try:
        r = httpx.post(config.OLLAMA_URL + path, json=body, timeout=180, trust_env=False)
        r.raise_for_status()
        return r.json()
    except httpx.HTTPError as error:
        raise ModelUnavailable(f"Local model not available: {error}") from error


def generate(system: str, user: str, as_json: bool = False) -> str:
    body = {"model": config.LLM_MODEL, "stream": False, "think": False,
            "options": {"temperature": 0, "num_ctx": 8192},
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    if as_json:
        body["format"] = "json"
    return call("/api/chat", body)["message"]["content"].strip()
