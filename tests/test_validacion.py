import io
from datetime import date

from util import componentes_de_prueba, crear_app_de_pruebas

from app.models import Cita, Cotizacion, Material, User

app = crear_app_de_pruebas("validacion")
cliente = app.test_client()

fallos = []


def revisar(nombre, condicion, detalle=""):
    print(f"[{'OK ' if condicion else 'FAIL'}] {nombre} {detalle}")
    if not condicion:
        fallos.append(nombre)


def texto(respuesta):
    return respuesta.get_data(as_text=True)


def enviar_calculadora(**cambios):
    datos = componentes_de_prueba(app)
    datos.update(cambios)
    return cliente.post("/calculadora", data=datos)


print("=== 1. RUTAS Y FORMULARIO DE LA CALCULADORA ===")
for ruta in ("/calculadora", "/calculadora/"):
    respuesta = cliente.get(ruta)
    revisar(f"GET {ruta} sin 404", respuesta.status_code == 200, f"-> {respuesta.status_code}")

html = texto(cliente.get("/calculadora"))
revisar("token CSRF presente en la calculadora", 'name="_csrf"' in html)
for campo in ("largo", "ancho", "altura", "num_canchas", "espesor_losa", "indirectos"):
    revisar(f"campo {campo} obligatorio en el formulario", f'id="{campo}"' in html and "required" in html)

print()
print("=== 2. VALIDACION DE CAMPOS VACIOS Y NUMERICOS ===")
respuesta = enviar_calculadora(largo="", ancho="", altura="", espesor_losa="", num_canchas="", indirectos="")
html = texto(respuesta)
revisar("campos vacios rechazados", "obligatorio" in html and "Total estimado" not in html)

for valor in ("abc", "-5", "1e3", "12,5", "28m", "+"):
    html = texto(enviar_calculadora(largo=valor))
    revisar(f"largo invalido '{valor}' rechazado", "Total estimado" not in html)

html = texto(enviar_calculadora(largo="-5"))
revisar("mensaje de valor negativo", "no puede ser negativo" in html)

html = texto(enviar_calculadora(num_canchas="2.5"))
revisar("numero entero exigido en canchas", "número entero" in html and "Total estimado" not in html)

html = texto(enviar_calculadora(largo="900"))
revisar("rango maximo de largo", "no pueden superar 200 metros" in html)

html = texto(enviar_calculadora(componentes=[]))
revisar("componentes obligatorios", "al menos un componente" in html)

print()
print("=== 3. VALIDACION DE CORREO ===")
for correo in ("sin-arroba", "ana@", "@ejemplo.ec", "ana@ejemplo", "ana@ejemplo.c"):
    html = texto(enviar_calculadora(correo=correo))
    revisar(f"correo invalido '{correo}' rechazado", "correo debe ser válido" in html and "Total estimado" not in html)

respuesta = enviar_calculadora(correo="ana@ejemplo.ec", proyecto="<script>alert(1)</script> Cancha", solicitante="  Ana   Pérez  ")
html = texto(respuesta)
revisar("correo valido calcula", "Total estimado" in html)
revisar("html del proyecto no se refleja", "<script>alert(1)</script>" not in html and "alert(1) Cancha" in html)

print()
print("=== 4. API DE ESTIMACION ===")
respuesta = cliente.post("/calculadora/api/estimar", json={})
revisar("API rechaza JSON vacio", respuesta.status_code == 400 and "obligatorio" in str(respuesta.get_json()))

respuesta = cliente.post("/calculadora/api/estimar", json={
    "largo": "-3", "ancho": 15, "altura": 8, "espesor_losa": 0.15,
    "num_canchas": 2, "indirectos": 18, "componentes": ["hormigon_premezclado"],
})
revisar("API rechaza negativos", respuesta.status_code == 400 and "negativo" in str(respuesta.get_json()))

respuesta = cliente.post("/calculadora/api/estimar", json={
    "largo": "28", "ancho": "15", "altura": "8", "espesor_losa": "0.15",
    "num_canchas": "2", "indirectos": "18", "componentes": "hormigon_premezclado",
})
revisar("API acepta datos numericos en texto", respuesta.status_code == 200 and respuesta.get_json()["ok"])

print()
print("=== 5. CREDENCIALES DE PRUEBA Y ROLES ===")
html = texto(cliente.get("/login"))
revisar(
    "credenciales visibles en login",
    "Credenciales de prueba" in html and "admin@demo.ec" in html and "usuario@demo.ec" in html,
)
revisar("roles visibles en login", "administrador" in html.lower() and "usuario" in html.lower())

