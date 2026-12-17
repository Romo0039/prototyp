import argparse
import json

from generator import create_automation


def main():
    args = parse_args()
    result = create_automation(args.request, model=args.model)

    if result["output"] is not None:
        print(json.dumps(result["output"], indent=2, ensure_ascii=False))
        return

    print(
        json.dumps(
            {
                "status": "error",
                "error": result["parse_error"],
                "raw_output": result["raw_output"],
            },
            indent=2,
            ensure_ascii=False,
        )
    )


def parse_args():
    parser = argparse.ArgumentParser(
        description="Convert a natural language request into a Home Assistant automation."
    )
    parser.add_argument("request", help="Request in natural language.")
    parser.add_argument(
        "-m",
        "--model",
        default=None,
        help="Model profile from config, optionally with model override, e.g. qwen or qwen:qwen3:32b.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    main()