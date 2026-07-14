// URL del backend. Durante desarrollo local apunta a la API de FastAPI
// corriendo en la máquina local. Cuando el backend esté desplegado en
// Render, reemplaza este valor por la URL pública, por ejemplo:
// const API_URL = "https://NOMBRE-DEL-SERVICIO.onrender.com";
const API_URL = "https://proyecto-prediccion-vehiculos.onrender.com";

const TIMEOUT_MS = 15000;

const form = document.getElementById("form-vehiculo");
const btnEstimar = document.getElementById("btn-estimar");
const estadoCarga = document.getElementById("estado-carga");
const estadoError = document.getElementById("estado-error");
const resultado = document.getElementById("resultado");
const resultadoValor = document.getElementById("resultado-valor");

const formateadorPEN = new Intl.NumberFormat("es-PE", {
  style: "currency",
  currency: "PEN",
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

function ocultarMensajes() {
  estadoCarga.hidden = true;
  estadoError.hidden = true;
  resultado.hidden = true;
}

function mostrarCarga() {
  ocultarMensajes();
  estadoCarga.hidden = false;
  btnEstimar.disabled = true;
}

function mostrarError(mensaje) {
  ocultarMensajes();
  estadoError.textContent = mensaje;
  estadoError.hidden = false;
  btnEstimar.disabled = false;
}

function mostrarResultado(precio) {
  ocultarMensajes();
  resultadoValor.textContent = formateadorPEN.format(precio);
  resultado.hidden = false;
  btnEstimar.disabled = false;
}

async function estimarPrecio(datos) {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), TIMEOUT_MS);

  try {
    const respuesta = await fetch(`${API_URL}/predecir`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(datos),
      signal: controller.signal,
    });

    clearTimeout(timeoutId);

    if (!respuesta.ok) {
      let mensaje = "No se pudo calcular la estimación. Intenta nuevamente.";
      try {
        const cuerpoError = await respuesta.json();
        if (cuerpoError && cuerpoError.detail) {
          mensaje = typeof cuerpoError.detail === "string"
            ? cuerpoError.detail
            : mensaje;
        }
      } catch (_) {
        // Respuesta sin cuerpo JSON válido; se usa el mensaje genérico.
      }
      throw new Error(mensaje);
    }

    const data = await respuesta.json();

    if (!data.success) {
      throw new Error("El servidor no pudo generar una estimación válida.");
    }

    mostrarResultado(data.precio_estimado);
  } catch (error) {
    clearTimeout(timeoutId);

    if (error.name === "AbortError") {
      mostrarError("La solicitud tardó demasiado tiempo. Verifica tu conexión e intenta de nuevo.");
      return;
    }

    if (error instanceof TypeError) {
      mostrarError("No se pudo conectar con el servidor. Verifica que la API esté disponible.");
      return;
    }

    mostrarError(error.message || "Ocurrió un error inesperado.");
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();

  if (!form.checkValidity()) {
    form.reportValidity();
    return;
  }

  const formData = new FormData(form);

  const datos = {
    marca: formData.get("marca"),
    anio: Number(formData.get("anio")),
    kilometraje: Number(formData.get("kilometraje")),
    combustible: formData.get("combustible"),
    tipo_vendedor: formData.get("tipo_vendedor"),
    transmision: formData.get("transmision"),
    propietario: formData.get("propietario"),
  };

  mostrarCarga();
  estimarPrecio(datos);
});
