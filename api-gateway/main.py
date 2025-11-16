from fastapi import FastAPI, Request
import httpx

app = FastAPI(title="API Gateway")

AUTH_URL = "http://auth-service:8001"
CHATBOT_URL = "http://chatbot-service:8002"
CONFIG_URL = "http://user-config-service:8003"

@app.api_route("/{path:path}", methods=["GET", "POST"])
async def proxy(path: str, request: Request):

    service = None
    if path.startswith("auth"):
        service = AUTH_URL
    elif path.startswith("chatbot"):
        service = CHATBOT_URL
    elif path.startswith("config"):
        service = CONFIG_URL
    else:
        return {"error": "Ruta no encontrada"}

    async with httpx.AsyncClient() as client:
        resp = await client.request(
            request.method,
            f"{service}/{path}",
            json=await request.json(),
        )
        return resp.json()
