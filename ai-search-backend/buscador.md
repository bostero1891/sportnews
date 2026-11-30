--
layout: page
title: CAP_AI-v1.0
author: cappress_el
permalink: /buscador/
---

<div id="ai-app">
  <!-- Header -->
  <div class="ai-hero">
    <div class="ai-badge">SearXNG + Ollama</div>
    <h1>Buscador Inteligente</h1>
    <p class="ai-subtitle">Haz una pregunta y obtén resultados + resumen generado por IA local</p>
  </div>

  <!-- Search Box -->
  <div class="ai-search-wrapper">
    <div class="ai-search-box">
      <svg class="search-icon" viewBox="0 0 24 24" width="22" height="22">
        <path fill="currentColor" d="M15.5 14h-.79l-.28-.27A6.471 6.471 0 0 0 16 9.5 6.5 6.5 0 1 0 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z"/>
      </svg>
      <input type="text" id="query" placeholder="Escribe tu consulta... (ej: foros de IPTV)" autocomplete="off">
      <button id="btn-search" onclick="realizarBusqueda()">
        <span id="btn-text">Buscar</span>
        <span id="btn-spinner" class="spinner" style="display:none;"></span>
      </button>
    </div>
  </div>

  <!-- Loading -->
  <div id="loading" class="ai-loading" style="display:none;">
    <div class="loading-dots">
      <span></span><span></span><span></span>
    </div>
    <p>Buscando en SearXNG y generando resumen con Ollama...</p>
  </div>

  <!-- Results -->
  <div id="results-section" style="display:none;">
    <div class="section-header">
      <h2>Resultados</h2>
      <span id="results-count" class="count-badge"></span>
    </div>
    <div id="results-list" class="results-grid"></div>
  </div>

  <!-- Summary -->
  <div id="summary-section" style="display:none;">
    <div class="section-header">
      <h2>Resumen de IA</h2>
      <span class="ai-tag">Ollama</span>
    </div>
    <div id="summary-box" class="summary-card"></div>
  </div>
</div>

<style>
/* ====== Variables compatibles con Chirpy ====== */
:root {
  --ai-primary: #3b82f6;
  --ai-primary-hover: #2563eb;
  --ai-radius: 14px;
  --ai-shadow: 0 4px 20px rgba(0,0,0,0.08);
}

[data-mode="dark"] {
  --ai-card-bg: #1e1e22;
  --ai-border: #2e2e33;
}

/* Hero */
.ai-hero {
  text-align: center;
  margin-bottom: 2.5rem;
  padding-top: 1rem;
}
.ai-badge {
  display: inline-block;
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  color: white;
  font-size: 0.75rem;
  font-weight: 600;
  padding: 0.3rem 0.9rem;
  border-radius: 999px;
  margin-bottom: 1rem;
  letter-spacing: 0.03em;
}
.ai-hero h1 {
  font-size: 2.2rem;
  margin-bottom: 0.5rem;
}
.ai-subtitle {
  color: var(--text-muted-color);
  font-size: 1.05rem;
}

/* Search Box */
.ai-search-wrapper {
  max-width: 720px;
  margin: 0 auto 2.5rem;
}
.ai-search-box {
  display: flex;
  align-items: center;
  background: var(--card-bg);
  border: 1px solid var(--main-border-color);
  border-radius: 16px;
  padding: 0.4rem 0.5rem 0.4rem 1.1rem;
  box-shadow: var(--ai-shadow);
  transition: border-color 0.2s, box-shadow 0.2s;
}
.ai-search-box:focus-within {
  border-color: var(--ai-primary);
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.15);
}
.search-icon {
  color: var(--text-muted-color);
  margin-right: 0.7rem;
  flex-shrink: 0;
}
.ai-search-box input {
  flex: 1;
  border: none;
  background: transparent;
  font-size: 1.05rem;
  padding: 0.85rem 0.5rem;
  color: var(--text-color);
  outline: none;
}
.ai-search-box button {
  background: var(--ai-primary);
  color: white;
  border: none;
  border-radius: 12px;
  padding: 0.75rem 1.5rem;
  font-weight: 600;
  font-size: 0.95rem;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  transition: background 0.2s;
}
.ai-search-box button:hover {
  background: var(--ai-primary-hover);
}
.ai-search-box button:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

