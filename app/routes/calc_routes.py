import json
import math
import re

from flask import Blueprint, jsonify, render_template, request
from flask_login import current_user

from .. import db
from ..models import Cotizacion, Material
from ..validacion import correo_valido

calc_bp = Blueprint("calc", __name__, url_prefix="/calculadora")

LIMITE_LADO = 200.0
LIMITE_ALTURA = 30.0
LIMITE_CANCHAS = 12
PORCENTAJE_INDIRECTOS_DEFECTO = 18.0

NUMERO_RE = re.compile(r"^\d+(?:\.\d+)?$")
ENTERO_RE = re.compile(r"^\d+$")
CARACTERES_PROHIBIDOS_RE = re.compile(r"[\x00-\x1f\x7f<>]+")

COMPONENTES = [
    {
        "clave": "terreno_compactacion",
        "etiqueta": "Terreno y fundaciones",
        "descripcion": "Desbroce, relleno y compactación del terreno de fundación.",
    },
    {
        "clave": "hormigon_premezclado",
        "etiqueta": "Losa de hormigón",
        "descripcion": "Losa de fundación en hormigón premezclado según espesor.",
    },
    {
        "clave": "malla_losa",
        "etiqueta": "Malla de refuerzo",
        "descripcion": "Malla electrosoldada como refuerzo de la losa.",
    },
    {
        "clave": "piso_deportivo",
        "etiqueta": "Piso deportivo techado",
        "descripcion": "Manta asfáltica para canchas cubiertas de alto tráfico.",
    },
    {
        "clave": "cesped_sintetico",
        "etiqueta": "Césped sintético",
        "descripcion": "Superficie de césped artificial para canchas al aire libre o techadas.",
    },
    {
        "clave": "estructura_cubierta",
        "etiqueta": "Cubierta metálica",
        "descripcion": "Estructura y cobertura para techumbre del recinto.",
    },
    {
        "clave": "portales_estructura",
        "etiqueta": "Portales estructurales",
        "descripcion": "Pórticos prefabricados con fundación cada 5 metros de desarrollo.",
    },
    {
        "clave": "malla_cerramiento",
        "etiqueta": "Cierre perimetral",
        "descripcion": "Malla metálica de protección en todo el perímetro.",
    },
    {
        "clave": "postes_cercamiento",
        "etiqueta": "Postes de cerco",
        "descripcion": "Postes de acero galvanizado cada 2,5 metros lineales.",
    },
    {
        "clave": "luminaria_led",
        "etiqueta": "Iluminación LED",
        "descripcion": "Una luminaria LED cada 100 m2 de superficie de juego.",
    },
    {
        "clave": "demarcacion",
        "etiqueta": "Pintura y demarcación",
        "descripcion": "Demarcación reglamentaria de líneas de juego.",
    },
    {
        "clave": "tablero_basquetbol",
        "etiqueta": "Tableros de básquetbol",
        "descripcion": "Dos tableros reglamentarios por cancha.",
    },
]

CLAVES_COMPONENTES = {componente["clave"] for componente in COMPONENTES}


def _texto_seguro(valor, limite):
    texto = str(valor or "")
    texto = re.sub(r"<[^>]*>", "", texto)
    texto = re.sub(r"\s+", " ", texto.replace("\r", " ").replace("\n", " ")).strip()
    return CARACTERES_PROHIBIDOS_RE.sub("", texto)[:limite]


def _numero_seguro(valor, permitir_decimales=True):
    texto = str(valor if valor is not None else "").strip()
    patron = NUMERO_RE if permitir_decimales else ENTERO_RE
    if not patron.fullmatch(texto):
        return None
    numero = float(texto)
    if numero < 0 or not math.isfinite(numero):
        return None
    return int(numero) if not permitir_decimales else numero


def _componentes_seguros(valor):
    if isinstance(valor, str):
        valor = [valor]
    if not isinstance(valor, (list, tuple)):
        return []
    return [clave for clave in valor if isinstance(clave, str) and clave in CLAVES_COMPONENTES]


def _redondear(cantidad, decimales=2):
    if cantidad <= 0:
        return 0.0
    return round(cantidad, decimales)


def cantidades_por_clave(contexto, clave):
    """Devuelve la cantidad estimada de material para un componente."""
    area = contexto["area"]
    perimetro = contexto["perimetro"]
    cubierta = contexto["superficie_cubierta"]
    losa = contexto["volumen_losa"]
    tercios = contexto["terreno"]

    if clave == "terreno_compactacion":
        return _redondear(tercios)
    if clave == "hormigon_premezclado":
        return _redondear(losa)
    if clave == "malla_losa":
        return _redondear(area)
    if clave == "piso_deportivo":
        return _redondear(area)
    if clave == "cesped_sintetico":
        return _redondear(area)
    if clave == "estructura_cubierta":
        return _redondear(cubierta)
    if clave == "portales_estructura":
        return float(math.ceil(perimetro / 5.0))
    if clave == "malla_cerramiento":
        return _redondear(perimetro * contexto["altura"])
    if clave == "postes_cercamiento":
        return float(math.ceil(perimetro / 2.5))
    if clave == "luminaria_led":
        return float(max(math.ceil(area / 100.0), 1))
    if clave == "demarcacion":
        return _redondear(perimetro * 2.0)
    if clave == "tablero_basquetbol":
        return float(2 * contexto["num_canchas"])
    return 0.0


