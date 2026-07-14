"""
API de predicción de precios de vehículos.

Carga un pipeline de Scikit-learn ya entrenado (pipeline_vehiculos.pkl) y
expone un endpoint para predecir el precio de venta de un vehículo a partir
de sus características originales. El pipeline se encarga internamente de
todo el preprocesamiento (codificación, escalamiento); esta API solo arma
el DataFrame de entrada y llama a predict().
"""

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# ------------------------------------------------------------------
# Configuración de rutas y estado global del modelo
# ------------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
MODELO_PATH = BASE_DIR / "pipeline_vehiculos.pkl"

modelo_estado = {"pipeline": None}

# ------------------------------------------------------------------
# Conversión de moneda
# ------------------------------------------------------------------
# El modelo fue entrenado con precios en rupias indias (INR), moneda
# original del dataset CAR DEKHO. La API convierte el resultado a soles
# peruanos (PEN) antes de devolverlo, para que la interfaz muestre
# siempre un precio ya en la moneda final.
#
# La tasa es fija y aproximada (no se consulta ninguna API externa de
# tipo de cambio). Actualízala aquí si el tipo de cambio real cambia.
TASA_CAMBIO_INR_A_PEN = 0.045


@asynccontextmanager
async def lifespan(app: FastAPI):
    if not MODELO_PATH.exists():
        print(f"[ERROR] No se encontró el archivo del modelo en: {MODELO_PATH}")
        modelo_estado["pipeline"] = None
    else:
        try:
            modelo_estado["pipeline"] = joblib.load(MODELO_PATH)
            print(f"[OK] Modelo cargado correctamente desde: {MODELO_PATH}")
        except Exception as exc:
            print(f"[ERROR] No se pudo cargar el modelo: {exc}")
            modelo_estado["pipeline"] = None
    yield
    modelo_estado["pipeline"] = None


app = FastAPI(
    title="API de Predicción de Precios de Vehículos",
    description="Estima el precio de venta de un vehículo usando un pipeline de Scikit-learn entrenado con el dataset CAR DETAILS FROM CAR DEKHO.",
    version="1.0.0",
    lifespan=lifespan,
)

# ------------------------------------------------------------------
# CORS
# ------------------------------------------------------------------
# Durante desarrollo local se permite cualquier origen para simplificar
# las pruebas con el frontend estático (Live Server, doble clic, etc.).
#
# Cuando el frontend esté desplegado en Vercel, reemplaza allow_origins
# por la lista explícita de orígenes permitidos, por ejemplo:
#
# allow_origins=[
#     "http://127.0.0.1:5500",
#     "http://localhost:5500",
#     "https://NOMBRE-PROYECTO.vercel.app",
# ]
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ------------------------------------------------------------------
# Modelos Pydantic
# ------------------------------------------------------------------

MarcaLiteral = Literal[
    "Ambassador", "Audi", "BMW", "Chevrolet", "Daewoo", "Datsun", "Fiat",
    "Force", "Ford", "Honda", "Hyundai", "Isuzu", "Jaguar", "Jeep", "Kia",
    "Land", "MG", "Mahindra", "Maruti", "Mercedes-Benz", "Mitsubishi",
    "Nissan", "OpelCorsa", "Renault", "Skoda", "Tata", "Toyota",
    "Volkswagen", "Volvo",
]

CombustibleLiteral = Literal["CNG", "Diesel", "Electric", "LPG", "Petrol"]

TipoVendedorLiteral = Literal["Dealer", "Individual", "Trustmark Dealer"]

TransmisionLiteral = Literal["Automatic", "Manual"]

PropietarioLiteral = Literal[
    "First Owner", "Second Owner", "Third Owner", "Fourth & Above Owner", "Test Drive Car"
]


class VehiculoInput(BaseModel):
    marca: MarcaLiteral
    anio: int = Field(..., ge=1900, le=2030, description="Año de fabricación del vehículo")
    kilometraje: float = Field(..., ge=0, description="Kilometraje recorrido")
    combustible: CombustibleLiteral
    tipo_vendedor: TipoVendedorLiteral
    transmision: TransmisionLiteral
    propietario: PropietarioLiteral


class PrediccionResponse(BaseModel):
    success: bool
    precio_estimado: float
    moneda: str


# ------------------------------------------------------------------
# Endpoints
# ------------------------------------------------------------------

@app.get("/")
def raiz():
    return {
        "estado": "correcto",
        "mensaje": "API de predicción de vehículos funcionando correctamente.",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "modelo_cargado": modelo_estado["pipeline"] is not None,
    }


@app.post("/predecir", response_model=PrediccionResponse)
def predecir(vehiculo: VehiculoInput):
    pipeline = modelo_estado["pipeline"]

    if pipeline is None:
        raise HTTPException(
            status_code=503,
            detail="El modelo no está disponible en este momento. Intenta más tarde.",
        )

    columnas = ["year", "km_driven", "fuel", "seller_type", "transmission", "owner", "brand"]

    datos = {
        "year": [vehiculo.anio],
        "km_driven": [vehiculo.kilometraje],
        "fuel": [vehiculo.combustible],
        "seller_type": [vehiculo.tipo_vendedor],
        "transmission": [vehiculo.transmision],
        "owner": [vehiculo.propietario],
        "brand": [vehiculo.marca],
    }

    df_entrada = pd.DataFrame(datos, columns=columnas)

    try:
        prediccion = pipeline.predict(df_entrada)
        precio_estimado_inr = max(float(prediccion[0]), 0.0)
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Ocurrió un error al calcular la predicción. Verifica los datos ingresados.",
        )

    precio_estimado_pen = precio_estimado_inr * TASA_CAMBIO_INR_A_PEN

    return {
        "success": True,
        "precio_estimado": round(precio_estimado_pen, 2),
        "moneda": "PEN",
    }
