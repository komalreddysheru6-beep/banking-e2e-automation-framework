import json

from config.settings import REPORT_DIR
from ai_assistant.test_generator import AITestGenerator


def main():
    generator = AITestGenerator()

    specification = generator.fetch_openapi()
    endpoints = generator.extract_endpoints(specification)

    schemas = specification.get(
        "components", {}
    ).get("schemas", {})

    results = []

    for endpoint in endpoints:
        results.append({
            "method": endpoint["method"],
            "path": endpoint["path"],
            "prompt": generator.generate_prompt(
                endpoint, schemas
            )
        })

    output_dir = REPORT_DIR / "ai"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / "api_test_prompts.json"

    output_file.write_text(
        json.dumps(results, indent=2),
        encoding="utf-8"
    )

    print(f"API endpoints discovered: {len(endpoints)}")
    print(f"AI-ready prompts generated: {len(results)}")
    print(f"Report saved: {output_file}")


if __name__ == "__main__":
    main()
