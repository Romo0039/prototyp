import os

HA_WS_URL = os.getenv("HA_WS_URL", "ws://localhost:8123/api/websocket")
HA_TOKEN = os.getenv("HA_TOKEN", "")

SYSTEM_PROMPT_PATH = os.path.join("prompty", "system_prompt.txt")
USER_PROMPT_TEMPLATE_PATH = os.path.join("prompty", "user_prompt_templates.txt")

HA_SNAPSHOT_PATH = os.path.join("snapshot", "ha_snapshot.json")

MODELS = {
    "llama": {
        "client": "ollama",
        "url": "http://localhost:11434",
        "token": "",
        "model": "llama3.2",
        "temperature": 0.1,
        "timeout": 120,
    },
    "qwen": {
        "client": "qwen",
        "url": "http://localhost:11434",
        "token": "",
        "model": "qwen3.5:9b",
        "temperature": 0.1,
        "timeout": 180,
    },
    "deepseek": {
        "client": "openai",
        "url": "https://llm.ai.e-infra.cz/v1/",
        "token": os.getenv("EINFRA_API_KEY", ""),
        "model": "deepseek-v4.1-flash-thinking",
        "temperature": 0.1,
        "timeout": 180,
    },
}

DEFAULT_MODEL = "llama"
