"""Only the two named local models on loopback are used at runtime."""

import json
import urllib.request as req
from urllib.error import HTTPError
import numpy as np

CHAT = "qwen2.5:1.5b"
EMBED = "all-minilm:latest"


class ModelError(RuntimeError):
    pass


def api(route, payload=None, timeout=150):
    body = json.dumps(payload).encode() if payload is not None else None
    request = req.Request(
        "http://127.0.0.1:11434/api/" + route,
        data=body,
        headers={"Content-Type": "application/json"},
    )
    try:
        with req.build_opener(req.ProxyHandler({})).open(request, timeout=timeout) as response:
            data = json.load(response)
        if "error" in data:
            raise ModelError(data["error"])
        return data
    except HTTPError as err:
        raise ModelError(
            "Ollama could not complete this request. Check ollama list, available RAM and model setup."
        ) from err
    except (OSError, ValueError) as err:
        raise ModelError(
            "Local model unavailable. Start Ollama and check the models, or use keyword search."
        ) from err


def status():
    try:
        names = [m["name"] for m in api("tags", timeout=2)["models"]]
    except ModelError:
        names = []
    return {"chat": CHAT in names, "embed": EMBED in names}


def encode(texts):
    rows = []
    for start in range(0, len(texts), 32):
        rows.extend(
            api("embed", {"model": EMBED, "input": texts[start : start + 32]})["embeddings"]
        )
    matrix = np.array(rows, dtype=np.float32)
    if matrix.ndim != 2 or len(rows) != len(texts):
        raise ModelError("Invalid local embedding response.")
    return matrix / np.maximum(np.linalg.norm(matrix, axis=1, keepdims=True), 1e-8)


def generate(system, data, schema):
    response = api(
        "chat",
        {
            "model": CHAT,
            "stream": False,
            "format": schema,
            "options": {"temperature": 0, "seed": 42, "num_ctx": 3072, "num_predict": 180},
            "messages": [
                {"role": "system", "content": system},
                {
                    "role": "user",
                    "content": (
                        data if isinstance(data, str) else json.dumps(data, ensure_ascii=False)
                    ),
                },
            ],
        },
    )
    try:
        obj = json.loads(response["message"]["content"])
        if not isinstance(obj, dict):
            raise ValueError
        return obj
    except (KeyError, ValueError, TypeError) as exc:
        raise ModelError("Model returned incomplete output. Try a shorter question.") from exc
