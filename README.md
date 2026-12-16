# Crecida del río Paraguay en Concepción

Informe web con el nivel del río, el mapa de estaciones y la zona inundada. Se actualiza solo una vez al día.

- **Informe:** `docs/index.html` (se publica con GitHub Pages desde la carpeta `docs`).
- **Actualización diaria:** `.github/workflows/actualizar.yml` baja los niveles nuevos de la DMH y SIAGUAPY, rehace los gráficos y el mapa, recalcula las cifras clave y la estimación, y guarda el informe nuevo. También se puede lanzar a mano desde la pestaña *Actions*.
- **Si falla un paso**, no se publica nada nuevo y el informe anterior se mantiene.
- **Qué se actualiza solo:** tarjetas de datos, ranking de máximos, estado por umbrales, gráficos, mapa de estaciones y tabla de estimación. Los párrafos de análisis son texto fijo (escritos el 16-dic-2026).
- **Uso local:** `pip install -r requirements.txt` y luego `python scripts/actualizar.py` (o `actualizar.bat` en Windows).

Datos: DMH-DINAC (niveles), MADES/SIAGUAPY (umbrales), NOAA CPC y ERA5 (lluvia), SGB/ANA (Brasil), Sentinel-1 (zona inundada), OpenStreetMap. Elaboración propia, no es un informe oficial.
