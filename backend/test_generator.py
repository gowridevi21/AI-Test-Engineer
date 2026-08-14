import json
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.2"


def generate_test_cases(user_story: str):
    prompt = f"""
You are a senior QA automation engineer.

Generate exactly 10 professional software test cases for this user story:

{user_story}

Return ONLY valid JSON.

Use this exact structure:

{{
  "test_cases": [
    {{
      "id": "TC-001",
      "title": "Valid Login",
      "type": "Positive",
      "priority": "High",
      "preconditions": [
        "User has a registered account"
      ],
      "steps": [
        "Open the login page",
        "Enter a valid email",
        "Enter a valid password",
        "Click the Login button"
      ],
      "expected_result": "User logs in successfully"
    }}
  ]
}}

Requirements:
- Include positive tests
- Include negative tests
- Include edge cases
- Include validation tests
- Use TC-001 through TC-010
- Priority must be High, Medium, or Low
- Return JSON only
- Do not use markdown
- Do not include explanations outside the JSON
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False,
            "format": "json"
        },
        timeout=120
    )

    response.raise_for_status()

    data = response.json()
    ai_response = data["response"]

    try:
        parsed_result = json.loads(ai_response)
    except json.JSONDecodeError:
        return {
            "user_story": user_story,
            "error": "AI returned invalid JSON",
            "raw_response": ai_response
        }

    return {
        "user_story": user_story,
        "test_cases": parsed_result.get("test_cases", [])
    }

def generate_playwright_script(test_case: dict):
    prompt = f"""
You are a senior QA automation engineer.

Generate a Playwright test script in Python for this test case:

Title: {test_case.get("title")}
Type: {test_case.get("type")}
Priority: {test_case.get("priority")}
Preconditions: {test_case.get("preconditions")}
Steps: {test_case.get("steps")}
Expected Result: {test_case.get("expected_result")}

Requirements:
- Use Python Playwright
- Use pytest style
- Keep the code clean and readable
- Return only Python code
- Do not include markdown fences
- Do not include explanations
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False
        },
        timeout=120
    )

    response.raise_for_status()

    data = response.json()

    script = data["response"].strip()

    if script.startswith("```python"):
        script = script[len("```python"):].strip()

    if script.startswith("```"):
        script = script[3:].strip()

    if script.endswith("```"):
        script = script[:-3].strip()

    return {
        "playwright_script": script
    }