import base64
import json
import os
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests
from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from google import genai
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token
from google.genai import types
from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parent
CHATS_DIR = BASE_DIR / "data" / "chats"
CHATS_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Cosmic AI")


class Attachment(BaseModel):
    name: str
    mime_type: str
    data_base64: str


class ChatMessage(BaseModel):
    role: str
    text: str


class ChatRequest(BaseModel):
    message: str = ""
    history: List[ChatMessage] = []
    attachments: List[Attachment] = []
    use_search: bool = False


class ImageRequest(BaseModel):
    prompt: str


class TitleRequest(BaseModel):
    message: str = ""
    reply: str = ""


class GoogleCredentialRequest(BaseModel):
    credential: str


class GoogleTokenRequest(BaseModel):
    access_token: str


class ChatsSaveRequest(BaseModel):
    sessions: List[Dict[str, Any]] = []


def get_client() -> genai.Client:
    api_key = (os.environ.get("GEMINI_API_KEY") or "").strip()
    if not api_key:
        raise RuntimeError("Hiányzik a GEMINI_API_KEY környezeti változó.")
    return genai.Client(api_key=api_key)


def _safe_user_id(user_id: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]", "_", (user_id or "").strip())
    return cleaned[:128] or "guest"


def _user_chat_file(user_id: str) -> Path:
    return CHATS_DIR / f"{_safe_user_id(user_id)}.json"


def _is_retryable_error(err_str: str) -> bool:
    low = err_str.lower()
    return (
        "503" in err_str
        or "unavailable" in low
        or "high demand" in low
        or "429" in err_str
        or "resource_exhausted" in low
    )


@app.get("/")
async def root():
    index_path = BASE_DIR / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return JSONResponse({"error": "index.html nem található"}, status_code=404)


@app.get("/avatar.png")
async def avatar():
    avatar_path = BASE_DIR / "avatar.png"
    if avatar_path.exists():
        return FileResponse(avatar_path, media_type="image/png")
    return JSONResponse({"error": "avatar.png nem található"}, status_code=404)


@app.get("/api/config")
async def get_config():
    return {
        "google_client_id": (os.environ.get("GOOGLE_CLIENT_ID") or "").strip(),
    }


@app.post("/api/auth/google")
async def auth_google_credential(req: GoogleCredentialRequest):
    client_id = (os.environ.get("GOOGLE_CLIENT_ID") or "").strip()
    if not client_id:
        return JSONResponse({"error": "Hiányzik a GOOGLE_CLIENT_ID a szerveren."}, status_code=500)
    try:
        info = id_token.verify_oauth2_token(req.credential, google_requests.Request(), client_id)
        user = {
            "id": info.get("sub", ""),
            "name": info.get("name") or info.get("email") or "Felhasználó",
            "email": info.get("email") or "",
            "picture": info.get("picture") or "",
        }
        if not user["id"]:
            return JSONResponse({"error": "Érvénytelen Google azonosító."}, status_code=401)
        return {"user": user}
    except Exception as e:
        return JSONResponse({"error": f"Google belépési hiba: {e}"}, status_code=401)


@app.post("/api/auth/google-token")
async def auth_google_token(req: GoogleTokenRequest):
    token = (req.access_token or "").strip()
    if not token:
        return JSONResponse({"error": "Hiányzó access_token."}, status_code=400)
    try:
        r = requests.get(
            "https://www.googleapis.com/oauth2/v3/userinfo",
            headers={"Authorization": f"Bearer {token}"},
            timeout=15,
        )
        if r.status_code != 200:
            return JSONResponse({"error": "Érvénytelen Google token."}, status_code=401)
        info = r.json()
        user = {
            "id": info.get("sub", ""),
            "name": info.get("name") or info.get("email") or "Felhasználó",
            "email": info.get("email") or "",
            "picture": info.get("picture") or "",
        }
        if not user["id"]:
            return JSONResponse({"error": "Nem sikerült kiolvasni a Google profilt."}, status_code=401)
        return {"user": user}
    except Exception as e:
        return JSONResponse({"error": f"Google profil lekérési hiba: {e}"}, status_code=502)


@app.get("/api/chats/{user_id}")
async def get_chats(user_id: str):
    path = _user_chat_file(user_id)
    if not path.exists():
        return {"sessions": []}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("sessions"), list):
            return {"sessions": data["sessions"]}
        return {"sessions": []}
    except Exception:
        return {"sessions": []}


@app.put("/api/chats/{user_id}")
async def put_chats(user_id: str, req: ChatsSaveRequest):
    path = _user_chat_file(user_id)
    try:
        payload = {"sessions": req.sessions[:100]}
        path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        return {"ok": True}
    except Exception as e:
        return JSONResponse({"error": f"Mentési hiba: {e}"}, status_code=500)


@app.post("/api/title")
async def generate_title(req: TitleRequest):
    seed = (req.message or req.reply or "").strip()
    if not seed:
        return {"title": "Új csevegés"}
    try:
        client = get_client()
        prompt = (
            "Adj egy nagyon rövid (max 3-4 szavas), magyar nyelvű címet ennek a beszélgetésnek, "
            "idézőjelek és írásjelek nélkül.\n"
            f"Üzenet: {req.message[:200]}\nVálasz: {req.reply[:200]}"
        )
        resp = client.models.generate_content(
            model=os.environ.get("GEMINI_TITLE_MODEL", "gemini-3.8-flash").strip() or "gemini-3.8-flash",
            contents=prompt,
        )
        title = (getattr(resp, "text", "") or "").strip().strip('"').strip("'")
        if title:
            return {"title": title[:32]}
    except Exception:
        pass
    return {"title": seed[:28]}


