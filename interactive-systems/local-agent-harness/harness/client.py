"""Client of the completion endpoint of llama.cpp, with the standard library only."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass

DEFAULT_URL = "http://127.0.0.1:8080"
CALL_END = "</tool_call>"
STOP = [CALL_END, "<|im_end|>"]


class ModelUnavailable(RuntimeError):
    pass


@dataclass
class Completion:
    text: str
    tokens: int
    seconds: float


class LlamaServer:
    def __init__(self, url: str | None = None, temperature: float = 0.2, seed: int = -1, max_tokens: int = 400):
        self.url = (url or os.environ.get("LLAMA_URL", DEFAULT_URL)).rstrip("/")
        self.options = {"temperature": temperature, "seed": seed, "n_predict": max_tokens}

    def __call__(self, prompt: str) -> Completion:
        # Without the stop string the model goes on and invents the answer of the tool.
        body = {"prompt": prompt, "stop": STOP, "cache_prompt": True, **self.options}
        request = urllib.request.Request(
            f"{self.url}/completion", json.dumps(body).encode(), {"Content-Type": "application/json"})
        started = time.perf_counter()
        try:
            with urllib.request.urlopen(request, timeout=300) as response:
                result = json.load(response)
        except urllib.error.HTTPError as error:
            raise ModelUnavailable(f"The server answered {error.code}: {error.read(300).decode(errors='replace')}") from error
        except OSError as error:
            raise ModelUnavailable(f"No server at {self.url}. Start it with: docker compose up -d") from error
        text = result["content"]
        if result.get("stopping_word") == CALL_END:
            text += CALL_END  # the server removes the stop string, and the parser needs it
        return Completion(text, result.get("tokens_predicted", 0), time.perf_counter() - started)
