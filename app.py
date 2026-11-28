from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Dashboard de Ventas", layout="wide")

# 1. Cargar datos.
ruta_csv = Path(__file__).with_name("ventas.csv")
ventas = pd.read_csv(ruta_csv, parse_dates=["fecha"])

st.title("Dashboard de Ventas - Retail Peru")

# 2. Filtros en la barra lateral.
st.sidebar.header("Filtros")

fecha_min, fecha_max = ventas["fecha"].min(), ventas["fecha"].max()
rango_fechas = st.sidebar.date_input(
    "Rango de fechas", value=(fecha_min, fecha_max), min_value=fecha_min, max_value=fecha_max
)

regiones = ["Todas"] + sorted(ventas["region"].unique().tolist())
region = st.sidebar.selectbox("Region", regiones)

canales = ["Todos"] + sorted(ventas["canal"].unique().tolist())
canal = st.sidebar.selectbox("Canal de venta", canales)

categorias = ["Todas"] + sorted(ventas["categoria"].unique().tolist())
categoria = st.sidebar.selectbox("Categoria", categorias)

# 3. Aplicar filtros.
datos = ventas.copy()
if isinstance(rango_fechas, tuple) and len(rango_fechas) == 2:
    inicio, fin = rango_fechas
    datos = datos[(datos["fecha"] >= pd.Timestamp(inicio)) & (datos["fecha"] <= pd.Timestamp(fin))]
if region != "Todas":
    datos = datos[datos["region"] == region]
if canal != "Todos":
    datos = datos[datos["canal"] == canal]
if categoria != "Todas":
    datos = datos[datos["categoria"] == categoria]

if datos.empty:
    st.warning("No hay datos para los filtros seleccionados.")
    st.stop()

# 4. KPIs.
ventas_totales = datos["ventas_soles"].sum()
margen_total = datos["margen_soles"].sum()
num_transacciones = len(datos)
ticket_promedio = ventas_totales / num_transacciones

col1, col2, col3, col4 = st.columns(4)
col1.metric("Ventas totales (S/)", f"{ventas_totales:,.0f}")
col2.metric("Margen total (S/)", f"{margen_total:,.0f}")
col3.metric("Transacciones", f"{num_transacciones:,}")
col4.metric("Ticket promedio (S/)", f"{ticket_promedio:,.1f}")

st.divider()

# 5. Graficos.
col_izq, col_der = st.columns(2)

with col_izq:
    st.subheader("Tendencia de ventas en el tiempo")
    tendencia = datos.groupby(datos["fecha"].dt.to_period("M"))["ventas_soles"].sum()
    tendencia.index = tendencia.index.astype(str)
    st.line_chart(tendencia)

with col_der:
    st.subheader("Ventas por categoria")
    por_categoria = datos.groupby("categoria", as_index=True)["ventas_soles"].sum().sort_values(ascending=False)
    st.bar_chart(por_categoria)

col_izq2, col_der2 = st.columns(2)

with col_izq2:
    st.subheader("Ventas por region")
    por_region = datos.groupby("region", as_index=True)["ventas_soles"].sum().sort_values(ascending=False)
    st.bar_chart(por_region)

with col_der2:
    st.subheader("Ventas por medio de pago")
    por_medio = datos.groupby("medio_pago", as_index=True)["ventas_soles"].sum().sort_values(ascending=False)
    st.bar_chart(por_medio)

st.divider()

# 6. Tabla de detalle, descargable.
st.subheader("Detalle de transacciones")
st.dataframe(datos.sort_values("fecha", ascending=False), hide_index=True, width="stretch")

st.download_button(
    "Descargar datos filtrados (CSV)",
    data=datos.to_csv(index=False).encode("utf-8"),
    file_name="ventas_filtradas.csv",
    mime="text/csv",
)
