import requests
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
from fastapi import FastAPI
from pydantic import BaseModel
from test_generator import (
    generate_test_cases,
    generate_playwright_script,
    run_playwright_test,
)
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="AI-Test-Engineer API",
    description="Backend API for AI-powered software testing and automation.",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

class UserStoryRequest(BaseModel):
    user_story: str

@app.get("/")
def home():
    return {
        "message": "AI-Test-Engineer API is running",
        "status": "success"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }

@app.post("/generate-tests")
def create_test_cases(request: UserStoryRequest):
    return generate_test_cases(request.user_story)

class PlaywrightRequest(BaseModel):
    test_case: dict
    app_url: str

@app.post("/generate-playwright")
def create_playwright_script(request: PlaywrightRequest):

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        page.goto(
            request.app_url,
            wait_until="domcontentloaded",
            timeout=30000
        )

        inputs = page.locator("input").evaluate_all("""
            elements => elements.map(el => ({
                type: el.type,
                name: el.name,
                id: el.id,
                placeholder: el.placeholder
            }))
        """)

        buttons = page.locator(
            "button, input[type='submit']"
        ).evaluate_all("""
            elements => elements.map(el => ({
                text: el.innerText || el.value || "",
                id: el.id,
                type: el.type,
                name: el.name
            }))
        """)

        links = page.locator("a").evaluate_all("""
            elements => elements.map(el => ({
                text: el.innerText.trim(),
                href: el.href,
                id: el.id
            }))
        """)

        textareas = page.locator("textarea").evaluate_all("""
            elements => elements.map(el => ({
                name: el.name,
                id: el.id,
                placeholder: el.placeholder
            }))
        """)

        selects = page.locator("select").evaluate_all("""
            elements => elements.map(el => ({
                name: el.name,
                id: el.id,
                options: Array.from(el.options).map(option => ({
                    text: option.text,
                    value: option.value
                }))
            }))
        """)

        browser.close()

    page_elements = {
        "inputs": inputs,
        "buttons": buttons,
        "links": links,
        "textareas": textareas,
        "selects": selects
    }

    return generate_playwright_script(
        request.test_case,
        request.app_url,
        page_elements
    )

class RunPlaywrightRequest(BaseModel):
    script: str

@app.post("/run-playwright")
def run_playwright(request: RunPlaywrightRequest):
    return run_playwright_test(request.script)

class AnalyzePageRequest(BaseModel):
    url: str


@app.post("/analyze-page")
def analyze_page(request: AnalyzePageRequest):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        page.goto(
            request.url,
            wait_until="domcontentloaded",
            timeout=30000
        )

        inputs = page.locator("input").evaluate_all("""
            elements => elements.map(el => ({
                type: el.type,
                name: el.name,
                id: el.id,
                placeholder: el.placeholder
            }))
        """)

        buttons = page.locator(
            "button, input[type='submit']"
        ).evaluate_all("""
            elements => elements.map(el => ({
                text: el.innerText || el.value || "",
                id: el.id,
                type: el.type,
                name: el.name
            }))
        """)

        links = page.locator("a").evaluate_all("""
            elements => elements.map(el => ({
                text: el.innerText.trim(),
                href: el.href,
                id: el.id
            }))
        """)

        textareas = page.locator("textarea").evaluate_all("""
            elements => elements.map(el => ({
                name: el.name,
                id: el.id,
                placeholder: el.placeholder
            }))
        """)

        selects = page.locator("select").evaluate_all("""
            elements => elements.map(el => ({
                name: el.name,
                id: el.id,
                options: Array.from(el.options).map(option => ({
                    text: option.text,
                    value: option.value
                }))
            }))
        """)

        title = page.title()

        browser.close()

        return {
            "url": request.url,
            "title": title,
            "inputs": inputs,
            "buttons": buttons,
            "links": links,
            "textareas": textareas,
            "selects": selects
        }