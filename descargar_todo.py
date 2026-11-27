import argparse
import shutil
import subprocess
import sys

from iniciar import ROOT, preparar_entorno, python_del_entorno


def ejecutar(comando, descripcion):
    print(f"\n{descripcion}...", flush=True)
    resultado = subprocess.run(comando, cwd=ROOT)
    if resultado.returncode:
        raise RuntimeError(f"{descripcion} terminó con código {resultado.returncode}")


def preparar_dependencias_js():
    paquete = ROOT / "package.json"
    if not paquete.exists():
        print("\nNo hay package.json; se omiten dependencias de navegador.")
        return
    if not shutil.which("npm"):
        print("\nnpm no está disponible; instala Node.js para ejecutar las pruebas DOM.")
        return
    ejecutar(["npm", "install"], "Instalando dependencias de pruebas DOM")


def preparar_base_de_datos(interprete):
    codigo = "from app import create_app; create_app(); print('Base SQLite y datos semilla listos.')"
    ejecutar([str(interprete), "-c", codigo], "Preparando base de datos")


def main():
    analizador = argparse.ArgumentParser(
        description="Descarga e instala todo lo necesario para ejecutar PolideportivoPro en una PC nueva."
    )
    analizador.add_argument(
        "--sin-npm",
        action="store_true",
        help="omite la instalación de dependencias de pruebas DOM",
    )
    args = analizador.parse_args()

    try:
        interprete = preparar_entorno()
        if not args.sin_npm:
            preparar_dependencias_js()
        preparar_base_de_datos(interprete)
    except (OSError, subprocess.CalledProcessError, RuntimeError) as error:
        print(f"No se pudo completar la descarga: {error}", file=sys.stderr)
        print("Comprueba tu conexión a internet y vuelve a intentarlo.", file=sys.stderr)
        return 1

    print("\nDescarga completada.")
    print(f"Intérprete listo: {python_del_entorno()}")
    print("Para iniciar el programa ejecuta: py iniciar.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
