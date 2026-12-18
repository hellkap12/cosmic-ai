import os
from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from google import genai
from google.genai import types
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
import urllib.request
import json

app = FastAPI()

# Kliens inicializálása a GEMINI_API_KEY környezeti változóból
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
GOOGLE_CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID", "")

class ChatRequest(BaseModel):
    message: str
    history: list = []

class GoogleAuthRequest(BaseModel):
    credential: str

class GoogleTokenRequest(BaseModel):
    access_token: str

@app.get("/")
def read_index():
    return FileResponse("index.html")

@app.get("/api/config")
def get_config():
    return {"google_client_id": GOOGLE_CLIENT_ID}

@app.get("/avatar.png")
def get_avatar():
    if os.path.exists("avatar.png"):
        return FileResponse("avatar.png")
    return JSONResponse({"error": "Nincs avatar.png a mappában"}, status_code=404)

@app.post("/api/auth/google")
def auth_google(req: GoogleAuthRequest):
    if not GOOGLE_CLIENT_ID:
        return JSONResponse({"error": "Hiányzik a GOOGLE_CLIENT_ID a szerveren"}, status_code=500)
    try:
        idinfo = id_token.verify_oauth2_token(
            req.credential,
            google_requests.Request(),
            GOOGLE_CLIENT_ID,
        )
        return {
            "user": {
                "id": idinfo.get("sub"),
                "name": idinfo.get("name") or idinfo.get("email"),
                "email": idinfo.get("email"),
                "picture": idinfo.get("picture"),
            }
        }
    except Exception as e:
        return JSONResponse({"error": f"Érvénytelen Google token: {e}"}, status_code=401)

@app.post("/api/auth/google-token")
def auth_google_token(req: GoogleTokenRequest):
    if not req.access_token:
        return JSONResponse({"error": "Hiányzik az access_token"}, status_code=400)
    try:
        request_obj = urllib.request.Request(
            "https://www.googleapis.com/oauth2/v3/userinfo",
            headers={"Authorization": f"Bearer {req.access_token}"},
        )
        with urllib.request.urlopen(request_obj, timeout=10) as resp:
            info = json.loads(resp.read().decode("utf-8"))
        if not info.get("sub"):
            return JSONResponse({"error": "Érvénytelen Google profil"}, status_code=401)
        return {
            "user": {
                "id": info.get("sub"),
                "name": info.get("name") or info.get("email"),
                "email": info.get("email"),
                "picture": info.get("picture"),
            }
        }
    except Exception as e:
        return JSONResponse({"error": f"Google belépési hiba: {e}"}, status_code=401)

@app.post("/api/chat")
def chat(req: ChatRequest):
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=req.message,
            config=types.GenerateContentConfig(
                system_instruction=(
                    "A te neved Cosmic AI. Te egy saját, segítőkész, "
                    "barátságos mesterséges intelligencia asszisztens vagy. "
                    "Mindig magyarul, érthetően és lényegretörően válaszolj."
                )
            ),
        )
        return {"reply": response.text}
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)
