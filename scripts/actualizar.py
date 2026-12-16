"""Actualiza datos, graficos, mapa e informe. Uso (desde la raiz del proyecto): python scripts/actualizar.py"""
import shutil, subprocess, sys, pathlib

PY = sys.executable
def paso(nombre, script):
    print(f"\n>> {nombre}", flush=True)
    try:
        r = subprocess.run([PY, "-X", "utf8", "-u", script], timeout=900)
    except subprocess.TimeoutExpired:
        raise SystemExit(f"El paso '{nombre}' tardó más de 15 minutos y se canceló. No se publicó nada nuevo.")
    if r.returncode != 0:
        raise SystemExit(f"Falló el paso '{nombre}'. No se publicó nada nuevo.")

paso("Niveles de la DMH", "scripts/actualizar_datos.py")
paso("Estaciones y umbrales (SIAGUAPY)", "scripts/siaguapy_estaciones.py")
paso("Gráficos", "scripts/figuras.py")
paso("Mapa", "scripts/build_mapa.py")
paso("Informe", "scripts/build_informe.py")
pathlib.Path("docs").mkdir(exist_ok=True)
shutil.copy("out/informe_crecida_concepcion.html", "docs/index.html")
print("\nListo: docs/index.html actualizado.")
