(function () {
    "use strict";

    const prefijo = document.getElementById("prefijo");
    const telefono = document.getElementById("telefono");
    if (!prefijo || !telefono) {
        return;
    }

    function opcion() {
        return prefijo.selectedOptions[0] || null;
    }

    function actualizarPlaceholder() {
        const seleccion = opcion();
        const codigo = prefijo.value || "+593";
        const ejemplo = (seleccion && seleccion.dataset.ejemplo) || "9 1234 5678";
        telefono.placeholder = codigo + " " + ejemplo;
        validar();
    }

    function validar() {
        telefono.setCustomValidity("");
        const valor = telefono.value.trim();
        if (valor.includes("-")) {
            telefono.setCustomValidity("El teléfono no puede contener signos menos.");
            return;
        }
        if (!valor) {
            return;
        }
        const seleccion = opcion();
        const digitos = valor.replace(/\D/g, "");
        const esperados = Number((seleccion && seleccion.dataset.digitos) || 9);
        if (digitos.length !== esperados) {
            telefono.setCustomValidity("El número debe tener " + esperados + " dígitos.");
            return;
        }
        const inicios = ((seleccion && seleccion.dataset.inicios) || "").split(",").filter(Boolean);
        if (inicios.length && inicios.indexOf(digitos[0]) === -1) {
            telefono.setCustomValidity("El número debe empezar con " + inicios.join(", ") + ".");
        }
    }

    prefijo.addEventListener("change", actualizarPlaceholder);
    telefono.addEventListener("input", validar);
    actualizarPlaceholder();
})();
