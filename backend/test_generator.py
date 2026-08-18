import json
import requests
import subprocess
import tempfile
import os
import ast

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.2"


# =========================================================
# 1. GENERATE TEST CASES
# =========================================================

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
        "Enter a valid username",
        "Enter a valid password",
        "Click the Login button"
      ],
      "expected_result": "User logs in successfully"
    }}
  ]
}}

Requirements:
- Generate exactly 10 test cases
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
            "raw_response": ai_response,
            "test_cases": []
        }

    return {
        "user_story": user_story,
        "test_cases": parsed_result.get("test_cases", [])
    }


# =========================================================
# 2. GENERATE PLAYWRIGHT AUTOMATION
# =========================================================

def generate_playwright_script(test_case: dict, app_url: str, page_elements: dict = None):
    if page_elements is None:
        page_elements = {}

    prompt = f"""
You are a senior QA automation engineer.

Generate ONE executable Playwright test using Python.

Application URL:
{app_url}
REAL PAGE ELEMENTS DETECTED FROM THE WEBSITE:
{json.dumps(page_elements, indent=2)}

IMPORTANT:
- Use the detected page elements above when choosing selectors.
- Prefer element IDs when an ID is available.
- Do not invent selectors when a matching detected element exists.
Test case information:

Title:
{test_case.get("title")}

Type:
{test_case.get("type")}

Priority:
{test_case.get("priority")}

Preconditions:
{test_case.get("preconditions")}

Steps:
{test_case.get("steps")}

Expected Result:
{test_case.get("expected_result")}


STRICT REQUIREMENTS:

- Use exactly this import:
  from playwright.sync_api import sync_playwright

- Start the test exactly like this:

from playwright.sync_api import sync_playwright

def test_example():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

- Do NOT use sync_playwright.connect()
- Do NOT use import sync_playwright
- Do NOT use async or await
- Use Python Playwright SYNC API only
- Import sync_playwright from playwright.sync_api
- Do NOT use async
- Do NOT use await
- Do NOT use TestClient
- Do NOT create a test class
- Do NOT call pytest.main()
- Create exactly one function whose name starts with test_
- Use the provided Application URL exactly
- Generate valid executable Python
- Keep the test simple
- Close the browser at the end
- Return ONLY Python code
- Do NOT use markdown fences
- Do NOT include explanations


IMPORTANT FOR SAUCEDEMO:

If the Application URL contains "saucedemo.com", use the real
SauceDemo selectors and credentials below when appropriate.

Username selector:
#user-name

Password selector:
#password

Login button selector:
#login-button

Valid username:
standard_user

Valid password:
secret_sauce

After successful login, verify that:

"inventory" is contained in page.url

For a successful login test, the important commands should be
equivalent to:

page.fill("#user-name", "standard_user")
page.fill("#password", "secret_sauce")
page.click("#login-button")
page.wait_for_url("**/inventory.html")
assert "inventory" in page.url

Do NOT invent different selectors for these SauceDemo elements.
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

    # Remove markdown code fences if the AI adds them anyway
    script = script.replace("```python", "")
    script = script.replace("```py", "")
    script = script.replace("```", "")
    script = script.strip()

    # Check whether generated Python is syntactically valid
    try:
        ast.parse(script)

    except SyntaxError as error:
        return {
            "playwright_script": script,
            "valid_python": False,
            "syntax_error": str(error)
        }

    return {
        "playwright_script": script,
        "valid_python": True,
        "syntax_error": None
    }


# =========================================================
# 3. RUN PLAYWRIGHT TEST
# =========================================================

def run_playwright_test(script: str):

    # Validate again before executing
    try:
        ast.parse(script)

    except SyntaxError as error:
        return {
            "status": "error",
            "output": "",
            "error": f"Invalid Python syntax: {error}"
        }

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".py",
            delete=False,
            encoding="utf-8"
        ) as temp_file:

            temp_file.write(script)
            temp_path = temp_file.name

        result = subprocess.run(
            [
                "python",
                "-m",
                "pytest",
                temp_path,
                "-q"
            ],
            capture_output=True,
            text=True,
            timeout=60
        )

        if result.returncode == 0:
            status = "passed"
        else:
            status = "failed"

        return {
            "status": status,
            "output": result.stdout,
            "error": result.stderr
        }

    except subprocess.TimeoutExpired:

        return {
            "status": "timeout",
            "output": "",
            "error": "Test exceeded 60 seconds"
        }

    except Exception as error:

        return {
            "status": "error",
            "output": "",
            "error": str(error)
        }

    finally:

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)