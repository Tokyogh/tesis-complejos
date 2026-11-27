const fs = require("fs");
const path = require("path");
const { JSDOM } = require("jsdom");

const BASE = "http://127.0.0.1:5000";
const JS = path.join(__dirname, "..", "..", "app", "static", "js") + path.sep;

const fallos = [];
function revisar(nombre, condicion, detalle = "") {
    console.log(`[${condicion ? "OK " : "FAIL"}] ${nombre} ${detalle}`);
    if (!condicion) fallos.push(nombre);
}

(async function () {
    const html = await (await fetch(BASE + "/contacto")).text();
    const dom = new JSDOM(html, {
        runScripts: "dangerously",
        pretendToBeVisual: true,
        url: BASE + "/contacto",
    });

    const { window } = dom;
    const errores = [];
    window.addEventListener("error", (e) => errores.push(e.message));
    window.eval(fs.readFileSync(JS + "contacto.js", "utf8"));

    const prefijo = window.document.getElementById("prefijo");
    const telefono = window.document.getElementById("telefono");
    revisar("selector de prefijo presente", !!prefijo && prefijo.options.length >= 10);
    revisar("telefono obligatorio", telefono.hasAttribute("required"));
    revisar("sin numero precargado", telefono.value === "", `-> ${telefono.value}`);
    revisar("placeholder sin prefijo", telefono.placeholder === "9 1234 5678", `-> ${telefono.placeholder}`);

    prefijo.value = "+56";
    prefijo.dispatchEvent(new window.Event("change", { bubbles: true }));
    revisar("placeholder sigue al pais", telefono.placeholder === "9 1234 5678", `-> ${telefono.placeholder}`);

    telefono.value = "-56 9 1234 5678";
    telefono.dispatchEvent(new window.Event("input", { bubbles: true }));
    revisar("signo menos marcado como invalido", telefono.checkValidity() === false, `-> ${telefono.validationMessage}`);

    telefono.value = "9 1234 5678";
    telefono.dispatchEvent(new window.Event("input", { bubbles: true }));
    revisar("numero local valido", telefono.checkValidity() === true, `-> ${telefono.validationMessage}`);

    revisar("sin errores de runtime", errores.length === 0, errores.join(" | "));

    console.log("");
    if (fallos.length) {
        console.log(`FALLOS (${fallos.length}): ${fallos.join(", ")}`);
        process.exit(1);
    }
    console.log("CONTACTO: PREFIJO Y TELEFONO VERIFICADOS EN DOM REAL");
})().catch((e) => {
    console.log("ERROR: " + e.message);
    process.exit(1);
});
