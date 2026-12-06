
import time
import streamlit as st

from sql_generator import generate_sql
from database import execute_query
from interpreter import explain_result
from sql_validator import validate_sql


# =====================================
# CONFIGURACIÓN DE LA PÁGINA
# =====================================

st.set_page_config(
    page_title="INSIGHT BI AGENT",
    page_icon="🧠",
    layout="wide"
)

st.title("🧠 INSIGHT BI AGENT")

st.caption(
    "Consulta tu base de datos utilizando lenguaje natural."
)


# =====================================
# CONFIGURACIÓN DE SEGURIDAD
# =====================================

MAX_QUERIES_PER_MINUTE = 5
MAX_QUERIES_PER_SESSION = 30
MAX_QUESTION_LENGTH = 500


# Inicializar variables de sesión
if "query_timestamps" not in st.session_state:
    st.session_state.query_timestamps = []

if "total_queries" not in st.session_state:
    st.session_state.total_queries = 0


# =====================================
# PREGUNTA DEL USUARIO
# =====================================

question = st.text_input(
    "Pregunta",
    placeholder="Ej: ¿Cuáles fueron las 10 ciudades con más ventas?",
    max_chars=MAX_QUESTION_LENGTH
)


# =====================================
# BOTÓN CONSULTAR
# =====================================

if st.button("Consultar", type="primary"):

    if not question.strip():
        st.warning("Escribe una pregunta.")
        st.stop()

    # Obtener tiempo actual
    current_time = time.time()

    # Conservar consultas del último minuto
    st.session_state.query_timestamps = [
        timestamp
        for timestamp in st.session_state.query_timestamps
        if current_time - timestamp < 60
    ]

    # CONTROL 1: Máximo de consultas por minuto
    if len(st.session_state.query_timestamps) >= MAX_QUERIES_PER_MINUTE:

        st.warning(
            "Has alcanzado el límite de 5 consultas por minuto. "
            "Espera un momento antes de intentarlo nuevamente."
        )

        st.stop()

    # CONTROL 2: Máximo de consultas por sesión
    if st.session_state.total_queries >= MAX_QUERIES_PER_SESSION:

        st.error(
            "Has alcanzado el máximo de 30 consultas de esta sesión."
        )

        st.stop()

    # Registrar consulta
    st.session_state.query_timestamps.append(current_time)
    st.session_state.total_queries += 1

    try:

        # 1. GENERAR SQL
        with st.spinner("🧠 Generando SQL..."):

            sql = generate_sql(question)

        # 2. VALIDAR SQL
        with st.spinner("🔐 Validando seguridad SQL..."):

            validate_sql(sql)

        st.subheader("📄 SQL generado")
        st.code(sql, language="sql")

        # 3. CONSULTAR BASE DE DATOS
        with st.spinner("📊 Consultando Supabase..."):

            df = execute_query(sql)

        # 4. MOSTRAR RESULTADOS
        st.subheader("📈 Resultado")

        if df.empty:

            st.warning(
                "La consulta no devolvió resultados."
            )

        else:

            st.dataframe(
                df,
                width="stretch"
            )

            # 5. VISUALIZACIÓN AUTOMÁTICA
            if len(df.columns) == 2:

                x = df.columns[0]
                y = df.columns[1]

                if df[y].dtype.kind in "iuf":

                    st.subheader("📊 Visualización")

                    st.bar_chart(
                        df.set_index(x)
                    )

            # 6. INTERPRETACIÓN CON IA
            with st.spinner("🧠 Analizando resultados..."):

                analysis = explain_result(
                    question,
                    df
                )

            st.subheader("🧠 Interpretación")

            st.success(analysis)

    except Exception:

        st.error(
            "No fue posible procesar la consulta. "
            "Verifica la pregunta o intenta con otra consulta."
        )


# =====================================
# INFORMACIÓN DE USO
# =====================================

st.divider()

st.caption(
    "INSIGHT BI AGENT | Consultas limitadas para proteger "
    "los recursos de la aplicación."
)
