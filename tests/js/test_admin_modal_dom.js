const fs = require("fs");
const path = require("path");
const { JSDOM } = require("jsdom");

const JS = path.join(__dirname, "..", "..", "app", "static", "js", "admin-materiales.js");
const HTML = `<!doctype html><html><body>
<button id="abrir-modal-material"></button>
<div id="modal-nuevo-material" class="hidden">
  <div class="modal-material-fondo opacity-0"></div>
  <div class="modal-material-caja opacity-0 translate-y-6 scale-95">
    <button id="cerrar-modal-material"></button>
    <form id="form-nuevo-material" action="/admin/materiales">
      <input id="nuevo-nombre">
      <input id="nuevo-clave">
      <select id="nuevo-unidad"><option value="m2"></option></select>
      <input id="nuevo-categoria">
      <input id="nuevo-precio">
      <input id="nuevo-merma">
      <input id="nuevo-imagen-url" type="url">
      <input id="nuevo-imagen-archivo" type="file" accept="image/png,image/jpeg,image/webp,image/gif">
      <input id="nuevo-licencia">
      <input id="nuevo-fuente">
      <textarea id="nuevo-descripcion"></textarea>
      <img id="nuevo-imagen-vista" class="hidden">
      <span id="nuevo-imagen-vacia"></span>
      <span id="nuevo-codigo"></span>
      <span id="nuevo-categoria-vista"></span>
      <span id="modal-nuevo-material-titulo"></span>
      <span id="nuevo-descripcion-vista"></span>
      <span id="material-feedback-texto"></span>
      <button id="gestor-material-submit"></button>
    </form>
  </div>
</div>
</body></html>`;

const fallos = [];
function revisar(nombre, condicion, detalle = "") {
    console.log(`[${condicion ? "OK " : "FAIL"}] ${nombre} ${detalle}`);
    if (!condicion) fallos.push(nombre);
}

const dom = new JSDOM(HTML, { runScripts: "outside-only", pretendToBeVisual: true });
const { window } = dom;
const errores = [];
window.addEventListener("error", (evento) => errores.push(evento.message));

try {
    window.eval(fs.readFileSync(JS, "utf8"));
} catch (error) {
    revisar("carga de admin-materiales.js", false, error.message);
}

const url = window.document.getElementById("nuevo-imagen-url");
const archivo = window.document.getElementById("nuevo-imagen-archivo");
let nombreArchivo = "";
Object.defineProperty(archivo, "value", {
    get() {
        return nombreArchivo;
    },
    set(valor) {
        nombreArchivo = valor || "";
    },
    configurable: true,
});
Object.defineProperty(archivo, "files", {
    get() {
        return nombreArchivo ? [{ name: nombreArchivo }] : [];
    },
    configurable: true,
});

revisar("campo de foto local disponible", !!archivo);
revisar("acepta formatos de imagen", (archivo.getAttribute("accept") || "").includes("image/png"));

archivo.value = "foto.png";
archivo.dispatchEvent(new window.Event("change", { bubbles: true }));
revisar("archivo local desactiva la URL", url.disabled && !archivo.disabled, `url.disabled=${url.disabled}`);
revisar("archivo local limpia la URL", url.value === "", `-> ${url.value}`);

url.value = "https://example.com/foto.jpg";
url.dispatchEvent(new window.Event("input", { bubbles: true }));
revisar("URL desactiva el archivo local", !url.disabled && archivo.disabled, `archivo.disabled=${archivo.disabled}`);
revisar("URL limpia el archivo local", archivo.value === "", `-> ${archivo.value}`);

url.value = "foto-relativa.jpg";
url.dispatchEvent(new window.Event("input", { bubbles: true }));
url.dispatchEvent(new window.Event("input", { bubbles: true }));
const formulario = window.document.getElementById("form-nuevo-material");
const evento = new window.Event("submit", { bubbles: true, cancelable: true });
formulario.dispatchEvent(evento);
revisar("URL relativa marcada como invalida", url.validationMessage.includes("http://"), `-> ${url.validationMessage}`);
revisar("envio cancelado con URL invalida", evento.defaultPrevented);

revisar("sin errores de runtime", errores.length === 0, errores.join(" | "));

console.log("");
if (fallos.length) {
    console.log(`FALLOS (${fallos.length}): ${fallos.join(", ")}`);
    process.exit(1);
}
console.log("ADMIN MODAL: OPCIONES DE IMAGEN EXCLUYENTES");
