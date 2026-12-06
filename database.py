
import pandas as pd
import psycopg
import streamlit as st

from sql_validator import validate_sql


DATABASE_URL = st.secrets["DATABASE_URL"]

MAX_ROWS = 500
QUERY_TIMEOUT_MS = 15000


def execute_query(sql):

    # Primera barrera: validar nuevamente la consulta
    validate_sql(sql)

    # Limpiar espacios y punto y coma final
    clean_sql = sql.strip().rstrip(";").strip()

    with psycopg.connect(
        DATABASE_URL,
        connect_timeout=10
    ) as conn:

        # Iniciar transacción
        with conn.transaction():

            # Impedir modificaciones durante la transacción
            conn.execute(
                "SET TRANSACTION READ ONLY"
            )

            # Limitar ejecución a 15 segundos
            conn.execute(
                f"SET LOCAL statement_timeout = {QUERY_TIMEOUT_MS}"
            )

            # Limitar resultados a 501 para detectar exceso
            limited_sql = f"""
                SELECT *
                FROM ({clean_sql}) AS limited_result
                LIMIT {MAX_ROWS + 1}
            """

            df = pd.read_sql_query(
                limited_sql,
                conn
            )

            # Detectar si se superó el límite
            if len(df) > MAX_ROWS:

                df = df.iloc[:MAX_ROWS].copy()

                st.warning(
                    f"Se muestran únicamente las primeras "
                    f"{MAX_ROWS} filas."
                )

            return df
