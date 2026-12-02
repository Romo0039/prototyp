def load_text_file(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()


def build_system_prompt(system_prompt_path: str) -> str:
    return load_text_file(system_prompt_path)


def build_user_prompt(
    template_path: str,
    entities: list[dict],
    user_request: str,
) -> str:
  template = load_text_file(template_path)
  entities_block = "\n".join(item["formatted"] for item in entities)
  return template.format(
      entities_block=entities_block,
      user_request=user_request,
  )