@app.post("/api/chat")
async def chat_endpoint(req: ChatRequest):
    msg = (req.message or "").strip()
    if not msg and not req.attachments:
        return JSONResponse({"error": "Írj be egy üzenetet vagy csatolj fájlt."}, status_code=400)

    try:
        client = get_client()
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)

    contents: List[Any] = []
    for item in req.history[-12:]:
        role = "user" if item.role == "user" else "model"
        if item.text:
            contents.append(types.Content(role=role, parts=[types.Part.from_text(text=item.text)]))

    current_parts: List[Any] = []
    for att in req.attachments:
        try:
            raw = base64.b64decode(att.data_base64)
            mime = (att.mime_type or "application/octet-stream").strip()
            if mime.startswith("text/") or mime in ("application/json", "application/xml"):
                text_preview = raw.decode("utf-8", errors="replace")[:12000]
                current_parts.append(types.Part.from_text(text=f"[Fájl: {att.name}]\n{text_preview}"))
            else:
                current_parts.append(types.Part.from_bytes(data=raw, mime_type=mime))
        except Exception as e:
            current_parts.append(types.Part.from_text(text=f"[Csatolmány hiba ({att.name}): {e}]"))

    current_parts.append(types.Part.from_text(text=msg or "Elemezd a csatolt fájlt."))
    contents.append(types.Content(role="user", parts=current_parts))

    primary_model = (os.environ.get("GEMINI_CHAT_MODEL") or "gemini-3.8-flash").strip()
    fallback_models = [primary_model, "gemini-3.8-flash", "gemini-2.5-flash"]
    seen: List[str] = []
    models_to_try: List[str] = []
    for m in fallback_models:
        if m and m not in seen:
            seen.append(m)
            models_to_try.append(m)

    config = types.GenerateContentConfig(
        system_instruction="Te a Cosmic AI vagy. Segítőkész, pontos, természetes magyar nyelven válaszolj.",
    )
    if req.use_search:
        config.tools = [{"google_search": {}}]

    last_err = ""
    for model_name in models_to_try:
        for attempt in range(2):
            try:
                resp = client.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=config,
                )
                reply = (getattr(resp, "text", "") or "").strip()
                if reply:
                    return {"reply": reply}
                last_err = "Üres válasz érkezett a modelltől."
            except Exception as e:
                last_err = str(e)
                if _is_retryable_error(last_err) and attempt == 0:
                    time.sleep(1.2)
                    continue
                break

    return JSONResponse({"error": f"AI hiba: {last_err}"}, status_code=503)


@app.post("/api/image")
async def generate_image(req: ImageRequest):
    prompt = (req.prompt or "").strip()
    if not prompt:
        return JSONResponse({"error": "Adj meg egy képleírást."}, status_code=400)

    # 1. Próbálkozás Gemini képalkotással
    try:
        client = get_client()
        response = client.models.generate_content(
            model=(os.environ.get("GEMINI_IMAGE_MODEL") or "gemini-3.1-flash-image").strip(),
            contents=prompt,
            config=types.GenerateContentConfig(response_modalities=["IMAGE", "TEXT"]),
        )
        for cand in getattr(response, "candidates", []) or []:
            content = getattr(cand, "content", None)
            for part in getattr(content, "parts", []) or []:
                inline = getattr(part, "inline_data", None)
                if inline and getattr(inline, "data", None):
                    raw = inline.data
                    b64 = base64.b64encode(raw).decode("utf-8") if isinstance(raw, (bytes, bytearray)) else str(raw)
                    mime = getattr(inline, "mime_type", None) or "image/png"
                    return {"reply": f"Elkészült kép: {prompt}", "image_base64": b64, "mime_type": mime}
    except Exception as e:
        err_str = str(e)
        is_quota = "429" in err_str or "RESOURCE_EXHAUSTED" in err_str or "quota" in err_str.lower()
        if not is_quota:
            return JSONResponse({"error": f"Képgenerálási hiba: {err_str}"}, status_code=500)

    # 2. 0 Ft-os tartalék: Hugging Face Inference API (HF_TOKEN szükséges)
    hf_token = (os.environ.get("HF_TOKEN") or "").strip()
    if not hf_token:
        return JSONResponse(
            {"error": "A Gemini képalkotás kvótája elfogyott, és nincs beállítva HF_TOKEN a Render Environment fülön."},
            status_code=429,
        )

    hf_model = (os.environ.get("HF_IMAGE_MODEL") or "black-forest-labs/FLUX.1-schnell").strip()
    hf_models: List[str] = []
    for m in [
        hf_model,
        "black-forest-labs/FLUX.1-schnell",
        "stabilityai/stable-diffusion-xl-base-1.0",
        "runwayml/stable-diffusion-v1-5",
    ]:
        if m and m not in hf_models:
            hf_models.append(m)

    last_hf_err = ""
    for model_id in hf_models:
        hf_url = f"https://router.huggingface.co/hf-inference/models/{model_id}"
        try:
            r = requests.post(
                hf_url,
                headers={"Authorization": f"Bearer {hf_token}", "Accept": "image/png"},
                json={"inputs": prompt},
                timeout=90,
            )
            if r.status_code == 200:
                content_type = r.headers.get("content-type", "image/png")
                if "image" in content_type:
                    b64 = base64.b64encode(r.content).decode("utf-8")
                    return {
                        "reply": f"Elkészült kép (Hugging Face - {model_id}): {prompt}",
                        "image_base64": b64,
                        "mime_type": content_type,
                    }
                last_hf_err = "A Hugging Face nem képet adott vissza."
            else:
                last_hf_err = f"({r.status_code}) {r.text[:250]}"
        except Exception as e:
            last_hf_err = f"hálózati hiba: {e}"

    return JSONResponse(
        {"error": f"Hugging Face képgenerálási hiba: {last_hf_err}"},
        status_code=502,
    )
