# Backend — API de Predicción de Vehículos

API construida con **FastAPI** que carga el pipeline de Scikit-learn
`pipeline_vehiculos.pkl` (entrenado previamente en Google Colab) y expone un
endpoint para predecir el precio de venta de un vehículo.

La API **no entrena ningún modelo** ni carga el dataset original: solo carga
el pipeline ya entrenado y ejecuta `predict()`. Todo el preprocesamiento
(codificación de variables categóricas y escalamiento) ocurre dentro del
propio pipeline.

## Requisitos

- Python 3.11 o superior (probado con 3.13)
- El archivo `pipeline_vehiculos.pkl` debe estar presente en esta carpeta

## Instalación y ejecución local

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
uvicorn main:app --reload
```

La API quedará disponible en:

- http://127.0.0.1:8000
- Documentación interactiva (Swagger): http://127.0.0.1:8000/docs

## Endpoints

### `GET /`

Verifica que la API esté activa.

### `GET /health`

Indica si el modelo se cargó correctamente.

```json
{
  "status": "healthy",
  "modelo_cargado": true
}
```

### `POST /predecir`

Recibe las 7 características originales del vehículo y devuelve el precio
estimado en soles peruanos (PEN).

El modelo fue entrenado con precios en rupias indias (INR), moneda
original del dataset CAR DEKHO. La API convierte el resultado a soles
usando una tasa de cambio fija definida en `main.py`
(`TASA_CAMBIO_INR_A_PEN`), antes de responder. No se consulta ninguna API
externa de tipo de cambio; si la tasa real cambia, actualiza esa constante.

Body de ejemplo:

```json
{
  "marca": "Toyota",
  "anio": 2018,
  "kilometraje": 50000,
  "combustible": "Petrol",
  "tipo_vendedor": "Individual",
  "transmision": "Manual",
  "propietario": "First Owner"
}
```

Respuesta de ejemplo:

```json
{
  "success": true,
  "precio_estimado": 38882.48,
  "moneda": "PEN"
}
```

Las categorías válidas para cada campo (`marca`, `combustible`,
`tipo_vendedor`, `transmision`, `propietario`) son exactamente las que el
pipeline aprendió durante el entrenamiento; están documentadas como
`Literal` en `main.py` y coinciden con las opciones del formulario del
frontend.

## CORS

Durante desarrollo local, la API permite solicitudes desde cualquier origen
(`allow_origins=["*"]`) para simplificar las pruebas con el frontend
estático. Antes de restringir el acceso en producción, edita el bloque
`CORSMiddleware` en `main.py` y reemplázalo por la lista explícita de
orígenes permitidos (por ejemplo, la URL final del frontend en Vercel).

## Despliegue en Render

- **Root Directory:** `backend`
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`

El modelo se carga con una ruta relativa construida a partir de
`Path(__file__).resolve().parent`, por lo que funciona igual sin importar
desde qué directorio se ejecute el proceso.
