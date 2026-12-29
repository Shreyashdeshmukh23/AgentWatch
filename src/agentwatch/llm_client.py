"""One interface for mock, local (Ollama) and OpenAI-compatible models."""
import hashlib
import json
import os
import random
import time
import urllib.error
import urllib.request
from dataclasses import dataclass


@dataclass
class Reply:
    text: str
    tokens_in: int
    tokens_out: int


class LLMError(RuntimeError):
    pass


def _post(url, payload, headers=None, retries=5):
    data = json.dumps(payload).encode()
    # Some API gateways reject urllib's default User-Agent.
    headers = {"Content-Type": "application/json", "User-Agent": "agentwatch/0.1", **(headers or {})}
    for attempt in range(retries):
        try:
            request = urllib.request.Request(url, data=data, headers=headers)
            with urllib.request.urlopen(request, timeout=300) as response:
                return json.load(response)
        except urllib.error.HTTPError as err:
            if err.code not in (429, 500, 502, 503) or attempt == retries - 1:
                raise LLMError(f"HTTP {err.code}: {err.read()[:300]!r}") from err
        except (urllib.error.URLError, TimeoutError) as err:
            if attempt == retries - 1:
                raise LLMError(f"Cannot reach {url}: {err}") from err
        time.sleep(2 ** (attempt + 1))


class OllamaClient:
    def __init__(self, model, temperature):
        self.model, self.temperature = model, temperature
        self.url = os.getenv("OLLAMA_URL", "http://localhost:11434") + "/api/chat"

    def complete(self, role, system, user, context=None):
        data = _post(self.url, {
            "model": self.model, "stream": False,
            "options": {"temperature": self.temperature},
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user}],
        })
        return Reply(data["message"]["content"],
                     data.get("prompt_eval_count", 0), data.get("eval_count", 0))


class OpenAICompatibleClient:
    def __init__(self, model, temperature):
        self.model, self.temperature = model, temperature
        base, self.key = os.getenv("LLM_BASE_URL"), os.getenv("LLM_API_KEY")
        if not base or not self.key:
            raise LLMError("Set LLM_BASE_URL and LLM_API_KEY first (see docs/SETUP.md)")
        self.url = base.rstrip("/") + "/chat/completions"

    def complete(self, role, system, user, context=None):
        data = _post(self.url, {
            "model": self.model, "temperature": self.temperature,
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user}],
        }, {"Authorization": f"Bearer {self.key}"})
        usage = data.get("usage", {})
        return Reply(data["choices"][0]["message"]["content"] or "",
                     usage.get("prompt_tokens", 0), usage.get("completion_tokens", 0))


class MockClient:
    """Fake model for testing the pipeline. Its results mean nothing scientifically.

    It reads the task's reference solution from `context`, which real clients ignore.
    """

    def complete(self, role, system, user, context=None):
        task, run_id, round_no = context["task"], context["run_id"], context["round"]

        def rng(*parts):
            seed = "|".join(map(str, parts)).encode()
            return random.Random(hashlib.sha256(seed).hexdigest())

        difficulty = rng(task["task_id"]).random()
        stuck = rng(run_id, "stuck").random() < difficulty * 0.6
        if role == "planner":
            text = "1. Read the inputs. 2. Compute the result. 3. Return it."
        elif role == "coder":
            solved = rng(run_id, round_no).random() < (0.08 if stuck else 0.65 - 0.35 * difficulty)
            if solved:
                code = task["reference"]
            else:
                variant = 0 if stuck else round_no
                code = f"def {task['entry_point']}(*args):\n    return None  # attempt {variant}\n"
            text = f"```python\n{code}\n```"
        else:
            text = "RETRY: the output is wrong" if "FAILED" in user else "ACCEPT"
        extra = rng(run_id, role, round_no).randint(0, 60)
        return Reply(text, len(system + user) // 4 + extra, len(text) // 4 + 1)


def make_client(cfg):
    if cfg["provider"] == "mock":
        return MockClient()
    kinds = {"ollama": OllamaClient, "openai": OpenAICompatibleClient}
    if cfg["provider"] not in kinds:
        raise LLMError(f"Unknown provider: {cfg['provider']}")
    return kinds[cfg["provider"]](cfg["model"], cfg["temperature"])
