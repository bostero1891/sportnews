document.addEventListener("DOMContentLoaded", function () {
  const API_URL = "http://localhost:8000/api/search";

  const queryInput = document.getElementById("query");
  const btn = document.getElementById("btn-search");
  const btnText = document.getElementById("btn-text");
  const spinner = document.getElementById("btn-spinner");
  const loading = document.getElementById("loading");
  const resultsSection = document.getElementById("results-section");
  const summarySection = document.getElementById("summary-section");
  const resultsList = document.getElementById("results-list");
  const resultsCount = document.getElementById("results-count");
  const summaryBox = document.getElementById("summary-box");

  // ========== DEBUG ==========
  const missing = [];
  if (!queryInput) missing.push("query");
  if (!btn) missing.push("btn-search");
  if (!btnText) missing.push("btn-text");
  if (!spinner) missing.push("btn-spinner");
  if (!loading) missing.push("loading");
  if (!resultsSection) missing.push("results-section");
  if (!summarySection) missing.push("summary-section");
  if (!resultsList) missing.push("results-list");
  if (!resultsCount) missing.push("results-count");
  if (!summaryBox) missing.push("summary-box");

  if (missing.length > 0) {
    alert("Faltan estos elementos en el HTML:\n\n• " + missing.join("\n• "));
    return;
  }
  // ==========================
  if (!btn) {
    console.error("No se encontró el botón #btn-search");
    return;
  }

  // ========== Markdown renderer ==========
  function renderMarkdown(text) {
  if (!text) return "<em>Sin descripción disponible.</em>";

  let clean = text.trim();

  // 1. Quitar posibles bloques de código que Ollama añade al principio y al final
  clean = clean.replace(/^```(?:markdown|md|text)?\s*/i, "");
  clean = clean.replace(/\s*```$/i, "");
  clean = clean.trim();

  // 2. Si marked.js está disponible → usarlo
  if (typeof marked !== "undefined") {
    return marked.parse(clean, {
      breaks: true,
      gfm: true
    });
  }

  // 3. Fallback mejorado
  return clean
    .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
    .replace(/\*(.*?)\*/g, "<em>$1</em>")
    .replace(/`(.*?)`/g, "<code>$1</code>")
    .replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>')
    .replace(/^### (.*$)/gm, "<h3>$1</h3>")
    .replace(/^## (.*$)/gm, "<h2>$1</h2>")
    .replace(/^# (.*$)/gm, "<h1>$1</h1>")
    .replace(/^\s*[-*+] (.*)$/gm, "<li>$1</li>")
    .replace(/\n\n/g, "</p><p>")
    .replace(/\n/g, "<br>")
    .replace(/^(.*)$/s, "<p>$1</p>");
}


  async function realizarBusqueda() {
    const query = queryInput.value.trim();
    if (!query) {
      alert("Escribe una consulta primero");
      return;
    }

    btn.disabled = true;
    btnText.style.display = "none";
    spinner.style.display = "inline-block";
    loading.style.display = "block";
    //resultsSection.style.display = "block";
    summarySection.style.display = "block";

    try {
      const res = await fetch(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          query: query,
          num_results: 20
        })
      });

      if (!res.ok) {
        const errorText = await res.text();
        throw new Error("Error " + res.status + ": " + errorText);
      }

      const data = await res.json();

      resultsList.innerHTML = "";
      resultsCount.textContent = data.results.length + " resultados";

      data.results.forEach(function (r, i) {
        const card = document.createElement("div");
        card.className = "result-card";

        // Number
        const number = document.createElement("div");
        number.className = "result-number";
        number.textContent = i + 1;

        // Title
        const title = document.createElement("div");
        title.className = "result-title";
        const link = document.createElement("a");
        link.href = r.url;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.textContent = r.title || "Sin título";
        title.appendChild(link);

        // URL
        const urlDiv = document.createElement("div");
        urlDiv.className = "result-url";
        try {
          const urlObj = new URL(r.url);
          urlDiv.textContent = urlObj.hostname + urlObj.pathname;
        } catch {
          urlDiv.textContent = r.url;
        }

        // Content (Markdown rendered)
        const content = document.createElement("div");
        content.className = "result-content";
        content.innerHTML = renderMarkdown(r.content);

        card.appendChild(number);
        card.appendChild(title);
        card.appendChild(urlDiv);
        card.appendChild(content);

        resultsList.appendChild(card);
      });

      summaryBox.innerHTML = renderMarkdown(data.summary || "No se generó resumen.");

      resultsSection.style.display = "block";
      summarySection.style.display = "block";

    } catch (err) {
      console.error(err);
      alert("Error al buscar:\n\n" + err.message + "\n\n¿Está el backend corriendo en el puerto 8000?");
    } finally {
      btn.disabled = false;
      btnText.style.display = "inline";
      spinner.style.display = "none";
      loading.style.display = "none";
    }
  }

  btn.addEventListener("click", realizarBusqueda);

  queryInput.addEventListener("keypress", function (e) {
    if (e.key === "Enter") {
      realizarBusqueda();
    }
  });

  console.log("Buscador listo ✓");
});