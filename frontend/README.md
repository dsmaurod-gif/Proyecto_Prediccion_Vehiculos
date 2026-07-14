# Frontend — Estimador de Precio de Vehículos

Interfaz web estática (HTML, CSS y JavaScript puro, sin frameworks ni
dependencias) que consume la API de predicción de vehículos.

## Archivos

- `index.html` — estructura y formulario
- `styles.css` — estilos (sin librerías externas)
- `app.js` — lógica de formulario, llamada a la API y formateo de resultado

## Ejecución local

No requiere instalación ni build. Basta con abrir `index.html` en el
navegador, o servirlo con cualquier servidor estático, por ejemplo la
extensión "Live Server" de VS Code, o:

```bash
cd frontend
python -m http.server 5500
```

Luego abre `http://127.0.0.1:5500`.

Asegúrate de que el backend esté corriendo en `http://127.0.0.1:8000`
(ver `backend/README.md`), ya que `app.js` apunta a esa URL por defecto:

```js
const API_URL = "http://127.0.0.1:8000";
```

## Conectar con el backend desplegado en Render

Una vez que el backend tenga una URL pública en Render, edita `app.js` y
reemplaza la constante `API_URL`:

```js
const API_URL = "https://NOMBRE-DEL-SERVICIO.onrender.com";
```

Luego haz commit y push del cambio.

## Despliegue en Vercel

- **Root Directory:** `frontend`
- No requiere `package.json`, build command ni framework: es un sitio
  estático de HTML/CSS/JS puro.

## Categorías del formulario

Las opciones de los campos `select` (marca, combustible, tipo de vendedor,
transmisión, propietario) muestran texto en español, pero el atributo
`value` de cada opción conserva exactamente el valor original del dataset
(por ejemplo, `Petrol`, `First Owner`, `Trustmark Dealer`), ya que es lo
que espera el pipeline entrenado en el backend.