resultado = app.test_cli_runner().invoke(args=["crear-usuarios-prueba"])
revisar("CLI crea usuarios de prueba", resultado.exit_code == 0, f"-> {resultado.output.strip()}")
with app.app_context():
    revisar("dos usuarios de prueba", User.query.count() == 2, f"-> {User.query.count()}")
    revisar("un administrador y un usuario", sorted(u.rol for u in User.query.all()) == ["admin", "usuario"])


def entrar(correo, clave):
    nuevo_cliente = app.test_client()
    respuesta = nuevo_cliente.post("/login", data={"correo": correo, "clave": clave}, follow_redirects=True)
    revisar(f"login con {correo}", respuesta.status_code == 200 and "¡Hola de nuevo" in texto(respuesta))
    return nuevo_cliente


admin_cliente = entrar("admin@demo.ec", "AdminDemo2026")
usuario_cliente = entrar("usuario@demo.ec", "UsuarioDemo2026")

html = texto(admin_cliente.get("/admin/materiales"))
revisar("modal de alta de material", 'id="modal-nuevo-material"' in html)
revisar("boton para abrir modal", 'id="abrir-modal-material"' in html)
revisar("formulario del modal apunta a la ruta", 'action="/admin/materiales"' in html)

respuesta = admin_cliente.post("/admin/materiales", data={
    "nombre": "Cinta demarcación prueba",
    "clave": "cinta_demarcacion_prueba",
    "unidad": "rollo",
    "categoria": "Pinturas",
    "precio": "45.50",
    "merma": "5",
    "descripcion": "Cinta para demarcación provisional.",
}, follow_redirects=True)
revisar("admin agrega material", "Material agregado al catálogo" in texto(respuesta))
with app.app_context():
    revisar("material persistido", Material.query.filter_by(clave="cinta_demarcacion_prueba").count() == 1)

html = texto(admin_cliente.get("/admin/materiales"))
revisar("modal con vista previa", 'id="nuevo-imagen-vista"' in html and 'id="nuevo-imagen-url"' in html)
revisar("edicion abre el mismo modal", "data-editar-material" in html and "/admin/materiales/1" in html)

respuesta = admin_cliente.post("/admin/materiales", data={
    "nombre": "Malla con fotografia de prueba",
    "clave": "malla_foto_prueba",
    "unidad": "m2",
    "categoria": "Pruebas",
    "precio": "12",
    "merma": "5",
    "descripcion": "Malla con imagen para verificar el catalogo publico.",
    "imagen_url": "https://example.com/malla.jpg",
    "licencia": "CC0",
    "fuente": "Prueba",
}, follow_redirects=True)
revisar("admin agrega material con foto", "Material agregado al catálogo" in texto(respuesta))
html = texto(cliente.get("/materiales"))
revisar("foto visible en catalogo publico", "https://example.com/malla.jpg" in html and "CC0" in html)
with app.app_context():
    material_foto = Material.query.filter_by(clave="malla_foto_prueba").first()
    revisar("imagen persistida", material_foto is not None and material_foto.imagen_url == "https://example.com/malla.jpg")

archivo_png = io.BytesIO(b"\x89PNG\r\n\x1a\n" + b"0" * 32)
respuesta = admin_cliente.post("/admin/materiales", data={
    "nombre": "Malla con foto local de prueba",
    "clave": "foto_local_prueba",
    "unidad": "m2",
    "categoria": "Pruebas",
    "precio": "14",
    "merma": "5",
    "descripcion": "Foto subida desde el computador.",
    "imagen_archivo": (archivo_png, "foto_local.png"),
    "licencia": "Uso propio",
    "fuente": "Prueba local",
}, content_type="multipart/form-data", follow_redirects=True)
revisar("admin sube foto local", "Material agregado al catálogo" in texto(respuesta))
with app.app_context():
    material_local = Material.query.filter_by(clave="foto_local_prueba").first()
    ruta_local = material_local.imagen_url if material_local else ""
    revisar("foto local persistida", ruta_local.startswith("/static/uploads/"), f"-> {ruta_local}")
revisar("foto local servida", bool(ruta_local) and cliente.get(ruta_local).status_code == 200)

