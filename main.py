# main.py (نسخة ثابتة لتشغيل /health ثم البناء عليها)
import os
from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
from dotenv import load_dotenv
from fastapi import HTTPException, Header
from pydantic import BaseModel
from typing import Optional, Dict, Any
# حمّل .env
load_dotenv()

# اقرأ البيئة (بدون إيقاف السيرفر)
SHOPIFY_STORE = os.getenv("SHOPIFY_STORE")
SHOPIFY_ADMIN_API_TOKEN = os.getenv("SHOPIFY_ADMIN_API_TOKEN")
ALLOW_ORIGINS = [o.strip() for o in (os.getenv("ALLOW_ORIGINS", "").split(",")) if o.strip()]
ELEVENLABS_AGENT_ID = os.getenv("ELEVENLABS_AGENT_ID", "")
SERVER_TOOL_TOKEN = os.getenv("SERVER_TOOL_TOKEN", "")

# فلاغ بسيط لمعرفة هل Shopify متاح
SHOPIFY_ENABLED = bool(SHOPIFY_STORE and SHOPIFY_ADMIN_API_TOKEN)

app = FastAPI(title="Health-first")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOW_ORIGINS or ["*"],  # مؤقتًا
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"ok": True, "shopify_ready": SHOPIFY_ENABLED, "agent": ELEVENLABS_AGENT_ID}

# (اختياري) هيكل طلب الأدوات — هنستخدمه لاحقًا
class ToolRequest(BaseModel):
    tool_name: str
    parameters: Dict[str, Any] = {}

class ToolRequest(BaseModel):
    tool_name: str
    parameters: Dict[str, Any] = {}

def _auth_ok(authorization: Optional[str]) -> bool:
    return bool(
        authorization and authorization.startswith("Bearer ")
        and authorization.split(" ", 1)[1] == SERVER_TOOL_TOKEN
    )

@app.post("/tools/ping")
def ping_tool(req: ToolRequest, authorization: Optional[str] = Header(None)):
    if not _auth_ok(authorization):
        raise HTTPException(status_code=401, detail="Unauthorized")
    return {"ok": True, "echo": req.parameters}