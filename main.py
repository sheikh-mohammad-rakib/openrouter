import os
import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware

# Load environment variables from .env file
load_dotenv()

# Initialize FastAPI app
app = FastAPI(title="AI Agent API")

# Enable CORS (Allows a web frontend to communicate with this backend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, replace "*" with your frontend's actual URL
    allow_methods=["*"],
    allow_headers=["*"],
)

# Fetch the OpenRouter key
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

# Define the structure of the incoming request
class ChatRequest(BaseModel):
    message: str

# --- Routes ---

@app.get("/")
async def root():
    """Health check route to verify the server is running."""
    return {"status": "Agent API is running successfully!"}

@app.post("/api/chat")
async def chat_with_agent(request: ChatRequest):
    """Takes a message, sends it to OpenRouter, and returns the AI's reply."""
    if not OPENROUTER_API_KEY:
        raise HTTPException(status_code=500, detail="OpenRouter API key missing from environment.")

    try:
        response = requests.post(
            url="https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "openrouter/free", # Change this to a paid model for production stability
                "messages": [{"role": "user", "content": request.message}]
            }
        )
        
        # Check if OpenRouter returned an error (e.g., rate limit, bad API key)
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail=response.text)

        data = response.json()
        return {"reply": data["choices"][0]["message"]["content"]}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))