archivo_doble = io.BytesIO(b"\x89PNG\r\n\x1a\n" + b"1" * 32)
respuesta = admin_cliente.post("/admin/materiales", data={
    "nombre": "Material con dos imagenes",
    "clave": "foto_doble_prueba",
    "unidad": "m2",
    "categoria": "Pruebas",
    "precio": "10",
    "merma": "5",
    "descripcion": "No debe guardarse.",
    "imagen_url": "https://example.com/doble.jpg",
    "imagen_archivo": (archivo_doble, "doble.png"),
    "licencia": "CC0",
    "fuente": "Prueba",
}, content_type="multipart/form-data", follow_redirects=True)
revisar("url y archivo local no se combinan", "elige solo una opción" in texto(respuesta))
with app.app_context():
    revisar("material dual no persistido", Material.query.filter_by(clave="foto_doble_prueba").first() is None)

print()
print("=== 6. CITAS SOLO CON ROL USUARIO ===")
cita = {
    "nombre": "Ana Pérez",
    "correo": "ana@ejemplo.ec",
    "telefono": "+593 9 1234 5678",
    "fecha": date.today().isoformat(),
    "tipo": "Visita a obra",
    "mensaje": "Necesitamos revisar un polideportivo de 900 m2 en Quito.",
}
respuesta = cliente.post("/contacto", data=cita)
revisar("visitante no puede agendar", respuesta.status_code == 302 and "/login" in respuesta.headers["Location"])

respuesta = usuario_cliente.post("/contacto", data=cita, follow_redirects=True)
revisar("usuario agendas cita", "Registramos tu solicitud" in texto(respuesta))

respuesta = admin_cliente.post("/contacto", data=cita)
revisar("admin no agenda cita con rol usuario", respuesta.status_code == 302 and "/login" in respuesta.headers["Location"])

with app.app_context():
    revisar("solo una cita registrada", Cita.query.count() == 1, f"-> {Cita.query.count()}")

telefono_negativo = dict(cita)
telefono_negativo["telefono"] = "-593 9 1234 5678"
respuesta = usuario_cliente.post("/contacto", data=telefono_negativo, follow_redirects=True)
revisar("telefono negativo rechazado", "signos menos" in texto(respuesta))

telefono_corto = dict(cita)
telefono_corto["telefono"] = "12345"
telefono_corto["prefijo"] = "+593"
respuesta = usuario_cliente.post("/contacto", data=telefono_corto, follow_redirects=True)
revisar("telefono incompleto rechazado", "9 dígitos" in texto(respuesta))

correo_invalido = dict(cita)
correo_invalido["correo"] = "ana..perez@ejemplo.ec"
respuesta = usuario_cliente.post("/contacto", data=correo_invalido, follow_redirects=True)
revisar("correo con puntos dobles rechazado", "correo electrónico real" in texto(respuesta))

con_prefijo = dict(cita)
con_prefijo["prefijo"] = "+593"
con_prefijo["telefono"] = "9 1234 5678"
respuesta = usuario_cliente.post("/contacto", data=con_prefijo, follow_redirects=True)
revisar("telefono con prefijo aceptado", "Registramos tu solicitud" in texto(respuesta))
with app.app_context():
    ultima = Cita.query.order_by(Cita.id.desc()).first()
    revisar("telefono normalizado", ultima.telefono == "+593 9 1234 5678", f"-> {ultima.telefono}")

print()
print("=== 7. SANITIZACION AL GUARDAR COTIZACION ===")
respuesta = usuario_cliente.post("/calculadora", data={
    "proyecto": "<img src=x onerror=alert(1)> Cancha Norte",
    "solicitante": "  Ana   Pérez  ",
    "correo": "ana@ejemplo.ec",
    "largo": "28", "ancho": "15", "altura": "8",
    "espesor_losa": "0.15", "num_canchas": "2", "indirectos": "18",
    "componentes": ["hormigon_premezclado"],
}, follow_redirects=True)
revisar("cotizacion de usuario calculada", "Total estimado" in texto(respuesta))
with app.app_context():
    cotizacion = Cotizacion.query.order_by(Cotizacion.id.desc()).first()
    revisar("cotizacion guardada", cotizacion is not None and cotizacion.user_id is not None)
    revisar("proyecto sin etiquetas", "<" not in cotizacion.proyecto and ">" not in cotizacion.proyecto)
    revisar("espacios normalizados", cotizacion.solicitante == "Ana Pérez", f"-> {cotizacion.solicitante!r}")

print()
if fallos:
    print(f"PRUEBAS FALLIDAS ({len(fallos)}): {fallos}")
    raise SystemExit(1)
print("VALIDACION Y FLUJOS VERIFICADOS")
