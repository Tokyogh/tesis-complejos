const BASE = "http://127.0.0.1:5000";

async function htmlCalculadora(datos) {
    const inicio = await fetch(BASE + "/calculadora");
    const htmlInicial = await inicio.text();
    const coincidencia = htmlInicial.match(/name="_csrf" value="([^"]*)"/);
    const token = coincidencia ? coincidencia[1] : "";
    const cookie = (inicio.headers.get("set-cookie") || "").split(";")[0];

    datos.set("_csrf", token);
    const respuesta = await fetch(BASE + "/calculadora", {
        method: "POST",
        headers: cookie ? { Cookie: cookie } : {},
        body: datos,
    });
    if (!respuesta.ok) {
        throw new Error(`POST /calculadora respondio ${respuesta.status}`);
    }
    return await respuesta.text();
}

module.exports = { htmlCalculadora };
