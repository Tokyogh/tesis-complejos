from sqlalchemy import inspect, text

from . import db

COLUMNAS_NUEVAS = {
    "cotizaciones": [
        ("estado", "VARCHAR(30) NOT NULL DEFAULT 'Pendiente'"),
        ("observaciones", "TEXT NOT NULL DEFAULT ''"),
        ("user_id", "INTEGER"),
    ],
    "citas": [
        ("estado", "VARCHAR(30) NOT NULL DEFAULT 'Pendiente'"),
        ("observaciones", "TEXT NOT NULL DEFAULT ''"),
        ("user_id", "INTEGER"),
    ],
    "materiales": [
        ("imagen_url", "VARCHAR(500) NOT NULL DEFAULT ''"),
        ("licencia", "VARCHAR(80) NOT NULL DEFAULT ''"),
        ("fuente", "VARCHAR(120) NOT NULL DEFAULT ''"),
    ],
}

INDICES = [
    "CREATE INDEX IF NOT EXISTS ix_cotizaciones_estado ON cotizaciones (estado)",
    "CREATE INDEX IF NOT EXISTS ix_citas_estado ON citas (estado)",
    "CREATE INDEX IF NOT EXISTS ix_cotizaciones_user_id ON cotizaciones (user_id)",
    "CREATE INDEX IF NOT EXISTS ix_citas_user_id ON citas (user_id)",
]


def aplicar_migraciones():
    """Agrega columnas nuevas y sincroniza las imágenes referenciales del catálogo."""
    inspector = inspect(db.engine)
    existentes = set(inspector.get_table_names())
    aplicadas = []

    for tabla, columnas in COLUMNAS_NUEVAS.items():
        if tabla not in existentes:
            continue
        actuales = {columna["name"] for columna in inspector.get_columns(tabla)}
        for nombre, definicion in columnas:
            if nombre in actuales:
                continue
            with db.engine.begin() as conexion:
                conexion.execute(text(f"ALTER TABLE {tabla} ADD COLUMN {nombre} {definicion}"))
            aplicadas.append(f"{tabla}.{nombre}")

    if "materiales" in existentes:
        from .imagenes import IMAGENES_MATERIALES

        with db.engine.begin() as conexion:
            for clave, referencia in IMAGENES_MATERIALES.items():
                conexion.execute(
                    text(
                        "UPDATE materiales SET imagen_url = :url, licencia = :licencia, fuente = :fuente "
                        "WHERE clave = :clave AND (imagen_url IS NULL OR imagen_url = '')"
                    ),
                    {
                        "url": referencia.get("url", ""),
                        "licencia": referencia.get("licencia", ""),
                        "fuente": referencia.get("fuente", ""),
                        "clave": clave,
                    },
                )

    if aplicadas:
        with db.engine.begin() as conexion:
            for sentencia in INDICES:
                conexion.execute(text(sentencia))

    return aplicadas
