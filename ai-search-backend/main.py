from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
from ollama import chat
from typing import List, Optional

app = FastAPI(title="SearXNG + Ollama API")

# Permitir llamadas desde tu sitio Jekyll
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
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
    prompt = f"""Eres un periodista y analista de noticias extremadamente preciso, objetivo y orientado a hechos.

Consulta del usuario: "{query}"

Aquí están los 5 resultados más relevantes de la búsqueda:

{search_results}

INSTRUCCIONES ESTRICTAS:

1. Genera primero un resumen factual de aproximadamente 200 palabras basado **solo** en la información de estos resultados.
2. El resumen debe intentar interpretar la noticia o tema principal que contenga **todas las palabras clave** de la consulta.
3. Sé conciso, claro y orientado a hechos (fact-oriented).
4. Evita al máximo las especulaciones, opiniones o conclusiones no respaldadas por los textos.
5. Después de ese resumen de ~200 palabras, mejora y amplía el mismo texto hasta llegar a aproximadamente **300 palabras**.
6. El resumen final de 300 palabras debe estar:
   - Bien estructurado con párrafos claros
   - Un poco más detallado
   - Optimizado para SEO (usa las palabras clave de forma natural)
7. Al final del resumen, incluye una sección llamada **Fuentes** con los 5 enlaces enumerados de esta forma:

**Fuentes:**
1. [Título del artículo](url)
2. [Título del artículo](url)
3. [Título del artículo](url)
4. [Título del artículo](url)
5. [Título del artículo](url)

Responde únicamente en español y en formato Markdown limpio.
No añadas ninguna introducción ni explicación fuera del resumen y las fuentes.
"""

    try:
        response = chat(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0.25}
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

    # Tomamos solo los 5 primeros resultados para el resumen
    top_5 = results[:5]

    clean_results = []
    formatted = []

    for i, r in enumerate(top_5, 1):
        title = r.get("title", "Sin título")
        url = clean_url(r.get("url", ""))
        content = r.get("content", "Sin descripción")

        clean_results.append(ResultItem(title=title, url=url, content=content))
        formatted.append(f"{i}. **{title}**\n   URL: {url}\n   Resumen: {content}\n")

    search_text = "\n".join(formatted)

    try:
        summary = summarize_with_ollama(request.query, search_text)
    except Exception as e:
        summary = f"⚠️ No se pudo generar el resumen con Ollama.\nError: {str(e)}"

    return SearchResponse(results=clean_results, summary=summary)

@app.get("/")
def root():
    return {"status": "ok", "message": "SearXNG + Ollama API funcionando"}