/* Spinner */
.spinner {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255,255,255,0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

/* Loading */
.ai-loading {
  text-align: center;
  padding: 3rem 1rem;
  color: var(--text-muted-color);
}
.loading-dots {
  display: flex;
  justify-content: center;
  gap: 6px;
  margin-bottom: 1rem;
}
.loading-dots span {
  width: 8px;
  height: 8px;
  background: var(--ai-primary);
  border-radius: 50%;
  animation: bounce 1.2s infinite ease-in-out;
}
.loading-dots span:nth-child(2) { animation-delay: 0.15s; }
.loading-dots span:nth-child(3) { animation-delay: 0.3s; }
@keyframes bounce {
  0%, 80%, 100% { transform: scale(0.6); opacity: 0.5; }
  40% { transform: scale(1); opacity: 1; }
}

/* Section headers */
.section-header {
  display: flex;
  align-items: center;
  gap: 0.8rem;
  margin: 2.5rem 0 1.2rem;
}
.section-header h2 {
  margin: 0;
  font-size: 1.35rem;
}
.count-badge, .ai-tag {
  font-size: 0.78rem;
  font-weight: 600;
  padding: 0.25rem 0.7rem;
  border-radius: 999px;
  background: rgba(59, 130, 246, 0.12);
  color: var(--ai-primary);
}

/* Results Grid */
.results-grid {
  display: flex;
  flex-direction: column;
  gap: 0.9rem;
}
.result-card {
  background: var(--card-bg);
  border: 1px solid var(--main-border-color);
  border-radius: var(--ai-radius);
  padding: 1.15rem 1.35rem;
  transition: transform 0.18s, box-shadow 0.18s;
  position: relative;
}
.result-card:hover {
  transform: translateY(-3px);
  box-shadow: var(--ai-shadow);
}
.result-number {
  position: absolute;
  top: 1.1rem;
  right: 1.2rem;
  font-size: 0.8rem;
  font-weight: 700;
  color: var(--text-muted-color);
  opacity: 0.6;
}
.result-title {
  font-weight: 600;
  font-size: 1.05rem;
  margin-bottom: 0.35rem;
  padding-right: 2rem;
  line-height: 1.35;
}
.result-title a {
  color: var(--heading-color);
  text-decoration: none;
}
.result-title a:hover {
  color: var(--ai-primary);
}
.result-url {
  font-size: 0.82rem;
  color: #22c55e;
  margin-bottom: 0.45rem;
  word-break: break-all;
  opacity: 0.85;
}
.result-content {
  font-size: 0.92rem;
  color: var(--text-muted-color);
  line-height: 1.5;
}

/* Summary Card */
.summary-card {
  background: var(--card-bg);
  border: 1px solid var(--main-border-color);
  border-radius: 16px;
  padding: 1.6rem 1.8rem;
  line-height: 1.7;
  font-size: 1.02rem;
  white-space: pre-wrap;
  box-shadow: var(--ai-shadow);
}

/* Responsive */
@media (max-width: 600px) {
  .ai-search-box {
    flex-direction: column;
    padding: 0.8rem;
    gap: 0.6rem;
  }
  .ai-search-box button {
    width: 100%;
    justify-content: center;
  }
  .ai-hero h1 { font-size: 1.7rem; }
}
</style>

<script>
const API_URL = "http://localhost:8000/api/search";  // Cambia si el backend está en otro sitio

async function realizarBusqueda() {
  const query = document.getElementById("query").value.trim();
  if (!query) return;

  // UI Loading
  const btn = document.getElementById("btn-search");
  const btnText = document.getElementById("btn-text");
  const spinner = document.getElementById("btn-spinner");
  const loading = document.getElementById("loading");
  const resultsSection = document.getElementById("results-section");
  const summarySection = document.getElementById("summary-section");

  btn.disabled = true;
  btnText.style.display = "none";
  spinner.style.display = "inline-block";
  loading.style.display = "block";
  resultsSection.style.display = "none";
  summarySection.style.display = "none";

  try {
    const res = await fetch(API_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query: query, num_results: 20 })
    });

    if (!res.ok) throw new Error("Error en la API");

    const data = await res.json();

    // Resultados
    const list = document.getElementById("results-list");
    list.innerHTML = "";
    document.getElementById("results-count").textContent = data.results.length + " resultados";

    data.results.forEach((r, i) => {
      const card = document.createElement("div");
      card.className = "result-card";
      card.innerHTML = `
        <div class="result-number">${i + 1}</div>
        <div class="result-title"><a href="${r.url}" target="_blank" rel="noopener">${r.title}</a></div>
        <div class="result-url">${r.url}</div>
        <div class="result-content">${r.content || "Sin descripción"}</div>
      `;
      list.appendChild(card);
    });

    // Resumen
    document.getElementById("summary-box").textContent = data.summary;

    resultsSection.style.display = "block";
    summarySection.style.display = "block";

  } catch (err) {
    alert("Error al buscar: " + err.message + "\n\n¿Está el backend corriendo en el puerto 8000?");
  } finally {
    btn.disabled = false;
    btnText.style.display = "inline";
    spinner.style.display = "none";
    loading.style.display = "none";
  }
}

// Enter para buscar
document.getElementById("query").addEventListener("keypress", function(e) {
  if (e.key === "Enter") realizarBusqueda();
});
</script>
