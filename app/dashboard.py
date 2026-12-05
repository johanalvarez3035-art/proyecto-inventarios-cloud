# Dashboard interactivo para el análisis y visualización
# de inventarios, indicadores KPI y predicción de demanda.

import io
from pathlib import Path

import joblib
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Análisis de Inventarios", layout="wide")

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data" / "processed" / "inventario_clean.csv"
MODEL = BASE / "models" / "mejor_modelo.joblib"
METRICAS = BASE / "models" / "comparacion_modelos.csv"


@st.cache_data
def cargar():
    return pd.read_csv(DATA, parse_dates=["fecha_ultimo_ingreso"])


df = cargar()
st.title("Sistema de análisis de inventarios")

tab_dash, tab_pred, tab_datos = st.tabs(["Dashboard", "Predicción de demanda", "Datos"])

# ---------------- Filtros (4) ----------------
st.sidebar.header("Filtros")
cats = sorted(df["categoria"].unique())
alms = sorted(df["almacen"].unique())
ests = sorted(df["estado_stock"].unique())
provs = sorted(df["proveedor"].unique())

f_cat = st.sidebar.multiselect("Categoría", cats, default=cats, help="Selecciona las categorías de productos que deseas consultar.")
f_alm = st.sidebar.multiselect("Almacén", alms, default=alms, help="Selecciona los almacenes que deseas analizar.")
f_est = st.sidebar.multiselect("Estado del stock", ests, default=ests, help="Filtra los productos según su nivel de existencias.")
f_prov = st.sidebar.multiselect("Proveedor", provs, default=provs, help="Selecciona los proveedores que deseas consultar.")

f = df[df["categoria"].isin(f_cat) & df["almacen"].isin(f_alm) & df["estado_stock"].isin(f_est) & df["proveedor"].isin(f_prov)]

with tab_dash:
    if f.empty:
        st.warning("No hay datos con los filtros seleccionados.")
    else:
        # ---------------- KPIs (6) ----------------
        c1, c2, c3, c4, c5, c6 = st.columns(6)
        c1.metric("Valor total del inventario", f"${f['valor_inventario'].sum():,.0f}")
        c2.metric("Productos", f"{len(f)}")
        c3.metric("Agotados", int((f["estado_stock"] == "Agotado").sum()))
        c4.metric("Stock bajo", int((f["estado_stock"] == "Bajo").sum()))
        c5.metric("Margen promedio", f"{f['margen_pct'].mean():.1f}%")
        c6.metric("Demanda mensual total", f"{f['demanda_mensual'].sum():,}")

        # ---------------- Gráficas (6 tipos) ----------------
        g1, g2 = st.columns(2)
        val_cat = f.groupby("categoria", as_index=False)["valor_inventario"].sum()
        g1.plotly_chart(px.bar(val_cat, x="categoria", y="valor_inventario",
                       title="Valor del inventario por categoría",
                       color="categoria"), use_container_width=True)
        g2.plotly_chart(px.pie(f, names="estado_stock",
                       title="Distribución del inventario por estado",
                       color="estado_stock"), use_container_width=True)

        g3, g4 = st.columns(2)
        por_mes = f.groupby("mes_ingreso", as_index=False)["stock_actual"].sum().sort_values("mes_ingreso")
        g3.plotly_chart(px.line(por_mes, x="mes_ingreso", y="stock_actual", markers=True,
                                title="Stock ingresado por mes"), use_container_width=True)
        g4.plotly_chart(px.histogram(f, x="margen_pct", nbins=20, title="Distribución del margen (%)"),
                        use_container_width=True)

        g5, g6 = st.columns(2)
        g5.plotly_chart(px.scatter(f, x="precio_venta", y="demanda_mensual", color="categoria",
                                   hover_data=["producto"], title="Precio de venta vs demanda mensual"),
                        use_container_width=True)
        g6.plotly_chart(px.box(f, x="almacen", y="stock_actual", title="Stock actual por almacén"),
                        use_container_width=True)

        # ---------------- Reporte Excel ----------------
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            f.to_excel(writer, sheet_name="Inventario filtrado", index=False)
            val_cat.to_excel(writer, sheet_name="Valor por categoria", index=False)
        st.download_button("Descargar reporte (Excel)", data=buffer.getvalue(),
                           file_name="reporte_inventario.xlsx",
                           mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

with tab_pred:
    st.subheader("Predice la demanda mensual de un producto")
    if not MODEL.exists():
        st.error("Aún no existe el modelo. Ejecuta: python app/train_model.py")
    else:
        modelo = joblib.load(MODEL)
        if METRICAS.exists():
            st.markdown("Comparación de modelos")
            st.dataframe(pd.read_csv(METRICAS), use_container_width=True)

        a, b, c = st.columns(3)
        categoria = a.selectbox("Categoría", cats)
        almacen = b.selectbox("Almacén", alms)
        proveedor = c.selectbox("Proveedor", sorted(df["proveedor"].unique()))
        stock_minimo = a.number_input("Stock mínimo", min_value=1, max_value=200, value=30)
        precio_venta = b.number_input("Precio de venta ($)", min_value=1.0, value=50.0)
        dias_reabasto = c.number_input("Días de reabasto", min_value=1, max_value=60, value=7)

        if st.button("Predecir demanda"):
            nuevo = pd.DataFrame([{
                "categoria": categoria, "almacen": almacen, "proveedor": proveedor,
                "stock_minimo": stock_minimo, "precio_venta": precio_venta,
                "dias_reabasto": dias_reabasto,
            }])
            pred = modelo.predict(nuevo)[0]
            st.success(f"Demanda mensual estimada: {pred:,.0f} unidades")

with tab_datos:
    st.dataframe(f, use_container_width=True)