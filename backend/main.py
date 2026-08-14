from fastapi import FastAPI
from pydantic import BaseModel
from test_generator import generate_test_cases, generate_playwright_script
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="AI-Test-Engineer API",
    description="Backend API for AI-powered software testing and automation.",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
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

@app.post("/generate-playwright")
def create_playwright_script(request: PlaywrightRequest):
    return generate_playwright_script(request.test_case)