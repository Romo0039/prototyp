import json
import time
import os

from ai_client import create_client
from config import (
    HA_SNAPSHOT_PATH,
    HA_TOKEN,
    HA_WS_URL,
    SYSTEM_PROMPT_PATH,
    USER_PROMPT_TEMPLATE_PATH,
)
from entity_filtering import filter_and_format_entities
from home_assistant_client import HomeAssistantClient, load_snapshot
from prompt_building import build_system_prompt, build_user_prompt
from verification import verify_output


def create_automation(request, model=None):
    started = time.perf_counter()

    if HA_SNAPSHOT_PATH and os.path.exists(HA_SNAPSHOT_PATH):
        ha_data = load_snapshot(HA_SNAPSHOT_PATH)
    else:
        ha_data = HomeAssistantClient(ws_url=HA_WS_URL, token=HA_TOKEN).fetch_environment_data()
    entities = filter_and_format_entities(ha_data)

    client = create_client(model)
    raw_output = client.chat(
        system_prompt=build_system_prompt(SYSTEM_PROMPT_PATH),
        user_prompt=build_user_prompt(
            template_path=USER_PROMPT_TEMPLATE_PATH,
            entities=entities,
            user_request=request,
        ),
    )
    latency_sec = round(time.perf_counter() - started, 3)

    output, parse_error = parse_json(raw_output)

    return {
        "output": output,
        "parse_error": parse_error,
        "verification": verify_output(output, entities),
        "raw_output": raw_output,
        "model": client.label,
        "latency_sec": latency_sec,
    }


def parse_json(raw_output):
    try:
        data = json.loads(raw_output)
    except json.JSONDecodeError as exc:
        return None, f"Invalid JSON: {exc}"

    if not isinstance(data, dict):
        return None, "The resulting JSON must be an object (dictionary)."

    return data, None