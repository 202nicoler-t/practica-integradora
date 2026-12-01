from pathlib import Path
import sqlite3
import joblib
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Workforce Analytics — Entregable 4", layout="wide")

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "empleados_limpio.db"
CSV_PATH = BASE_DIR / "data" / "empleados_analitica.csv"
MODEL_PATH = BASE_DIR / "models" / "modelo_salario_v1.joblib"

FEATURES = [
    "departamento",
    "ciudad",
    "edad",
    "anios_experiencia",
    "antiguedad_empresa",
    "satisfaccion_laboral",
]


@st.cache_data
def cargar_datos() -> tuple[pd.DataFrame, str]:
    if DB_PATH.exists():
        conn = sqlite3.connect(DB_PATH)
        tablas = pd.read_sql("SELECT name FROM sqlite_master WHERE type='table';", conn)
        tabla = "empleados" if "empleados" in tablas["name"].tolist() else tablas["name"].iloc[0]
        df = pd.read_sql(f"SELECT * FROM {tabla}", conn)
        conn.close()
        df.columns = [c.strip().lower() for c in df.columns]
        return df, f"SQLite ({DB_PATH.name} -> {tabla})"

    if CSV_PATH.exists():
        df = pd.read_csv(CSV_PATH)
        df.columns = [c.strip().lower() for c in df.columns]
        return df, f"CSV ({CSV_PATH.name})"

    raise FileNotFoundError("No se encontró empleados_limpio.db ni empleados_analitica.csv en data/.")


@st.cache_resource
def cargar_modelo():
    if not MODEL_PATH.exists():
        return None
    return joblib.load(MODEL_PATH)


def extraer_estimador(artefacto) -> tuple[object | None, str]:
    if artefacto is None:
        return None, "Sin modelo serializado"

    if hasattr(artefacto, "predict"):
        return artefacto, "Modelo Ridge (alpha=10)"

    if isinstance(artefacto, dict):
        claves_estimador = ("pipeline", "model", "estimator", "modelo")
        for clave in claves_estimador:
            candidato = artefacto.get(clave)
            if candidato is not None and hasattr(candidato, "predict"):
                nombre = (
                    artefacto.get("modelo_nombre")
                    or artefacto.get("model_name")
                    or "Modelo Ridge (alpha=10)"
                )
                return candidato, str(nombre)

    raise TypeError(
        "El archivo .joblib no contiene un estimador con método .predict() en una clave reconocida."
    )


st.title("Workforce Analytics — Aplicación de Analítica y Predicción Salarial")
st.caption("Entregable 4 | Integración de datos limpios, hallazgos del EDA y modelo Ridge (alpha=10)")

try:
    df, fuente_datos = cargar_datos()
except Exception as exc:
    st.error(f"Error al cargar datos limpios: {exc}")
    st.stop()

st.sidebar.caption(f"Fuente activa: {fuente_datos}")

# Filtros globales en barra lateral
st.sidebar.header("Filtros globales")
deptos = ["Todos"] + sorted(df["departamento"].dropna().astype(str).unique().tolist())
ciudades = ["Todas"] + sorted(df["ciudad"].dropna().astype(str).unique().tolist())

sel_depto = st.sidebar.selectbox("Departamento", deptos)
sel_ciudad = st.sidebar.selectbox("Ciudad", ciudades)

df_filtrado = df.copy()
if sel_depto != "Todos":
    df_filtrado = df_filtrado[df_filtrado["departamento"] == sel_depto]
if sel_ciudad != "Todas":
    df_filtrado = df_filtrado[df_filtrado["ciudad"] == sel_ciudad]

# Panel de KPIs
col1, col2, col3, col4 = st.columns(4)
col1.metric("Registros filtrados", len(df_filtrado))
if len(df_filtrado) > 0:
    col2.metric("Salario promedio", f"${df_filtrado['salario_mensual'].mean():,.2f}")
    col3.metric("Salario mediano", f"${df_filtrado['salario_mensual'].median():,.2f}")
    col4.metric("Satisfacción promedio", f"{df_filtrado['satisfaccion_laboral'].mean():.2f} / 5")
