from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.database.connection import SessionLocal
from src.database.models import Product

from src.economics import (
    ProductEconomicsInput,
    ProductEconomicsOutput,
    calculate_product_economics,
)

app = FastAPI(
    title="EconStudio API",
    description="Product economics and financial modelling engine.",
    version="1.0.0",
)

# Allow the local React development server to communicate
# with the Python backend.

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "application": "EconStudio",
        "status": "online",
        "engine": "Python Economics Engine",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "EconStudio API",
    }


@app.post(
    "/api/economics/calculate",
    response_model=ProductEconomicsOutput,
)
def calculate_economics(
    inputs: ProductEconomicsInput,
):
    return calculate_product_economics(inputs)


@app.get("/api/products")
def get_products():

    db = SessionLocal()

    try:
        products = (
            db.query(Product)
            .order_by(Product.sku)
            .all()
        )

        return [
            {
                "id": product.id,
                "sku": product.sku,
                "title": product.title,
            }
            for product in products
        ]

    finally:
        db.close()

