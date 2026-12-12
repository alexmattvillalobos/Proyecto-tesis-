# Herramientas de movilidad eléctrica y redes de distribución

Dos herramientas educativas e independientes, elaboradas con datos sintéticos para explorar cálculos relacionados con vehículos eléctricos y redes de distribución. Son prototipos iniciales; no contienen resultados de una tesis ni datos de una red real.

## Requisitos

Python 3.9 o posterior. No se requieren paquetes adicionales. En Windows, abra PowerShell en la carpeta descargada; si `python` no funciona, pruebe `py`.

## Proyecto 1: estimador de carga de vehículos eléctricos

Estima la energía entregada a la batería, la energía tomada de la red y el tiempo de carga, suponiendo potencia de entrada y eficiencia constantes.

```powershell
python carga_vehiculo/estimar.py --bateria 60 --inicio 20 --fin 80 --potencia 7.2 --eficiencia 0.9
```

Resultado: 36 kWh en batería, 40 kWh desde la red y aproximadamente 5,56 horas. No modela reducción de potencia al acercarse a la carga completa, límites de cargador o vehículo, temperatura ni otros cambios reales.

## Proyecto 2: revisión de tensiones en CSV

Lee un archivo CSV con las columnas `nodo,voltaje_pu` y resume tensiones mínimas, máximas y registros fuera de los límites configurados.

```powershell
python revision_tensiones/revisar.py revision_tensiones/ejemplo.csv
```

El ejemplo identifica la barra_2 con 0,946 pu por debajo del límite predeterminado de 0,95 pu. Se pueden definir límites con `--minimo` y `--maximo`. Los límites son parámetros ilustrativos y deben ajustarse al estudio y norma aplicables.

Para usar resultados de OpenDSS, prepare previamente un CSV con esas dos columnas y tensiones expresadas en por unidad. Esta herramienta no ejecuta OpenDSS ni interpreta automáticamente sus archivos de exportación.

## Colaboración

Las sugerencias y correcciones son bienvenidas mediante issues o pull requests. Compruebe siempre los resultados antes de utilizarlos en un estudio técnico.