else:
    col2.metric("Salario promedio", "N/A")
    col3.metric("Salario mediano", "N/A")
    col4.metric("Satisfacción promedio", "N/A")

if len(df_filtrado) == 0:
    st.warning("No hay registros con esa combinación de filtros. Ajusta departamento o ciudad.")
    st.stop()

# Visualizaciones interactivas con Plotly
st.subheader("Exploración visual interactiva")
g1, g2 = st.columns(2)

with g1:
    fig_box = px.box(
        df_filtrado,
        x="departamento",
        y="salario_mensual",
        color="departamento",
        points="all",
        title="Distribución de salario mensual por departamento",
    )
    st.plotly_chart(fig_box, width="stretch")

with g2:
    fig_scatter = px.scatter(
        df_filtrado,
        x="anios_experiencia",
        y="salario_mensual",
        color="departamento",
        hover_data=["ciudad", "satisfaccion_laboral"],
        title="Años de experiencia vs. salario mensual",
    )
    st.plotly_chart(fig_scatter, width="stretch")

# Predicción con el modelo del Entregable 3
st.subheader("Estimación de salario mensual")

error_modelo = None
estimador = None
nombre_modelo = "Modelo Ridge (alpha=10)"

try:
    artefacto = cargar_modelo()
    estimador, nombre_modelo = extraer_estimador(artefacto)
except Exception as exc:
    error_modelo = exc

with st.form("form_prediccion"):
    f1, f2, f3 = st.columns(3)
    with f1:
        p_depto = st.selectbox(
            "Departamento", sorted(df["departamento"].dropna().astype(str).unique().tolist())
        )
        p_ciudad = st.selectbox(
            "Ciudad", sorted(df["ciudad"].dropna().astype(str).unique().tolist())
        )
    with f2:
        p_edad = st.number_input("Edad", min_value=18, max_value=70, value=30, step=1)
        p_exp = st.number_input("Años de experiencia", min_value=0, max_value=45, value=5, step=1)
    with f3:
        p_ant = st.number_input(
            "Antigüedad en la empresa (años)", min_value=0, max_value=40, value=2, step=1
        )
        p_sat = st.slider(
            "Satisfacción laboral", min_value=1.0, max_value=5.0, value=3.0, step=0.5
        )

    submitted = st.form_submit_button("Calcular estimación")

if submitted:
    entrada = pd.DataFrame([{
        "departamento": p_depto,
        "ciudad": p_ciudad,
        "edad": p_edad,
        "anios_experiencia": p_exp,
        "antiguedad_empresa": p_ant,
        "satisfaccion_laboral": p_sat,
    }])[FEATURES]

    if error_modelo is not None:
        st.error("No se pudo cargar o interpretar el modelo serializado:")
        st.exception(error_modelo)

    if estimador is not None:
        try:
            pred = float(estimador.predict(entrada)[0])
            st.success(f"Salario mensual estimado ({nombre_modelo}): **${pred:,.2f} MXN**")
        except Exception as exc:
            st.error("Falló la predicción con el modelo; se muestra la mediana de respaldo:")
            st.exception(exc)
            respaldo = float(df_filtrado["salario_mensual"].median())
            st.warning(f"Modo degradado (mediana filtrada): **${respaldo:,.2f} MXN**")
    else:
        respaldo = float(df_filtrado["salario_mensual"].median())
        st.warning(
            f"Modelo no disponible en `models/`. Modo degradado usando la mediana filtrada: **${respaldo:,.2f} MXN**"
        )

st.info(
    "Limitaciones de datos y modelo: el conjunto limpio cuenta con 27 registros y presenta asimetría "
    "por valores altos (como un registro cercano a $280,000 en Operaciones), por lo que la predicción "
    "es orientativa y conviene revisarla junto con la mediana y el contexto del puesto."
)