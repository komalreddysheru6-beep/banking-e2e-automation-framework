import json
import requests

from config.settings import BASE_URL, API_TIMEOUT


class AITestGenerator:

    def fetch_openapi(self):
        response = requests.get(
            f"{BASE_URL}/openapi.json",
            timeout=API_TIMEOUT
        )

        response.raise_for_status()
        return response.json()

    def extract_endpoints(self, specification):
        endpoints = []

        for path, operations in specification.get("paths", {}).items():
            for method, details in operations.items():
                if method.lower() not in {
                    "get", "post", "put", "patch", "delete"
                }:
                    continue

                endpoints.append({
                    "path": path,
                    "method": method.upper(),
                    "summary": details.get("summary", ""),
                    "parameters": details.get("parameters", []),
                    "request_body": details.get("requestBody", {}),
                    "responses": details.get("responses", {}),
                    "security": details.get("security", [])
                })

        return endpoints

    def generate_prompt(self, endpoint, schemas=None):
        context = {
            "endpoint": endpoint,
            "schemas": schemas or {}
        }

        return (
            "Act as a senior SDET testing a simulated banking API.\n"
            "Generate positive, negative, boundary and security tests.\n"
            "Include test ID, preconditions, request data, expected "
            "status and assertions.\n"
            "Use integer paise for monetary values.\n"
            "Do not invent undocumented business rules. "
            "Flag assumptions for human review.\n"
            "Return structured JSON test case suggestions.\n\n"
            + json.dumps(context, indent=2)
        )
