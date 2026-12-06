
import psycopg
import streamlit as st

DATABASE_URL = st.secrets["DATABASE_URL"]

ALLOWED_TABLES = [
    "customers",
    "geolocation",
    "order_items",
    "order_payments",
    "order_reviews",
    "orders",
    "product_category_name_translation",
    "products",
    "sellers"
]


def get_schema():

    with psycopg.connect(DATABASE_URL) as conn:

        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                table_name,
                column_name,
                data_type
            FROM information_schema.columns
            WHERE table_schema = 'public'
              AND table_name = ANY(%s)
            ORDER BY table_name, ordinal_position;
        """, (ALLOWED_TABLES,))

        rows = cursor.fetchall()

    schema = ""
    current_table = None

    for table, column, data_type in rows:

        if table != current_table:
            schema += f"\n\nTABLA: {table}\n"
            current_table = table

        schema += f"- {column} ({data_type})\n"

    return schema
