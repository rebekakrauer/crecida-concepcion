"""Actualiza datos, graficos, mapa e informe. Uso (desde la raiz del proyecto): python scripts/actualizar.py"""
import shutil, subprocess, sys, time, pathlib

PY = sys.executable
def paso(nombre, script, intentos=1, espera=180, obligatorio=True):
    """Ejecuta un paso. Los que dependen de servidores externos (DMH, SIAGUAPY) se reintentan si fallan:
    hasta `intentos` veces, con `espera` segundos entre cada una (un corte corto del servidor no deja el informe sin actualizar)."""
    for i in range(1, intentos + 1):
        print(f"\n>> {nombre}" + (f" (intento {i} de {intentos})" if intentos > 1 else ""), flush=True)
        try:
            r = subprocess.run([PY, "-X", "utf8", "-u", script], timeout=900)
            ok = r.returncode == 0
            motivo = f"Falló el paso '{nombre}'."
        except subprocess.TimeoutExpired:
            ok = False
            motivo = f"El paso '{nombre}' tardó más de 15 minutos y se canceló."
        if ok: return
        if i < intentos:
            print(f"{motivo} Se reintenta en {espera // 60} minutos.", flush=True)
            time.sleep(espera)
        elif not obligatorio:
            print(f"{motivo} Se sigue con los datos anteriores de este paso.", flush=True); return
        else:
            raise SystemExit(f"{motivo} No se publicó nada nuevo." + (f" (tras {intentos} intentos)" if intentos > 1 else ""))

paso("Niveles de la DMH", "scripts/actualizar_datos.py", intentos=3, espera=180)
paso("Datos de la Prefectura Naval (solo dias sin dato de la DMH)", "scripts/aplicar_manual.py", obligatorio=False)
# Coordenadas y umbrales casi no cambian: si SIAGUAPY no responde se usa la copia anterior (los niveles vienen de la DMH).
paso("Estaciones y umbrales (SIAGUAPY)", "scripts/siaguapy_estaciones.py", intentos=3, espera=120, obligatorio=False)
paso("Lluvia (NOAA CPC y ERA5)", "scripts/actualizar_lluvia.py", intentos=3, espera=120, obligatorio=False)
paso("Pronóstico de lluvia (modelos numéricos)", "scripts/actualizar_pronostico_lluvia.py", intentos=3, espera=120, obligatorio=False)
paso("Influencia del Paraná (SIAGUAPY)", "scripts/actualizar_parana.py", intentos=3, espera=120, obligatorio=False)
paso("Gráficos", "scripts/figuras.py")
paso("Mapa", "scripts/build_mapa.py")
paso("Informe", "scripts/build_informe.py")
pathlib.Path("docs").mkdir(exist_ok=True)
shutil.copy("out/informe_crecida_concepcion.html", "docs/index.html")
print("\nListo: docs/index.html actualizado.")
