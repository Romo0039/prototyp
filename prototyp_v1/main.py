import json

from ai_client import OllamaClient
from config import (
    HA_TOKEN,
    HA_WS_URL,
    OLLAMA_BASE_URL,
    OLLAMA_MODEL,
    OLLAMA_TEMPERATURE,
    SYSTEM_PROMPT_PATH,
    USER_PROMPT_TEMPLATE_PATH,
)
from entity_filtering import filter_and_format_entities
from home_assistant_client import HomeAssistantClient
from prompt_building import build_system_prompt, build_user_prompt


def parse_json(raw_output: str) -> tuple[dict | None, str | None]:
  data = json.loads(raw_output)
  if not isinstance(data, dict):
    return None, "Výsledný JSON musí byť objekt (slovník)."

  return data, None


def main():
  ha_client = HomeAssistantClient(ws_url=HA_WS_URL, token=HA_TOKEN)
  ollama_client = OllamaClient(
      base_url=OLLAMA_BASE_URL,
      model=OLLAMA_MODEL,
      temperature=OLLAMA_TEMPERATURE,
  )

  print("1. Sťahujem a filtrujem entity z Home Assistantu...")
  ha_data = ha_client.fetch_environment_data()
  entities = filter_and_format_entities(ha_data)
  print(f"Načítaných filtrovaných entít: {len(entities)}")

  print("\n--- Vyfiltrované entity, ktoré sa pošlú s promptom ---")
  for ent in entities:
    print(ent["formatted"])
  print("-------------------------------------------------\n")

  system_prompt = build_system_prompt(SYSTEM_PROMPT_PATH)
  request = "Vypni klimatizáciu v obývačke, ak sa otvorí okno v obývačke."

  print("2. Posielam požiadavku na generovanie JSON medzikódu do Ollamy...")
  user_prompt = build_user_prompt(
      template_path=USER_PROMPT_TEMPLATE_PATH,
      entities=entities,
      user_request=request,
  )
  raw_output = ollama_client.chat(
      system_prompt=system_prompt, user_prompt=user_prompt
  )

  parsed, parse_error = parse_json(raw_output)

  print("\n--- Výsledok programu ---")
  if parse_error:
    error_result = {
        "status": "error",
        "error": parse_error,
        "raw_output": raw_output,
    }
    print(json.dumps(error_result, indent=2, ensure_ascii=False))
    return

  print(json.dumps(parsed, indent=2, ensure_ascii=False))


if __name__ == "__main__":
  main()