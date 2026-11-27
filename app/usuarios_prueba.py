from . import db
from .models import User

USUARIOS_PRUEBA = (
    {
        "nombre": "Administrador Demo",
        "correo": "admin@demo.ec",
        "clave": "AdminDemo2026",
        "rol": "admin",
        "organizacion": "PolideportivoPro",
        "telefono": "+593 2 000 0000",
        "detalle": "Rol administrador: gestiona materiales, usuarios y solicitudes.",
    },
    {
        "nombre": "Usuario Demo",
        "correo": "usuario@demo.ec",
        "clave": "UsuarioDemo2026",
        "rol": "usuario",
        "organizacion": "Municipio Demo",
        "telefono": "+593 9 8000 0000",
        "detalle": "Rol usuario: agenda citas y consulta su historial.",
    },
)


def asegurar_usuarios_prueba():
    for datos in USUARIOS_PRUEBA:
        usuario = User.query.filter_by(correo=datos["correo"]).first()
        if usuario is None:
            usuario = User(
                nombre=datos["nombre"],
                correo=datos["correo"],
                rol=datos["rol"],
                organizacion=datos["organizacion"],
                telefono=datos["telefono"],
            )
            db.session.add(usuario)
        else:
            usuario.nombre = datos["nombre"]
            usuario.rol = datos["rol"]
            usuario.activo = True
            usuario.organizacion = datos["organizacion"]
            usuario.telefono = datos["telefono"]
        usuario.set_password(datos["clave"])
    db.session.commit()
    return len(USUARIOS_PRUEBA)
