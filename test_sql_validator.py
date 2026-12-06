
from sql_validator import validate_sql


tests = [
    # Consultas permitidas
    ("SELECT COUNT(*) FROM customers", True),
    ("SELECT AVG(customer_zip_code_prefix) FROM customers", True),
    ("SELECT * FROM customers", True),
    ("SELECT c.customer_id FROM customers c", True),

    (
        "SELECT customer_state, COUNT(*) "
        "FROM customers GROUP BY customer_state",
        True
    ),

    (
        "SELECT DATE_TRUNC('month', order_purchase_timestamp) "
        "FROM orders",
        True
    ),

    # Consultas prohibidas
    ("SELECT * FROM users", False),
    ("SELECT PG_SLEEP(10)", False),
    ("SELECT NEXTVAL('mi_secuencia')", False),
    ("SELECT * FROM auth.users", False),
    ("SELECT pg_catalog.pg_sleep(10)", False),
    ("DROP TABLE customers", False),
    ("DELETE FROM customers", False),
    ("UPDATE customers SET customer_city = 'test'", False),

    (
        "SELECT COUNT(*) FROM customers; "
        "SELECT * FROM orders",
        False
    ),
]


correctas = 0

print("\n========== PRUEBAS DE SEGURIDAD SQL ==========\n")

for sql, esperado in tests:

    try:
        validate_sql(sql)
        resultado = True
        motivo = "Consulta permitida"

    except Exception as error:
        resultado = False
        motivo = str(error)

    if resultado == esperado:
        correctas += 1
        estado = "OK"
    else:
        estado = "REVISAR"

    print(f"[{estado}] {sql}")

    if resultado != esperado:
        print(f"    Motivo: {motivo}")

    print()


print("==============================================")
print(f"RESULTADO: {correctas}/{len(tests)} pruebas correctas")
print("==============================================")
