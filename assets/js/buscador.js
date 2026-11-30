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

  if (!btn) {
    console.error("No se encontró el botón #btn-search");
    return;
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
    resultsSection.style.display = "none";
    summarySection.style.display = "none";

    try {
      const res = await fetch(API_URL, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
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

        const number = document.createElement("div");
        number.className = "result-number";
        number.textContent = (i + 1);

        const title = document.createElement("div");
        title.className = "result-title";

        const link = document.createElement("a");
        link.href = r.url;
        link.target = "_blank";
        link.rel = "noopener";
        link.textContent = r.title;
        title.appendChild(link);

        const urlDiv = document.createElement("div");
        urlDiv.className = "result-url";
        urlDiv.textContent = r.url;

        const content = document.createElement("div");
        content.className = "result-content";
        content.textContent = r.content || "Sin descripción";

        card.appendChild(number);
        card.appendChild(title);
        card.appendChild(urlDiv);
        card.appendChild(content);

        resultsList.appendChild(card);
      });

      summaryBox.textContent = data.summary;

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