def calcular_presupuesto(datos):
    """Procesa los datos del formulario y devuelve un presupuesto preliminar desglosado."""
    largo = _numero_seguro(datos.get("largo")) or 0.0
    ancho = _numero_seguro(datos.get("ancho")) or 0.0
    altura = _numero_seguro(datos.get("altura")) or 8.0
    espesor_losa = _numero_seguro(datos.get("espesor_losa")) or 0.15
    num_canchas = _numero_seguro(datos.get("num_canchas"), permitir_decimales=False)
    num_canchas = num_canchas if num_canchas is not None else 1
    indirectos = _numero_seguro(datos.get("indirectos"))
    indirectos = indirectos if indirectos is not None else PORCENTAJE_INDIRECTOS_DEFECTO

    area = _redondear(largo * ancho * num_canchas)
    perimetro = _redondear(2 * (largo + ancho) * num_canchas)

    contexto = {
        "largo": largo,
        "ancho": ancho,
        "altura": altura,
        "espesor_losa": espesor_losa,
        "num_canchas": num_canchas,
        "area": area,
        "perimetro": perimetro,
        "superficie_cubierta": _redondear(area * 1.1),
        "volumen_losa": _redondear(area * espesor_losa),
        "terreno": _redondear(area * espesor_losa * 1.5),
    }

    claves = _componentes_seguros(datos.get("componentes"))

    materiales = {
        material.clave: material for material in Material.query.filter(Material.clave.in_(claves)).all()
    }

    lineas = []
    for componente in COMPONENTES:
        clave = componente["clave"]
        if clave not in claves or clave not in materiales:
            continue
        material = materiales[clave]
        cantidad_base = cantidades_por_clave(contexto, clave)
        if cantidad_base <= 0:
            continue
        cantidad = _redondear(cantidad_base * (1 + (material.merma_pct or 0) / 100), 2)
        if clave in ("portales_estructura", "postes_cercamiento", "luminaria_led", "tablero_basquetbol"):
            cantidad = float(math.ceil(cantidad))
        subtotal = cantidad * material.precio_referencial
        lineas.append(
            {
                "clave": clave,
                "etiqueta": componente["etiqueta"],
                "material": material.nombre,
                "unidad": material.unidad,
                "cantidad": cantidad,
                "precio_unitario": material.precio_referencial,
                "merma_pct": material.merma_pct or 0.0,
                "subtotal": round(subtotal, 0),
            }
        )

    costo_directo = round(sum(linea["subtotal"] for linea in lineas), 0)
    monto_indirectos = round(costo_directo * indirectos / 100, 0)
    costo_total = round(costo_directo + monto_indirectos, 0)

    if area > 0 and costo_total > 0:
        costo_m2 = round(costo_total / area, 0)
    else:
        costo_m2 = 0.0

    return {
        "lineas": lineas,
        "parametros": contexto,
        "costo_directo": costo_directo,
        "porcentaje_indirectos": indirectos,
        "monto_indirectos": monto_indirectos,
        "costo_total": costo_total,
        "costo_m2": costo_m2,
    }


def _parse_datos(origen):
    componentes = origen.getlist("componentes") if hasattr(origen, "getlist") else origen.get("componentes")
    return {
        "largo": origen.get("largo"),
        "ancho": origen.get("ancho"),
        "altura": origen.get("altura"),
        "espesor_losa": origen.get("espesor_losa"),
        "num_canchas": origen.get("num_canchas"),
        "indirectos": origen.get("indirectos"),
        "componentes": _componentes_seguros(componentes),
    }


