import requests

from config import DEFAULT_MODEL, MODELS


def _ollama_chat(base_url, model, temperature, timeout, system_prompt, user_prompt, headers=None):
    response = requests.post(
        f"{base_url.rstrip('/')}/api/chat",
        headers=headers,
        json={
            "model": model,
            "stream": False,
            "options": {"temperature": temperature},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        },
        timeout=timeout,
    )
    response.raise_for_status()
    message = response.json().get("message") or {}
    return message.get("content", "")


class OllamaClient:
    def __init__(self, profile, base_url, model, temperature=0.0, timeout=120):
        self.profile = profile
        self.base_url = base_url
        self.model = model
        self.temperature = temperature
        self.timeout = timeout

    @property
    def label(self):
        return f"{self.profile}:{self.model}"

    def chat(self, system_prompt, user_prompt):
        return _ollama_chat(
            self.base_url,
            self.model,
            self.temperature,
            self.timeout,
            system_prompt,
            user_prompt,
        )


class QwenClient(OllamaClient):
    def __init__(self, profile, base_url, model, token="", temperature=0.0, timeout=120):
        super().__init__(profile, base_url, model, temperature, timeout)
        self.token = token

    def chat(self, system_prompt, user_prompt):
        headers = {"Authorization": f"Bearer {self.token}"} if self.token else None
        return _ollama_chat(
            self.base_url,
            self.model,
            self.temperature,
            self.timeout,
            system_prompt,
            user_prompt,
            headers=headers,
        )


class OpenAIClient:
    def __init__(self, profile, base_url, model, token,
                 temperature=0.0, timeout=120):
        self.profile = profile
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.token = token
        self.temperature = temperature
        self.timeout = timeout

    @property
    def label(self):
        return f"{self.profile}:{self.model}"

    def chat(self, system_prompt, user_prompt):
        response = requests.post(
            f"{self.base_url}/chat/completions",
            headers={
                "Authorization": f"Bearer {self.token}",
                "Content-Type": "application/json",
            },
            json={
                "model": self.model,
                "temperature": self.temperature,
                "stream": False,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            },
            timeout=self.timeout,
        )

        if not response.ok:
            print("HTTP STATUS:", response.status_code)
            print("SERVER RESPONSE:", response.text)

        response.raise_for_status()

        return response.json()["choices"][0]["message"]["content"]


def parse_model_selection(selection):
    selection = selection or DEFAULT_MODEL

    if ":" in selection:
        profile_name, model_name = selection.split(":", 1)
    else:
        profile_name, model_name = selection, ""

    if profile_name not in MODELS:
        available = ", ".join(MODELS)
        raise ValueError(f"Unknown model profile '{profile_name}'. Available: {available}")

    profile = MODELS[profile_name]
    return profile_name, model_name or profile["model"], profile


def create_client(selection=None):
    profile_name, model_name, profile = parse_model_selection(selection)
    client_type = profile["client"]

    if client_type == "qwen":
        return QwenClient(
            profile=profile_name,
            base_url=profile["url"],
            model=model_name,
            token=profile.get("token", ""),
            temperature=profile.get("temperature", 0.0),
            timeout=profile.get("timeout", 120),
        )

    if client_type == "ollama":
        return OllamaClient(
            profile=profile_name,
            base_url=profile["url"],
            model=model_name,
            temperature=profile.get("temperature", 0.0),
            timeout=profile.get("timeout", 120),
        )

    if client_type == "openai":
        return OpenAIClient(
            profile=profile_name,
            base_url=profile["url"],
            model=model_name,
            token=profile.get("token", ""),
            temperature=profile.get("temperature", 0.0),
            timeout=profile.get("timeout", 120),
        )

    raise ValueError(f"Unknown client type '{client_type}' for model profile '{profile_name}'")