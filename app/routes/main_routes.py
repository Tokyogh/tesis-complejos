from flask import Blueprint, render_template, request

from ..imagenes import IMAGENES, IMAGENES_MATERIALES
from ..models import Material

main_bp = Blueprint("main", __name__)

PROYECTOS = [
    {
        "nombre": "Polideportivo Municipal de Guayaquil",
        "ubicacion": "Guayaquil, Guayas",
        "superficie": "1.800 m2 techados · 2 canchas",
        "anio": "2025",
        "estado": "Entregado",
        "descripcion": "Recuperación de dos canchas techadas en el sector urbano, con piso de goma, iluminación LED y nuevo cerramiento perimetral.",
        "inversion": "$268.000",
        "imagen": "https://images.unsplash.com/photo-1461896836934-ffe607ba8211?auto=format&fit=crop&w=1000&q=75",
    },
    {
        "nombre": "Complejo Deportivo Los Samanes",
        "ubicacion": "Guayaquil, Guayas",
        "superficie": "2.400 m2 · multicancha techada",
        "anio": "2024",
        "estado": "Entregado",
        "descripcion": "Obra nueva con cubierta metálica, pórticos de acero y losas de hormigón, más instalación deportiva completa para campeonato provincial.",
        "inversion": "$392.000",
        "imagen": "https://images.unsplash.com/photo-1517649763962-0c623066013b?auto=format&fit=crop&w=1000&q=75",
    },
    {
        "nombre": "Centro Deportivo La Carolina",
        "ubicacion": "Quito, Pichincha",
        "superficie": "4.800 m2 · 3 canchas",
        "anio": "2024",
        "estado": "Entregado",
        "descripcion": "Plan maestro con tres canchas techadas, sistema de iluminación LED y espacios de apoyo para los eventos deportivos de la capital.",
        "inversion": "$735.000",
        "imagen": "https://images.unsplash.com/photo-1574629810360-7efbbe195018?auto=format&fit=crop&w=1000&q=75",
    },
    {
        "nombre": "Gimnasio Municipal de Cuenca",
        "ubicacion": "Cuenca, Azuay",
        "superficie": "960 m2 techados",
        "anio": "2023",
        "estado": "Entregado",
        "descripcion": "Habilitación de piso deportivo de alta resistencia y cubierta a 12 m con aislación térmica, lista para competencias de altura.",
        "inversion": "$186.500",
        "imagen": "https://images.unsplash.com/photo-1431324155629-1a6deb1dec8d?auto=format&fit=crop&w=1000&q=75",
    },
    {
        "nombre": "Complejo Deportivo Ciudad de Manta",
        "ubicacion": "Manta, Manabí",
        "superficie": "2.100 m2 · multicancha",
        "anio": "2023",
        "estado": "Entregado",
        "descripcion": "Ejecución de losas de hormigón, cerramiento de malla y sistema de iluminación perimetral en zona costera con alta humedad.",
        "inversion": "$214.800",
        "imagen": "https://images.unsplash.com/photo-1546519638-68e109498ffc?auto=format&fit=crop&w=1000&q=75",
    },
    {
        "nombre": "Polideportivo Provincial de Portoviejo",
        "ubicacion": "Portoviejo, Manabí",
        "superficie": "2.850 m2 · 2 canchas",
        "anio": "2022",
        "estado": "Entregado",
        "descripcion": "Recuperación techada con estructura metálica nueva, piso asfáltico deportivo y demarcación reglamentaria para el torneo provincial.",
        "inversion": "$341.000",
        "imagen": "https://images.unsplash.com/photo-1519861531473-9200262188bf?auto=format&fit=crop&w=1000&q=75",
    },
]

SERVICIOS = [
    {
        "titulo": "Estudio de factibilidad",
        "texto": "Levantamiento en sitio, análisis de suelos y propuesta de programa preliminar para validar su proyecto en el territorio.",
    },
    {
        "titulo": "Proyecto e ingeniería",
        "texto": "Planos, detalles constructivos, cálculo estructural y coordinación de todas las especialidades.",
    },
    {
        "titulo": "Construcción y montaje",
        "texto": "Ejecución de obra, instalación de equipos deportivos y puesta en marcha de la instalación.",
    },
    {
        "titulo": "Mantención y soporte",
        "texto": "Plan anual de conservación de pisos, cubiertas e iluminación para prolongar la vida útil del recinto.",
    },
]


@main_bp.route("/")
def index():
    return render_template(
        "index.html",
        proyectos=PROYECTOS,
        servicios=SERVICIOS,
        imagenes=IMAGENES,
        total_materiales=Material.query.count(),
    )


@main_bp.route("/materiales")
def materiales():
    categorias = [
        fila[0]
        for fila in Material.query.with_entities(Material.categoria)
        .distinct()
        .order_by(Material.categoria.asc())
        .all()
    ]

    seleccion = (request.args.get("categoria") or "").strip()
    categoria_actual = "Todas"
    consulta = Material.query.order_by(Material.categoria.asc(), Material.nombre.asc())

    if seleccion and seleccion in categorias:
        categoria_actual = seleccion
        consulta = consulta.filter(Material.categoria == seleccion)

    items = []
    for material in consulta.all():
        imagen = IMAGENES_MATERIALES.get(material.clave, {})
        items.append(
            {
                "id": material.id,
                "clave": material.clave,
                "nombre": material.nombre,
                "unidad": material.unidad,
                "categoria": material.categoria,
                "precio_referencial": material.precio_referencial,
                "precio_con_merma": material.precio_con_merma,
                "merma_pct": material.merma_pct,
                "descripcion": material.descripcion,
                "imagen": material.imagen_url or imagen.get("url", ""),
                "licencia": material.licencia or imagen.get("licencia", ""),
                "fuente": material.fuente or imagen.get("fuente", ""),
            }
        )

    return render_template(
        "materiales.html",
        materiales=items,
        categorias=categorias,
        categoria_actual=categoria_actual,
        seleccion=seleccion,
    )
