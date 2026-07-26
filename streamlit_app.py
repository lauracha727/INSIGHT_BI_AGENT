import streamlit as st

from sql_generator import generate_sql
from database import execute_query
from interpreter import explain_result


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
# PREGUNTA DEL USUARIO
# =====================================

question = st.text_input(
    "Pregunta",
    placeholder="Ej: ¿Cuáles fueron las 10 ciudades con más ventas?"
)


# =====================================
# BOTÓN CONSULTAR
# =====================================

if st.button("Consultar"):

    if not question.strip():
        st.warning("Escribe una pregunta.")
        st.stop()

    try:

        # =====================================
        # 1. GENERAR SQL
        # =====================================

        with st.spinner("🧠 Generando SQL..."):

            sql = generate_sql(question)

        st.subheader("📄 SQL generado")

        st.code(
            sql,
            language="sql"
        )


        # =====================================
        # 2. CONSULTAR BASE DE DATOS
        # =====================================

        with st.spinner("📊 Consultando Supabase..."):

            df = execute_query(sql)


        # =====================================
        # 3. MOSTRAR RESULTADOS
        # =====================================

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


            # =====================================
            # 4. VISUALIZACIÓN AUTOMÁTICA
            # =====================================

            if len(df.columns) == 2:

                x = df.columns[0]
                y = df.columns[1]

                # Verifica que la segunda columna
                # sea numérica

                if df[y].dtype.kind in "iuf":

                    st.subheader(
                        "📊 Visualización"
                    )

                    st.bar_chart(
                        df.set_index(x)
                    )


            # =====================================
            # 5. INTERPRETACIÓN CON IA
            # =====================================

            with st.spinner(
                "🧠 Analizando resultados..."
            ):

                analysis = explain_result(
                    question,
                    df
                )

            st.subheader(
                "🧠 Interpretación"
            )

            st.success(
                analysis
            )


    except Exception as e:

        st.error(
            f"Ocurrió un error:\n\n{e}"
        )