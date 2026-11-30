from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
from ollama import chat
from typing import List, Optional

app = FastAPI(title="SearXNG + Ollama API")

# Permitir llamadas desde tu sitio Jekyll (ajusta el origen si es necesario)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # En producción pon tu dominio
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ================== CONFIGURACIÓN ==================
SEARXNG_URL = "http://localhost:8080/search"
MODEL = "llama3.2"                # Cambia por el modelo que uses
NUM_RESULTS = 20
# ===================================================

class SearchRequest(BaseModel):
    query: str
    num_results: Optional[int] = NUM_RESULTS

class ResultItem(BaseModel):
    title: str
    url: str
    content: str

class SearchResponse(BaseModel):
    results: List[ResultItem]
    summary: str

def search_searxng(query: str, num_results: int = 20) -> list[dict]:
    params = {
        "q": query,
        "format": "json",
        "language": "es",
        "pageno": 1,
    }
    try:
        response = requests.get(SEARXNG_URL, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
        return data.get("results", [])[:num_results]
    except Exception as e:
        print(f"Error SearXNG: {e}")
        return []

def summarize_with_ollama(query: str, search_results: str) -> str:
    prompt = f"""Eres un asistente de investigación preciso y conciso.

El usuario preguntó: "{query}"

Aquí están los resultados de búsqueda:

{search_results}

Por favor, genera un **resumen claro y útil** basado en estos resultados.
- Incluye los puntos más importantes
- Menciona las fuentes más relevantes
- Si hay información contradictoria, indícalo
- Responde en español
- Usa formato markdown limpio
"""
    try:
        response = chat(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0.3}
        )
        return response.message.content
    except Exception as e:
        return f"❌ Error al generar resumen con Ollama: {e}"

@app.post("/api/search", response_model=SearchResponse)
async def search(request: SearchRequest):
    def clean_url(url: str) -> str:
        if not url:
            return url
        if "go/v1/" in url:
            idx = url.find("/go/v1/")
            if idx != -1:
                return "https://search.brave.com" + url[idx:]
        return url

    if not request.query.strip():
        raise HTTPException(status_code=400, detail="La consulta no puede estar vacía")

    results = search_searxng(request.query, request.num_results)

    if not results:
        return SearchResponse(results=[], summary="No se encontraron resultados.")

    # Preparar resultados limpios
    clean_results = []
    formatted = []
    for i, r in enumerate(results, 1):
        title = r.get("title", "Sin título")
        url = clean_url(r.get("url", ""))
        content = r.get("content", "Sin descripción")
        
        clean_results.append(ResultItem(title=title, url=url, content=content))
        formatted.append(f"{i}. **{title}**\n   URL: {url}\n   Resumen: {content}\n")

    search_text = "\n".join(formatted)

    # Intentar generar resumen con Ollama (con protección)
    try:
        summary = summarize_with_ollama(request.query, search_text)
    except Exception as e:
        summary = f"⚠️ No se pudo generar el resumen con Ollama.\nError: {str(e)}"

    return SearchResponse(results=clean_results, summary=summary)

@app.get("/")
def root():
    return {"status": "ok", "message": "SearXNG + Ollama API funcionando"}
