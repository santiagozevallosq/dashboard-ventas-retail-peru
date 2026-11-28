"""Genera ventas.csv: 1000 transacciones simuladas de un retail minorista en Peru."""

import numpy as np
import pandas as pd

rng = np.random.default_rng(seed=42)
N = 1000

REGIONES = ["Lima", "Arequipa", "Trujillo", "Piura", "Cusco", "Chiclayo", "Huancayo", "Iquitos"]
TIENDAS_POR_REGION = {
    "Lima": ["Tienda Miraflores", "Tienda San Isidro", "Tienda Los Olivos"],
    "Arequipa": ["Tienda Cayma", "Tienda Cercado"],
    "Trujillo": ["Tienda Centro"],
    "Piura": ["Tienda Piura Centro"],
    "Cusco": ["Tienda Wanchaq"],
    "Chiclayo": ["Tienda Chiclayo Centro"],
    "Huancayo": ["Tienda El Tambo"],
    "Iquitos": ["Tienda Iquitos Centro"],
}
CANALES = ["Tienda", "Web", "WhatsApp"]
CANAL_PROBS = [0.5, 0.3, 0.2]

CATEGORIAS_PRODUCTOS = {
    "Utiles Escolares": [("Cuaderno", 5, 12), ("Lapicero x3", 4, 8), ("Mochila escolar", 60, 140)],
    "Tecnologia": [("Audifonos bluetooth", 45, 120), ("Cargador USB-C", 25, 55), ("Memoria USB 32GB", 20, 40)],
    "Hogar": [("Set de ollas", 80, 220), ("Juego de toallas", 35, 90), ("Lampara LED", 25, 60)],
    "Bebidas y Snacks": [("Botella deportiva", 20, 45), ("Pack de snacks", 8, 18), ("Termo 1L", 30, 70)],
    "Cuidado Personal": [("Shampoo 400ml", 12, 28), ("Crema facial", 18, 45), ("Perfume 100ml", 50, 150)],
    "Ropa y Accesorios": [("Polo basico", 25, 55), ("Casaca ligera", 70, 180), ("Gorra", 15, 35)],
}
CATEGORIAS = list(CATEGORIAS_PRODUCTOS.keys())
CATEGORIA_PROBS = [0.22, 0.14, 0.14, 0.18, 0.16, 0.16]

MEDIOS_PAGO = ["Efectivo", "Yape", "Plin", "Tarjeta", "Transferencia"]
MEDIO_PROBS = [0.22, 0.28, 0.12, 0.3, 0.08]

SEGMENTOS = ["Nuevo", "Recurrente", "VIP"]
SEGMENTO_PROBS = [0.35, 0.5, 0.15]

fechas = pd.date_range("2025-01-01", "2025-12-31", freq="D")

rows = []
for i in range(1, N + 1):
    fecha = rng.choice(fechas)
    region = rng.choice(REGIONES)
    tienda = rng.choice(TIENDAS_POR_REGION[region])
    canal = rng.choice(CANALES, p=CANAL_PROBS)
    categoria = rng.choice(CATEGORIAS, p=CATEGORIA_PROBS)
    producto, precio_min, precio_max = CATEGORIAS_PRODUCTOS[categoria][
        rng.integers(0, len(CATEGORIAS_PRODUCTOS[categoria]))
    ]
    cantidad = int(rng.integers(1, 9))
    precio_unitario = round(rng.uniform(precio_min, precio_max), 2)
    descuento_pct = round(rng.choice([0, 0, 0, 5, 10, 15, 20], p=[0.45, 0.1, 0.1, 0.15, 0.1, 0.06, 0.04]), 0)
    ventas_soles = round(cantidad * precio_unitario * (1 - descuento_pct / 100), 2)
    costo_soles = round(ventas_soles * rng.uniform(0.55, 0.75), 2)
    margen_soles = round(ventas_soles - costo_soles, 2)
    medio_pago = rng.choice(MEDIOS_PAGO, p=MEDIO_PROBS)
    segmento_cliente = rng.choice(SEGMENTOS, p=SEGMENTO_PROBS)

    rows.append(
        {
            "id_transaccion": f"T{i:05d}",
            "fecha": pd.Timestamp(fecha).strftime("%Y-%m-%d"),
            "region": region,
            "tienda": tienda,
            "canal": canal,
            "categoria": categoria,
            "producto": producto,
            "cantidad": cantidad,
            "precio_unitario": precio_unitario,
            "descuento_pct": int(descuento_pct),
            "ventas_soles": ventas_soles,
            "costo_soles": costo_soles,
            "margen_soles": margen_soles,
            "medio_pago": medio_pago,
            "segmento_cliente": segmento_cliente,
        }
    )

df = pd.DataFrame(rows).sort_values("fecha").reset_index(drop=True)
df.to_csv("ventas.csv", index=False, encoding="utf-8")
print(df.shape)
print(df.head())
