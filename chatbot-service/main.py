import os
import requests
from fastapi import FastAPI, HTTPException, Security, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import APIKeyHeader, APIKeyQuery
from pydantic import BaseModel
from dotenv import load_dotenv
import uvicorn

# 🔹 Importar el módulo de recuperación de contexto
from utils.context_retriever import get_context_from_file

# ===============================
# 1️⃣ Cargar variables de entorno
# ===============================
load_dotenv()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY") or os.getenv("OPENAI_API_KEY")
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"
if not DEEPSEEK_API_KEY:
    raise KeyError("❌ Falta configurar DEEPSEEK_API_KEY en el archivo .env")

ACCEPTED_API_KEY = os.getenv("ACCEPTED_API_KEY", "123456")

# ===============================
# 2️⃣ Configuración de FastAPI
# ===============================
app = FastAPI(title="Chatbot RAG con DeepSeek", version="1.3")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===============================
# 3️⃣ Seguridad (API Key)
# ===============================
api_key_query = APIKeyQuery(name="api-key", auto_error=False)
api_key_header = APIKeyHeader(name="x-api-key", auto_error=False)

def get_api_key(
    api_key_query: str = Security(api_key_query),
    api_key_header: str = Security(api_key_header),
) -> str:
    if api_key_query == ACCEPTED_API_KEY or api_key_header == ACCEPTED_API_KEY:
        return ACCEPTED_API_KEY
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="API Key inválida o faltante",
    )

# ===============================
# 4️⃣ Modelo de entrada
# ===============================
class UserInputIn(BaseModel):
    prompt: str

# ===============================
# 5️⃣ Ruta raíz (prueba)
# ===============================
@app.get("/")
async def root():
    return {"message": "✅ Servidor FastAPI con DeepSeek + RAG funcionando correctamente."}

# ===============================
# 6️⃣ Endpoint del chatbot (RAG)
# ===============================
@app.post("/")
async def chat(user_input: UserInputIn, api_key: str = Security(get_api_key)):
    # 🔍 Recuperar contexto desde base_conocimiento.txt
    contexto = get_context_from_file(user_input.prompt)
    print("\n📘 Contexto recuperado:\n", contexto[:400], "\n---")

    # 🧩 Construir los mensajes para el modelo
    messages = [
        {
            "role": "system",
            "content": (
                "Eres un asistente especializado en trámites universitarios. "
                "Responde solo con base en el contexto proporcionado. "
                "Si el contexto no contiene la información, responde exactamente: "
                "'No se encontró información sobre ese trámite en la base de conocimientos.'"
            ),
        },
        {
            "role": "system",
            "content": f"Contexto de referencia:\n{contexto}",
        },
        {
            "role": "user",
            "content": user_input.prompt,
        },
    ]

    # 🚀 Enviar solicitud a la API de DeepSeek
    try:
        response = requests.post(
            DEEPSEEK_API_URL,
            headers={
                "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "deepseek-chat",
                "messages": messages,
                "temperature": 0.3,
                "max_tokens": 600,
            },
            timeout=60,
        )
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=500, detail=f"⚠️ Error al conectar con DeepSeek: {e}")

    if response.status_code != 200:
        raise HTTPException(status_code=response.status_code, detail=response.text)

    data = response.json()
    bot_message = data.get("choices", [{}])[0].get("message", {}).get("content", "")

    return {
        "response": bot_message,
        "contexto_usado": contexto,
    }

# ===============================
# 7️⃣ Ejecución local
# ===============================
if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