def validar_datos(datos, texto=None):
    errores = []
    numeros = {}
    campos = (
        ("largo", "el largo", True),
        ("ancho", "el ancho", True),
        ("altura", "la altura", True),
        ("espesor_losa", "el espesor de la losa", True),
        ("num_canchas", "la cantidad de canchas", False),
        ("indirectos", "el porcentaje de indirectos", True),
    )

    for campo, etiqueta, decimales in campos:
        valor = datos.get(campo)
        if valor is None or str(valor).strip() == "":
            errores.append(f"El campo {etiqueta} es obligatorio.")
            continue
        if str(valor).strip().startswith("-"):
            errores.append(f"{etiqueta.capitalize()} no puede ser negativo.")
            continue
        numero = _numero_seguro(valor, permitir_decimales=decimales)
        if numero is None:
            tipo = "un número entero" if not decimales else "un número"
            errores.append(f"{etiqueta.capitalize()} debe ser {tipo} positivo, sin letras, comas ni signos.")
            continue
        numeros[campo] = numero

    largo = numeros.get("largo")
    ancho = numeros.get("ancho")
    if largo is not None and ancho is not None:
        if largo <= 0 or ancho <= 0:
            errores.append("El largo y el ancho deben ser mayores a cero.")
        elif largo > LIMITE_LADO or ancho > LIMITE_LADO:
            errores.append("El largo y el ancho no pueden superar 200 metros.")

    altura = numeros.get("altura")
    if altura is not None and not 2.0 <= altura <= LIMITE_ALTURA:
        errores.append("La altura debe estar entre 2 y 30 metros.")

    espesor = numeros.get("espesor_losa")
    if espesor is not None and not 0.05 <= espesor <= 0.60:
        errores.append("El espesor de la losa debe estar entre 0,05 y 0,60 metros.")

    canchas = numeros.get("num_canchas")
    if canchas is not None and not 1 <= canchas <= LIMITE_CANCHAS:
        errores.append("La cantidad de canchas debe estar entre 1 y 12.")

    indirectos = numeros.get("indirectos")
    if indirectos is not None and not 0 <= indirectos <= 100:
        errores.append("El porcentaje de gastos indirectos debe estar entre 0 y 100%.")

    datos["componentes"] = _componentes_seguros(datos.get("componentes"))
    if not datos["componentes"]:
        errores.append("Debes seleccionar al menos un componente a estimar.")

    if texto is not None:
        datos["proyecto"] = _texto_seguro(texto.get("proyecto"), 150)
        datos["solicitante"] = _texto_seguro(texto.get("solicitante"), 120)
        datos["correo"] = _texto_seguro(texto.get("correo"), 180)
        if datos["correo"] and not correo_valido(datos["correo"]):
            errores.append("El correo debe ser válido y contener @ y un dominio (ej. nombre@empresa.ec).")

    return errores


@calc_bp.route("", methods=["GET", "POST"])
@calc_bp.route("/", methods=["GET", "POST"])
def calculadora():
    errores = []
    presupuesto = None
    datos_formulario = {
        "largo": 28.0,
        "ancho": 15.0,
        "altura": 8.0,
        "espesor_losa": 0.15,
        "num_canchas": 2,
        "indirectos": PORCENTAJE_INDIRECTOS_DEFECTO,
        "componentes": [comp["clave"] for comp in COMPONENTES],
    }
    proyecto = ""
    solicitante = current_user.nombre if current_user.is_authenticated else ""
    correo = current_user.correo if current_user.is_authenticated else ""
    guardado = False

    if request.method == "POST":
        datos = _parse_datos(request.form)
        datos_formulario = datos
        errores = validar_datos(datos, texto=request.form)
        proyecto = datos["proyecto"]
        solicitante = datos["solicitante"] or solicitante
        correo = datos["correo"] or correo

        if not errores:
            presupuesto = calcular_presupuesto(datos)
            # La estimación sigue disponible para visitantes; solo se registra
            # como solicitud del historial cuando pertenece a una cuenta.
            if current_user.is_authenticated:
                parametros = presupuesto["parametros"]
                cotizacion = Cotizacion(
                    proyecto=proyecto or "Proyecto sin nombre",
                    solicitante=solicitante or None,
                    correo=correo or None,
                    largo=parametros["largo"],
                    ancho=parametros["ancho"],
                    altura=parametros["altura"],
                    num_canchas=parametros["num_canchas"],
                    superficie=parametros["area"],
                    costo_directo=presupuesto["costo_directo"],
                    costo_total=presupuesto["costo_total"],
                    detalle_json=json.dumps(presupuesto["lineas"], ensure_ascii=False),
                    estado="Pendiente",
                    user_id=current_user.id,
                )
                db.session.add(cotizacion)
                db.session.commit()
                guardado = True

    return render_template(
        "calculadora.html",
        componentes=COMPONENTES,
        errores=errores,
        presupuesto=presupuesto,
        datos=datos_formulario,
        proyecto=proyecto,
        solicitante=solicitante,
        correo=correo,
        indirectos_defecto=PORCENTAJE_INDIRECTOS_DEFECTO,
        guardado=guardado,
    )


@calc_bp.post("/api/estimar")
def api_estimar():
    datos = _parse_datos(request.get_json(silent=True) or request.form or {})
    if isinstance(datos.get("componentes"), str):
        datos["componentes"] = [datos["componentes"]]
    errores = validar_datos(datos)
    if errores:
        return jsonify({"ok": False, "errores": errores}), 400
    return jsonify({"ok": True, "presupuesto": calcular_presupuesto(datos)})
