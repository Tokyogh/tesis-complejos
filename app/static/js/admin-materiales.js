(function () {
    const botonAbrir = document.getElementById("abrir-modal-material");
    const modal = document.getElementById("modal-nuevo-material");
    if (!botonAbrir || !modal) {
        return;
    }

    const fondo = modal.querySelector(".modal-material-fondo");
    const caja = modal.querySelector(".modal-material-caja");
    const botonCerrar = document.getElementById("cerrar-modal-material");
    const botonesCerrar = Array.prototype.slice.call(modal.querySelectorAll("[data-cerrar-modal-material]"));
    const formulario = document.getElementById("form-nuevo-material");
    const botonesEditar = Array.prototype.slice.call(document.querySelectorAll("[data-editar-material]"));
    const FOCABLES = 'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled])';
    const accionInicial = formulario ? formulario.action : "";

    const campos = {
        nombre: document.getElementById("nuevo-nombre"),
        clave: document.getElementById("nuevo-clave"),
        unidad: document.getElementById("nuevo-unidad"),
        categoria: document.getElementById("nuevo-categoria"),
        precio: document.getElementById("nuevo-precio"),
        merma: document.getElementById("nuevo-merma"),
        imagenUrl: document.getElementById("nuevo-imagen-url"),
        imagenArchivo: document.getElementById("nuevo-imagen-archivo"),
        licencia: document.getElementById("nuevo-licencia"),
        fuente: document.getElementById("nuevo-fuente"),
        descripcion: document.getElementById("nuevo-descripcion"),
    };

    const vista = {
        imagen: document.getElementById("nuevo-imagen-vista"),
        vacia: document.getElementById("nuevo-imagen-vacia"),
        codigo: document.getElementById("nuevo-codigo"),
        categoria: document.getElementById("nuevo-categoria-vista"),
        titulo: document.getElementById("modal-nuevo-material-titulo"),
        descripcion: document.getElementById("nuevo-descripcion-vista"),
        feedback: document.getElementById("material-feedback-texto"),
        enviar: document.getElementById("gestor-material-submit"),
    };

    let estaAbierto = false;
    let ultimoDisparador = null;
    let editando = false;
    let imagenInicial = "";
    let urlInicial = "";
    let imagenPrevia = "";
    let objetoImagen = null;

    function dato(valor, defecto) {
        return valor === undefined || valor === null || valor === "" ? defecto : valor;
    }

    function aplicarExclusividad() {
        const tieneArchivo = Boolean(campos.imagenArchivo && campos.imagenArchivo.files && campos.imagenArchivo.files.length);
        const tieneUrl = Boolean((campos.imagenUrl.value || "").trim());
        if (campos.imagenUrl) {
            campos.imagenUrl.disabled = tieneArchivo;
        }
        if (campos.imagenArchivo) {
            campos.imagenArchivo.disabled = tieneUrl;
        }
    }

    function actualizarVista() {
        if (campos.imagenUrl) {
            campos.imagenUrl.setCustomValidity("");
        }
        const url = (campos.imagenUrl.value || "").trim();
        const origen = url || imagenPrevia;
        if (origen) {
            vista.imagen.src = origen;
            vista.imagen.alt = campos.nombre.value || "Material del catálogo";
            vista.imagen.classList.remove("hidden");
            vista.vacia.classList.add("hidden");
        } else {
            vista.imagen.removeAttribute("src");
            vista.imagen.alt = "";
            vista.imagen.classList.add("hidden");
            vista.vacia.classList.remove("hidden");
        }
        vista.categoria.textContent = campos.categoria.value.trim() || "Categoría";
        vista.titulo.textContent = campos.nombre.value.trim() || (editando ? "Editar material" : "Nuevo material");
        vista.descripcion.textContent = campos.descripcion.value.trim() || "Completa la ficha técnica y el precio referencial del insumo.";
    }

    function llenar(datos) {
        editando = Boolean(datos.id);
        campos.nombre.value = dato(datos.nombre, "");
        campos.clave.value = dato(datos.clave, "");
        campos.unidad.value = dato(datos.unidad, campos.unidad.options[0] ? campos.unidad.options[0].value : "m2");
        campos.categoria.value = dato(datos.categoria, "");
        campos.precio.value = dato(datos.precio, "0");
        campos.merma.value = dato(datos.merma, "5");
        if (objetoImagen && typeof URL.revokeObjectURL === "function") {
            URL.revokeObjectURL(objetoImagen);
        }
        objetoImagen = null;
        imagenInicial = dato(datos.imagen, "");
        urlInicial = imagenInicial.indexOf("/static/uploads/") === 0 ? "" : imagenInicial;
        imagenPrevia = imagenInicial;
        campos.imagenUrl.value = urlInicial;
        if (campos.imagenArchivo) {
            campos.imagenArchivo.value = "";
        }
        aplicarExclusividad();
        campos.licencia.value = dato(datos.licencia, "");
        campos.fuente.value = dato(datos.fuente, "");
        campos.descripcion.value = dato(datos.descripcion, "");

        vista.codigo.textContent = editando ? "M" + String(datos.id).padStart(2, "0") : "Nuevo";
        vista.feedback.textContent = editando ? "Modo: editando ficha M" + String(datos.id).padStart(2, "0") : "Modo: nuevo material";
        vista.enviar.textContent = editando ? "Guardar cambios" : "Agregar al catálogo";
        if (formulario) {
            formulario.action = dato(datos.accion, accionInicial);
        }
        actualizarVista();
    }

    function abrir(datos, disparador) {
        estaAbierto = true;
        ultimoDisparador = disparador || botonAbrir;
        llenar(datos || {});
        modal.classList.remove("hidden");
        modal.setAttribute("aria-hidden", "false");
        document.body.classList.add("overflow-hidden");

        window.requestAnimationFrame(function () {
            if (fondo) {
                fondo.classList.replace("opacity-0", "opacity-100");
            }
            if (caja) {
                caja.classList.remove("opacity-0", "translate-y-6", "scale-95");
            }
        });

        if (campos.nombre) {
            campos.nombre.focus();
        }
    }

    function cerrar() {
        if (!estaAbierto) {
            return;
        }
        estaAbierto = false;
        if (fondo) {
            fondo.classList.replace("opacity-100", "opacity-0");
        }
        if (caja) {
            caja.classList.add("opacity-0", "translate-y-6", "scale-95");
        }
        modal.setAttribute("aria-hidden", "true");
        document.body.classList.remove("overflow-hidden");

        window.setTimeout(function () {
            if (!estaAbierto) {
                modal.classList.add("hidden");
            }
        }, 300);

        if (ultimoDisparador) {
            ultimoDisparador.focus();
        }
    }

    botonAbrir.addEventListener("click", function () {
        abrir({}, botonAbrir);
    });

    botonesEditar.forEach(function (boton) {
        boton.addEventListener("click", function () {
            abrir(boton.dataset, boton);
        });
    });

    if (botonCerrar) {
        botonCerrar.addEventListener("click", cerrar);
    }
    botonesCerrar.forEach(function (boton) {
        boton.addEventListener("click", cerrar);
    });

    Object.keys(campos).forEach(function (clave) {
        if (clave === "imagenArchivo") {
            return;
        }
        if (campos[clave]) {
            campos[clave].addEventListener("input", actualizarVista);
            if (campos[clave].tagName === "SELECT") {
                campos[clave].addEventListener("change", actualizarVista);
            }
        }
    });

    if (campos.imagenUrl) {
        campos.imagenUrl.addEventListener("input", function () {
            if (campos.imagenArchivo) {
                campos.imagenArchivo.value = "";
            }
            if (objetoImagen && typeof URL.revokeObjectURL === "function") {
                URL.revokeObjectURL(objetoImagen);
            }
            objetoImagen = null;
            imagenPrevia = "";
            aplicarExclusividad();
            actualizarVista();
        });
    }

    if (campos.imagenArchivo) {
        campos.imagenArchivo.addEventListener("change", function () {
            const archivo = campos.imagenArchivo.files && campos.imagenArchivo.files[0];
            if (archivo) {
                campos.imagenUrl.value = "";
                if (objetoImagen && typeof URL.revokeObjectURL === "function") {
                    URL.revokeObjectURL(objetoImagen);
                }
                objetoImagen = typeof URL.createObjectURL === "function" ? URL.createObjectURL(archivo) : "";
                imagenPrevia = objetoImagen;
            } else {
                campos.imagenUrl.value = urlInicial;
                imagenPrevia = imagenInicial;
            }
            aplicarExclusividad();
            actualizarVista();
        });
    }

    if (formulario) {
        formulario.addEventListener("submit", function (evento) {
            const url = (campos.imagenUrl.value || "").trim();
            const archivo = campos.imagenArchivo && campos.imagenArchivo.files && campos.imagenArchivo.files[0];
            if (url && archivo) {
                evento.preventDefault();
                campos.imagenUrl.setCustomValidity("Elige solo una opción: URL o archivo local.");
                campos.imagenUrl.reportValidity();
                return;
            }
            if (url && !/^https?:\/\//i.test(url)) {
                evento.preventDefault();
                campos.imagenUrl.setCustomValidity("La imagen debe empezar con http:// o https://.");
                campos.imagenUrl.reportValidity();
                return;
            }
            campos.imagenUrl.setCustomValidity("");
        });
    }

    document.addEventListener("keydown", function (evento) {
        if (!estaAbierto) {
            return;
        }
        if (evento.key === "Escape") {
            evento.preventDefault();
            cerrar();
            return;
        }
        if (evento.key !== "Tab" || !caja) {
            return;
        }

        const focables = Array.prototype.filter.call(caja.querySelectorAll(FOCABLES), function (elemento) {
            return elemento.offsetParent !== null;
        });
        if (!focables.length) {
            return;
        }

        const primero = focables[0];
        const ultimo = focables[focables.length - 1];
        if (evento.shiftKey && document.activeElement === primero) {
            evento.preventDefault();
            ultimo.focus();
        } else if (!evento.shiftKey && document.activeElement === ultimo) {
            evento.preventDefault();
            primero.focus();
        }
    });
})();
