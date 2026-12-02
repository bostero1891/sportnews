from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
from ollama import chat
from typing import List, Optional
import time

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
        # Recomendado: limitar motores para que sea más rápido
        # "engines": "google,bing,duckduckgo,brave",
    }
    
    print(f"🔍 Buscando en SearXNG: {query}")
    start = time.time()
    
    try:
        response = requests.get(
            SEARXNG_URL,
            params=params,
            timeout=(5, 12)          # (connect timeout, read timeout)
        )
        response.raise_for_status()
        data = response.json()
        
        results = data.get("results", [])[:num_results]
        print(f"✅ SearXNG respondió en {time.time() - start:.1f}s → {len(results)} resultados")
        return results
        
    except requests.exceptions.Timeout:
        print(f"⏰ Timeout de SearXNG después de {time.time() - start:.1f}s")
        return []
    except Exception as e:
        print(f"❌ Error SearXNG: {e}")
        return []


def summarize_with_ollama(query: str, search_results: str) -> str:
    prompt = f"""Eres un redactor jefe de un gran medio de comunicación. Escribes con el estilo de una noticia de portada: claro, directo, impactante y rigurosamente factual.

**Consulta del usuario:** "{query}"

**Material periodístico (usa ÚNICAMENTE esta información):**
{search_results}

### INSTRUCCIONES ESTRICTAS:

1. Redacta una **noticia de portada** de entre 280 y 320 palabras.
2. Empieza con un **lead potente** (las 2-3 primeras frases deben responder qué, quién, cuándo y por qué es importante).
3. Estructura el texto en 3 o 4 párrafos:
   - Párrafo 1: Lead + hecho principal más relevante.
   - Párrafos intermedios: Desarrollo con datos, declaraciones, contexto y detalles clave.
   - Párrafo final: Cierre con el estado actual de la situación o las consecuencias más importantes.
4. Usa un tono profesional de portada: sobrio, preciso, sin sensacionalismo barato, pero con fuerza narrativa.
5. Integra de forma natural todas las palabras clave de la consulta.
6. Sé 100% objetivo. No inventes ni especules. Solo lo que aparece en las fuentes.
7. Al final añade obligatoriamente la sección de fuentes con este formato exacto:

**Fuentes:**
1. [Título exacto del artículo](url)
2. [Título exacto del artículo](url)
3. [Título exacto del artículo](url)
4. [Título exacto del artículo](url)
5. [Título exacto del artículo](url)

### REGLAS FINALES:
- Responde únicamente en español.
- Usa Markdown limpio.
- No escribas ninguna introducción ni texto fuera de la noticia + fuentes.
- El texto debe poder publicarse tal cual en la portada de un medio serio.
"""

    print("🧠 Generando resumen con Ollama...")
    start = time.time()
    
    try:
        response = chat(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            options={
                "temperature": 0.25,
                "num_predict": 950
            }
            # Nota: la librería ollama no tiene timeout nativo fácil.
            # Si se cuelga mucho, prueba reiniciar ollama.
        )
        print(f"✅ Ollama terminó en {time.time() - start:.1f}s")
        return response.message.content
    except Exception as e:
        print(f"❌ Error Ollama: {e}")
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

    # ---- Preparar TODOS los resultados limpios ----
    clean_results = []
    for r in results:
        title = r.get("title", "Sin título")
        url = clean_url(r.get("url", ""))
        content = r.get("content", "Sin descripción")
        clean_results.append(ResultItem(title=title, url=url, content=content))

    # ---- Generar resumen solo con los 5 mejores ----
    top_5 = results[:5]
    formatted = []
    for i, r in enumerate(top_5, 1):
        title = r.get("title", "Sin título")
        url = clean_url(r.get("url", ""))
        content = r.get("content", "Sin descripción")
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