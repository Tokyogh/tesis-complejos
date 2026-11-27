# AGENTS.MD - Arquitectura y Roadmap de Desarrollo

## 1. Stack Tecnológico Fijo
* **Backend:** Python con **Flask**
* **Base de Datos:** **SQLite** (vía Flask-SQLAlchemy)
* **Frontend:** HTML5, Jinja2 Templates, **Tailwind CSS** (vía CDN para diseño profesional y limpio con paleta corporativa: tonos pizarra, azul institucional y acentos en verde esmeralda para construcción/sostenibilidad).
* **Validaciones:** módulo compartido `app/validacion.py` para correo, teléfono con prefijo internacional y URLs de imagen.
* **Entorno:** Visual Studio Code
* **Pruebas:** Python + DOM/JS con `jsdom`; ejecutor único en `tests/run_all.py`.

---

## 2. Arquitectura Modular (Estructura de Directorios)
Para evitar un `app.py` masivo, se divide la aplicación en Blueprints:

```
sistema_polideportivo/
│
├── run.py                       # Archivo de entrada principal (orquestador)
├── AGENTS.md                    # Arquitectura, roadmap y estado actual
├── README.md                    # Guía rápida y credenciales de prueba
├── requirements.txt             # Flask, Flask-SQLAlchemy, Flask-Login
├── instance/
│   └── database.db              # SQLite versionada con datos semilla
│
├── tests/
│   ├── run_all.py               # Ejecuta Python y, con --servidor, JS
│   ├── util.py
│   ├── test_calculadora.py
│   ├── test_validacion.py
│   ├── test_auth.py
│   ├── test_visual.py
│   ├── test_ecuador.py
│   ├── test_portada.py
│   ├── validar_proyecto.py
│   └── js/
│       ├── util.js              # Helper CSRF para peticiones DOM
│       ├── test_precios_dom.js
│       ├── test_csv_dom.js
│       ├── test_modal_dom.js
│       └── test_contacto_dom.js
│
└── app/
    ├── __init__.py              # create_app, configuración, CSRF, CLI y seed automático
    ├── models.py                # User, Material, Cotizacion, Cita
    ├── seed.py                  # Catálogo referencial de 12 materiales
    ├── migrations.py            # Columnas nuevas y backfill de imágenes
    ├── imagenes.py              # Fotos de portada y catálogo (Wikimedia/Unsplash)
    ├── validacion.py            # correo_valido, normalizar_telefono, url_http_valida
    ├── usuarios_prueba.py       # Cuentas demo idempotentes
    ├── security.py              # admin_required y destino_seguro
    ├── csrf.py                  # Token y before_request
    │
    ├── static/
    │   ├── css/
    │   └── js/
    │       ├── main.js
    │       ├── calculator.js    # Validación client-side de la calculadora
    │       ├── modal-material.js# Detalle del catálogo público
    │       ├── admin-materiales.js# Modal editable de alta/edición
    │       └── contacto.js      # Prefijo telefónico y validación local
    │
    ├── templates/
    │   ├── base.html            # Layout global, navbar, footer y Tailwind CDN
    │   ├── index.html           # Hero y portafolio
    │   ├── calculadora.html     # Cálculo de áreas y costos
    │   ├── materiales.html      # Catálogo público con modal de detalle
    │   ├── contacto.html        # Agenda con prefijo de país
    │   ├── admin_materiales.html# Gestor visual de materiales
    │   ├── login.html           # Incluye credenciales demo visibles
    │   └── ...
    │
    └── routes/
        ├── main_routes.py       # Inicio y catálogo público
        ├── calc_routes.py       # Calculadora y API de estimación
        ├── contact_routes.py    # Citas con login, rol usuario y teléfono validado
        ├── admin_routes.py      # Panel, roles y alta/edición de materiales
        ├── auth_routes.py       # Registro, login y logout
        └── panel_routes.py      # Historial del cliente
```

---

## 3. Roadmap de Desarrollo Autónomo

* **Fase 1: Configuración Base e Infraestructura**
* Entorno virtual, dependencias y `requirements.txt`.
* Fábrica `create_app` con Flask-SQLAlchemy y `instance/database.db` versionada.
* Modelos: `Material` (nombre, clave, unidad, categoría, precio, merma, descripción, **imagen_url, licencia, fuente**), `Cotizacion`, `Cita` y `User`.


* **Fase 2: Estructura Visual y Layout (`base.html`)**
* Tailwind CDN, navbar fija, diseño responsivo y paleta pizarra/azul/esmeralda/arcilla.
* Portafolio de proyectos en `index.html` con fotografías reales.


* **Fase 3: Módulo de Catálogo de Materiales**
* Seed idempotente de 12 insumos referenciales.
* Catálogo público filtrable por categoría con tarjetas, precios, mermas y foto.
* Imágenes centralizadas en `app/imagenes.py` y migración que rellena materiales antiguos.


* **Fase 4: Núcleo de Calculadora de Costos y Áreas**
* `calculadora.html` con dimensiones, componentes y edición de precios en pantalla.
* `calc_routes.py` calcula cantidades, mermas, indirectos y cotizaciones.
* Rutas `/calculadora` y `/calculadora/`; token CSRF visible en el formulario.
* Validación estricta: obligatorios, numéricos, sin negativos, rangos y correo válido.


* **Fase 5: Contacto, Roles y Agendamiento**
* `contacto.html` y `contact_routes.py` guardan citas en SQLite.
* Las citas requieren sesión con rol `usuario`; el administrador es redirigido al login.
* Teléfono obligatorio con selector de prefijo internacional (+593 por defecto, +56, +57, +51, +54, +591, +55, +52, +34, +1).
* Se normaliza el número a formato internacional, se rechazan signos menos y longitudes incorrectas.
* Correo validado con `@`, dominio, TLD y etiquetas sin puntos dobles.


* **Fase 6: Gestor Visual de Materiales (Admin)**
* `admin_materiales.html` usa el mismo patrón visual del modal público, pero con campos editables.
* Alta y edición comparten `#modal-nuevo-material`; cada tarjeta tiene `data-editar-material`.
* El formulario incluye vista previa de imagen, foto local o URL http(s) de forma excluyente, licencia y fuente.
* `_guardar_material` persiste `imagen_url`, `licencia` y `fuente`; el catálogo público prioriza esos valores sobre el mapa referencial.


* **Fase 7: Credenciales de Prueba y Verificación**
* Usuarios demo idempotentes visibles en `/login` y comando `flask --app run.py crear-usuarios-prueba`.
* Instalación en equipos nuevos con `python descargar_todo.py` y arranque con `python iniciar.py`.
* CSRF activo en ejecución normal; desactivado solo dentro de `app.testing`.
* Batería completa: `python tests/run_all.py --servidor` (7 suites Python y 5 suites DOM/JS).
* Entrega versionada con commit `actualizacion`.

---

## 4. Convenciones Vigentes
* No añadir comentarios innecesarios al código; los nombres de funciones y variables deben ser descriptivos.
* Los formularios POST siempre incluyen `{{ csrf_token() }}`.
* Las rutas de administración usan `@admin_required`; las citas usan rol `usuario`.
* Las imágenes externas se cargan con `loading="lazy"` y `referrerpolicy="no-referrer"`.
* Las credenciales demo son solo para desarrollo; eliminar u ocultar antes de producción.

### Credenciales de prueba
* Administrador: `admin@demo.ec` / `AdminDemo2026`
* Usuario: `usuario@demo.ec` / `UsuarioDemo2026`
* Cuenta administrativa adicional ya presente: `admin@polideportivos.ec`
