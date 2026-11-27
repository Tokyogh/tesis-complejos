import re
from urllib.parse import urlparse

CORREO_LOCAL_RE = re.compile(r"^[A-Za-z0-9_%+-]+(?:\.[A-Za-z0-9_%+-]+)*$")
CORREO_TLD_RE = re.compile(r"^[A-Za-z]{2,63}$")
CORREO_ETIQUETA_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?$")
TELEFONO_CARACTERES_RE = re.compile(r"^[0-9\s()]+$")
TELEFONO_INTERNACIONAL_RE = re.compile(r"^\+[0-9\s()]+$")

PAISES_TELEFONO = [
    {"codigo": "+593", "pais": "Ecuador", "digitos": 9, "ejemplo": "9 1234 5678", "inicios": ("9", "2")},
    {"codigo": "+56", "pais": "Chile", "digitos": 9, "ejemplo": "9 1234 5678", "inicios": ("9", "2")},
    {"codigo": "+57", "pais": "Colombia", "digitos": 10, "ejemplo": "300 123 4567", "inicios": ("3",)},
    {"codigo": "+51", "pais": "Perú", "digitos": 9, "ejemplo": "987 654 321", "inicios": ("9",)},
    {"codigo": "+54", "pais": "Argentina", "digitos": 10, "ejemplo": "911 2345 6789", "inicios": ("9", "1")},
    {"codigo": "+591", "pais": "Bolivia", "digitos": 8, "ejemplo": "7123 4567", "inicios": ("6", "7")},
    {"codigo": "+55", "pais": "Brasil", "digitos": 11, "ejemplo": "11 91234 5678", "inicios": ("1",)},
    {"codigo": "+52", "pais": "México", "digitos": 10, "ejemplo": "55 1234 5678", "inicios": ("5", "6", "7", "8", "9")},
    {"codigo": "+34", "pais": "España", "digitos": 9, "ejemplo": "612 345 678", "inicios": ("6", "7", "8", "9")},
    {"codigo": "+1", "pais": "Estados Unidos y Canadá", "digitos": 10, "ejemplo": "202 555 0143", "inicios": ("2", "3", "4", "5", "6", "7", "8", "9")},
]

PAISES_POR_CODIGO = {pais["codigo"]: pais for pais in PAISES_TELEFONO}
PAISES_ORDENADOS = sorted(PAISES_TELEFONO, key=lambda pais: len(pais["codigo"]), reverse=True)


def correo_valido(valor):
    if not isinstance(valor, str):
        return False
    correo = valor.strip()
    if not correo or len(correo) > 254 or correo.count("@") != 1:
        return False
    local, dominio = correo.rsplit("@", 1)
    if not local or len(local) > 64 or not CORREO_LOCAL_RE.fullmatch(local):
        return False
    etiquetas = dominio.split(".")
    if len(etiquetas) < 2 or not CORREO_TLD_RE.fullmatch(etiquetas[-1]):
        return False
    return all(CORREO_ETIQUETA_RE.fullmatch(etiqueta) for etiqueta in etiquetas)


def url_http_valida(valor):
    if not valor:
        return True
    if any(caracter.isspace() for caracter in valor):
        return False
    parsed = urlparse(valor)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def pais_telefono(codigo):
    return PAISES_POR_CODIGO.get((codigo or "").strip())


def _formatear(digitos, ejemplo):
    resultado = []
    indice = 0
    for caracter in ejemplo:
        if caracter.isdigit():
            resultado.append(digitos[indice])
            indice += 1
        else:
            resultado.append(caracter)
    return "".join(resultado)


def _validar_digitos(digitos, pais):
    if len(digitos) != pais["digitos"]:
        return f"El número de {pais['pais']} debe tener {pais['digitos']} dígitos (ej. {pais['ejemplo']})."
    inicios = pais.get("inicios")
    if inicios and digitos[0] not in inicios:
        return f"El número de {pais['pais']} debe empezar con {', '.join(inicios)}."
    return None


def normalizar_telefono(valor, prefijo=""):
    telefono = (valor or "").strip()
    prefijo = (prefijo or "").strip()

    if not telefono:
        return "", "El teléfono es obligatorio."
    if (
        "-" in telefono
        or "+" in telefono[1:]
        or not (TELEFONO_CARACTERES_RE.fullmatch(telefono) or TELEFONO_INTERNACIONAL_RE.fullmatch(telefono))
    ):
        return "", "El teléfono solo puede contener números, espacios y paréntesis; no se permiten signos menos."

    if telefono.startswith("+"):
        pais = next((opcion for opcion in PAISES_ORDENADOS if telefono.startswith(opcion["codigo"])), None)
        if pais is None:
            return "", "El prefijo internacional no es reconocido. Selecciona el país desde la lista."
        resto = telefono[len(pais["codigo"]):].strip()
        if not TELEFONO_CARACTERES_RE.fullmatch(resto):
            return "", "El teléfono solo puede contener números, espacios y paréntesis."
    else:
        pais = pais_telefono(prefijo)
        if pais is None:
            return "", "Selecciona un prefijo de país válido."
        resto = telefono

    digitos = re.sub(r"\D", "", resto)
    error = _validar_digitos(digitos, pais)
    if error:
        return "", error
    return f"{pais['codigo']} {_formatear(digitos, pais['ejemplo'])}", None
