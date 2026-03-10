const API_BASE = "http://127.0.0.1:5000/api";
const estadoApi = document.getElementById("estado-api");
const contenedorNodos = document.getElementById("nodos");

const graficaTemperatura = crearGrafica("graficaTemperatura", "Temperatura (C)", "#e55353");
const graficaHumedad = crearGrafica("graficaHumedad", "Humedad (%)", "#4a90e2");
const graficaLuz = crearGrafica("graficaLuz", "Luz (%)", "#f5a623");

function crearGrafica(canvasId, titulo, color) {
  const ctx = document.getElementById(canvasId);
  return new Chart(ctx, {
    type: "line",
    data: { labels: [], datasets: [] },
    options: {
      responsive: true,
      plugins: { title: { display: true, text: titulo } },
      animation: false,
    },
  });
}

async function obtenerJSON(url, opciones) {
  const respuesta = await fetch(url, opciones);
  if (!respuesta.ok) {
    throw new Error(`HTTP ${respuesta.status}`);
  }
  return respuesta.json();
}

async function enviarControl(nodo, estado) {
  await obtenerJSON(`${API_BASE}/control`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ nodo, estado }),
  });
}

function renderNodos(lecturas) {
  contenedorNodos.innerHTML = "";
  lecturas.forEach((lectura) => {
    const fechaLectura = new Date(lectura.timestamp);
    const segundosSinActualizar = (Date.now() - fechaLectura.getTime()) / 1000;
    const conectado = segundosSinActualizar <= 15;
    const relayEncendido = String(lectura.relay ?? "0") === "1";

    const tarjeta = document.createElement("article");
    tarjeta.className = "tarjeta";
    tarjeta.innerHTML = `
      <h3>${lectura.nodo}</h3>
      <p class="metrica">Estado nodo: <strong>${conectado ? "Conectado" : "Sin conexion"}</strong></p>
      <p class="metrica">Temperatura: <strong>${lectura.temperatura.toFixed(1)} C</strong></p>
      <p class="metrica">Humedad: <strong>${lectura.humedad.toFixed(1)}%</strong></p>
      <p class="metrica">Luz: <strong>${lectura.luz.toFixed(1)}%</strong></p>
      <p class="metrica">Relevador: <strong>${relayEncendido ? "Encendido" : "Apagado"}</strong></p>
      <small>Actualizacion: ${fechaLectura.toLocaleString()}</small>
      <div class="controles">
        <button class="encender" data-nodo="${lectura.nodo}" data-estado="1">Encender</button>
        <button class="apagar" data-nodo="${lectura.nodo}" data-estado="0">Apagar</button>
      </div>
    `;
    contenedorNodos.appendChild(tarjeta);
  });

  contenedorNodos.querySelectorAll("button").forEach((btn) => {
    btn.addEventListener("click", async () => {
      try {
        await enviarControl(btn.dataset.nodo, btn.dataset.estado);
      } catch {
        alert("No se pudo enviar el comando");
      }
    });
  });
}

function actualizarGrafica(grafica, historial, campo) {
  const agrupado = {};
  historial.forEach((item) => {
    if (!agrupado[item.nodo]) {
      agrupado[item.nodo] = [];
    }
    agrupado[item.nodo].push(item[campo]);
  });

  grafica.data.labels = Array.from({ length: historial.length }, (_, i) => i + 1);
  grafica.data.datasets = Object.keys(agrupado).map((nodo, indice) => ({
    label: nodo,
    data: agrupado[nodo],
    borderWidth: 2,
    tension: 0.2,
    borderColor: ["#e55353", "#4a90e2", "#0a7f5a", "#f5a623"][indice % 4],
    fill: false,
  }));
  grafica.update();
}

function refrescar() {
  Promise.all([
    obtenerJSON(`${API_BASE}/latest`),
    obtenerJSON(`${API_BASE}/history?limit=50`),
  ])
    .then(([latest, history]) => {
      estadoApi.textContent = "API conectada";
      renderNodos(latest);
      actualizarGrafica(graficaTemperatura, history, "temperatura");
      actualizarGrafica(graficaHumedad, history, "humedad");
      actualizarGrafica(graficaLuz, history, "luz");
    })
    .catch(() => {
      estadoApi.textContent = "API sin conexion";
    });
}

refrescar();
setInterval(refrescar, 5000);
