
import sqlglot
from sqlglot import exp


# Tablas autorizadas
ALLOWED_TABLES = {
    "customers",
    "geolocation",
    "order_items",
    "order_payments",
    "order_reviews",
    "orders",
    "product_category_name_translation",
    "products",
    "sellers"
}


# Funciones SQL permitidas
ALLOWED_FUNCTIONS = {
    "COUNT",
    "SUM",
    "AVG",
    "MIN",
    "MAX",
    "ROUND",
    "ABS",
    "CEIL",
    "FLOOR",
    "LOWER",
    "UPPER",
    "TRIM",
    "LTRIM",
    "RTRIM",
    "LENGTH",
    "SUBSTRING",
    "REPLACE",
    "CONCAT",
    "COALESCE",
    "NULLIF",
    "CAST",
    "EXTRACT",
    "DATE_TRUNC",
    "TIMESTAMP_TRUNC",
    "DATE_PART",
    "TO_CHAR",
    "TO_DATE"
}


# Operaciones SQL prohibidas
FORBIDDEN_EXPRESSIONS = (
    exp.Insert,
    exp.Update,
    exp.Delete,
    exp.Create,
    exp.Drop,
    exp.Alter,
    exp.TruncateTable,
    exp.Command
)


def validate_sql(sql):

    if not sql or not sql.strip():
        raise ValueError("La consulta SQL está vacía.")

    try:
        statements = sqlglot.parse(sql, read="postgres")

    except Exception:
        raise ValueError(
            "La consulta SQL no tiene una sintaxis válida."
        )

    # Permitir únicamente una sentencia
    if len(statements) != 1 or statements[0] is None:
        raise ValueError(
            "Solo se permite una consulta SQL por solicitud."
        )

    tree = statements[0]

    # Permitir únicamente SELECT
    if not isinstance(tree, exp.Select):
        raise ValueError(
            "Solo se permiten consultas SELECT."
        )

    # Bloquear SELECT INTO
    if tree.args.get("into"):
        raise ValueError(
            "SELECT INTO no está permitido."
        )

    # Bloquear bloqueos de filas
    if tree.args.get("locks"):
        raise ValueError(
            "Los bloqueos de filas no están permitidos."
        )

    # Bloquear consultas recursivas
    with_clause = tree.args.get("with")

    if with_clause and with_clause.args.get("recursive"):
        raise ValueError(
            "Las consultas recursivas no están permitidas."
        )

    for node in tree.walk():

        # Bloquear operaciones de escritura
        if isinstance(node, FORBIDDEN_EXPRESSIONS):
            raise ValueError(
                "La consulta contiene una operación no permitida."
            )

        # Validar tablas
        if isinstance(node, exp.Table):

            table_name = node.name.lower()

            if table_name not in ALLOWED_TABLES:
                raise ValueError(
                    f"La tabla '{table_name}' no está autorizada."
                )

            # Solo permitir esquema public
            if node.db and node.db.lower() != "public":
                raise ValueError(
                    "Solo se permite consultar el esquema public."
                )

            # Bloquear otros catálogos
            if node.catalog:
                raise ValueError(
                    "No se permite consultar otros catálogos."
                )

            # Bloquear referencias dinámicas
            if not isinstance(node.this, exp.Identifier):
                raise ValueError(
                    "La referencia a la tabla no está permitida."
                )

        # Validar funciones
        if isinstance(node, exp.Func):

            # Bloquear funciones calificadas por esquema
            if isinstance(node.this, exp.Dot):
                raise ValueError(
                    "No se permiten funciones calificadas por esquema."
                )

            function_name = (
                node.name.upper()
                if isinstance(node, exp.Anonymous)
                else node.sql_name().upper()
            )

            if function_name not in ALLOWED_FUNCTIONS:
                raise ValueError(
                    f"La función '{function_name}' no está autorizada."
                )

        # Bloquear notación de punto
        if isinstance(node, exp.Dot):
            raise ValueError(
                "La notación de punto no está permitida."
            )

    return True
