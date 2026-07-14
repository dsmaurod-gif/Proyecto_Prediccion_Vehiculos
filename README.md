# Estimador de Precio de Vehículos

## 1. Objetivo

Aplicación web que permite ingresar las características de un vehículo y
obtener una estimación de su precio de venta (`selling_price`), a partir de
un modelo de aprendizaje estadístico entrenado en Google Colab con el
dataset **CAR DETAILS FROM CAR DEKHO**.

## 2. Arquitectura

```
Usuario
  ↓
Frontend (HTML/CSS/JS)
  ↓
POST /predecir
  ↓
FastAPI
  ↓
pipeline_vehiculos.pkl
  ↓
Predicción
  ↓
Respuesta JSON
  ↓
Resultado mostrado en pantalla
```

El frontend y el backend son proyectos completamente independientes: el
backend expone una API REST y el frontend es un sitio estático que la
consume mediante `fetch`.

## 3. Tecnologías

**Backend**
- Python
- FastAPI
- Uvicorn
- Pandas
- Scikit-learn
- Joblib

**Frontend**
- HTML5
- CSS3 (propio, sin librerías externas)
- JavaScript puro (sin frameworks)

## 4. Variables de entrada

El usuario ingresa 7 características originales del vehículo:

| Campo (frontend) | Columna esperada por el pipeline |
|---|---|
| marca | brand |
| anio | year |
| kilometraje | km_driven |
| combustible | fuel |
| tipo_vendedor | seller_type |
| transmision | transmission |
| propietario | owner |

## 5. Variable objetivo

`selling_price` — precio de venta del vehículo. El modelo fue entrenado
con precios en rupias indias (INR), moneda original del dataset CAR
DEKHO. La API convierte el resultado a **soles peruanos (PEN)** antes de
responder, usando una tasa de cambio fija definida en `backend/main.py`
(`TASA_CAMBIO_INR_A_PEN`). Esa es la moneda que finalmente ve el usuario
en el frontend.

## 6. Modelo utilizado

**Regresión Lineal Múltiple** (`LinearRegression` de Scikit-learn), dentro
de un `Pipeline` que incluye:

1. `ColumnTransformer` con:
   - `StandardScaler` para las variables numéricas (`year`, `km_driven`)
   - `OneHotEncoder` + `StandardScaler` para las variables categóricas
     (`fuel`, `seller_type`, `transmission`, `owner`, `brand`)
2. `LinearRegression` como estimador final

Durante el entrenamiento en Colab se compararon Linear Regression, Ridge y
Lasso; el modelo seleccionado fue **Linear Regression**.

El pipeline completo (preprocesamiento + modelo) fue exportado como
`backend/pipeline_vehiculos.pkl` y es cargado directamente por la API — no
se reentrena ni se reconstruye ningún preprocesamiento manualmente.

## 7. Métricas aproximadas

- **RMSE** ≈ 195,028.14
- **R²** ≈ 0.692285

## 8. Estructura del proyecto

```
PROYECTO_PREDICCION_VEHICULOS/
│
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   ├── pipeline_vehiculos.pkl
│   ├── .gitignore
│   └── README.md
│
├── frontend/
│   ├── index.html
│   ├── styles.css
│   ├── app.js
│   └── README.md
│
├── .gitignore
└── README.md
```

## 9. Cómo ejecutar el backend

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

La API queda disponible en `http://127.0.0.1:8000` y la documentación
interactiva en `http://127.0.0.1:8000/docs`.

## 10. Cómo ejecutar el frontend

Abre `frontend/index.html` directamente en el navegador, o sírvelo con un
servidor estático:

```bash
cd frontend
python -m http.server 5500
```

Luego visita `http://127.0.0.1:5500`. El frontend está configurado por
defecto para consumir el backend en `http://127.0.0.1:8000`.

## 11. Cómo probar la API

Con el backend corriendo, puedes probar el endpoint `/predecir` desde
`http://127.0.0.1:8000/docs`, o con `curl`:

```bash
curl -X POST http://127.0.0.1:8000/predecir \
  -H "Content-Type: application/json" \
  -d "{\"marca\":\"Toyota\",\"anio\":2018,\"kilometraje\":50000,\"combustible\":\"Petrol\",\"tipo_vendedor\":\"Individual\",\"transmision\":\"Manual\",\"propietario\":\"First Owner\"}"
```

Respuesta esperada:

```json
{
  "success": true,
  "precio_estimado": 38882.48,
  "moneda": "PEN"
}
```

## 12. Cómo desplegar en Render

1. Crea un nuevo **Web Service** en Render conectado al repositorio de
   GitHub.
2. Configura:
   - **Root Directory:** `backend`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
3. Despliega. Render asignará una URL pública del tipo
   `https://NOMBRE-DEL-SERVICIO.onrender.com`.

## 13. Cómo desplegar en Vercel

1. Crea un nuevo proyecto en Vercel conectado al mismo repositorio.
2. Configura:
   - **Root Directory:** `frontend`
   - No se requiere build command ni framework (sitio estático).
3. Despliega. Vercel asignará una URL pública del tipo
   `https://NOMBRE-PROYECTO.vercel.app`.

## 14. Cómo conectar frontend y backend

1. Una vez desplegado el backend en Render, copia su URL pública.
2. Edita `frontend/app.js` y actualiza:

   ```js
   const API_URL = "https://NOMBRE-DEL-SERVICIO.onrender.com";
   ```

3. Haz commit y push; Vercel volverá a desplegar automáticamente el
   frontend con la nueva URL.
4. Si decides restringir CORS en el backend, edita el bloque
   `CORSMiddleware` en `backend/main.py` para incluir la URL final del
   frontend en `allow_origins`.

## Flujo completo de despliegue

```
Google Colab
  ↓
pipeline_vehiculos.pkl
  ↓
backend FastAPI
  ↓
GitHub
  ↓
Render
  ↓
URL pública de API
  ↓
Actualizar API_URL en frontend/app.js
  ↓
GitHub
  ↓
Vercel
  ↓
URL pública del frontend
  ↓
Actualizar CORS del backend si se decide restringir orígenes
  ↓
Prueba final
```
