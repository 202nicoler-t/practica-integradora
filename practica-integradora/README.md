# Workforce Analytics — Entregable 4

Aplicación interactiva de analítica descriptiva y estimación salarial construida sobre el flujo de trabajo de los Entregables 1 a 3, con datos limpios almacenados en SQLite (`empleados_limpio.db`) y un modelo de regresión regularizada (`Ridge` con `alpha=10`) serializado en `models/modelo_salario_v1.joblib`.

## 1. Problema y objetivo

El proyecto aborda el análisis exploratorio y la estimación del salario mensual (`salario_mensual`) a partir de variables organizacionales, geográficas y de trayectoria laboral (`departamento`, `ciudad`, `edad`, `anios_experiencia`, `antiguedad_empresa` y `satisfaccion_laboral`).

El objetivo del **Entregable 4** es centralizar los resultados de los entregables previos en una aplicación web usable en Streamlit, acompañar su ejecución con documentación clara y preparar el cierre y la presentación del proyecto.

## 2. Resumen del proyecto (Entregables 1 a 3)

* **Entregable 1 — Datos y preparación:** Se depuró y consolidó el conjunto de datos en `data/empleados_limpio.db` (con **27 registros limpios**) y `data/empleados_analitica.csv`, documentando las columnas en `docs/diccionario_datos.md`.
* **Entregable 2 — Principales hallazgos (EDA):** Se analizaron distribuciones y diferencias salariales por departamento y ciudad, documentando los resultados en `docs/hallazgos.md` y guardando las gráficas en `docs/figuras/`. Se identificaron variaciones marcadas entre áreas (como Ventas y Operaciones) y la presencia de valores altos atípicos, incluyendo un registro cercano a **$280,000** en Operaciones.
* **Entregable 3 — Modelo predictivo validado:** En `notebooks/03_modelado.ipynb` se planteó un problema de regresión para `salario_mensual` evitando fuga de información (excluyendo variables derivadas del propio salario y ajustando preprocesadores dentro de cada flujo). Se comparó una línea base (`DummyRegressor` con la mediana) contra modelos supervisados usando validación cruzada y prueba, seleccionando **Ridge (`alpha=10`)** por su estabilidad ante la muestra reducida y guardándolo en `models/modelo_salario_v1.joblib`.

## 3. Estructura del repositorio

```text
practica-integradora/
├── app/
│   ├── __init__.py
│   ├── .gitkeep
│   └── app.py
├── data/
│   ├── .gitkeep
│   ├── empleados_analitica.csv
│   └── empleados_limpio.db
├── docs/
│   ├── figuras/
│   ├── diccionario_datos.md
│   └── hallazgos.md
├── models/
│   ├── .gitkeep
│   └── modelo_salario_v1.joblib
├── notebooks/
│   ├── 01_limpieza_y_bd.ipynb
│   ├── 02_eda_visual_estadistica.ipynb
│   └── 03_modelado.ipynb
├── sql/
├── README.md
└── requirements.txt

## 4. Instalación y ejecución

1. Instala las dependencias desde la raíz del proyecto:
   ```bash
   python -m pip install -r requirements.txt