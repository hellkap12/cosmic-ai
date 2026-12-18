import os
from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from google import genai
from google.genai import types

app = FastAPI()

# Kliens inicializálása a GEMINI_API_KEY környezeti változóból
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

# Bejövő chat üzenet formátuma
class ChatRequest(BaseModel):
    message: str
    history: list = []

# Főoldal kiszolgálása (index.html)
@app.get("/")
def read_index():
    return FileResponse("index.html")

# Profilkép kiszolgálása (ha majd berakod a mappába avatar.png néven)
@app.get("/avatar.png")
def get_avatar():
    if os.path.exists("avatar.png"):
        return FileResponse("avatar.png")
    return JSONResponse({"error": "Nincs avatar.png a mappában"}, status_code=404)

# Chat végpont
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