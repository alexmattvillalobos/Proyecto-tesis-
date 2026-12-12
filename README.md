# Herramientas de movilidad eléctrica y redes de distribución

Tres herramientas educativas para explorar vehículos eléctricos y redes de distribución. Los datos son sintéticos; no representan una red real ni resultados de una tesis. La licencia es MIT.

## Preparación en Windows

Descargue el repositorio desde **Code → Download ZIP**, descomprímalo y abra PowerShell en esa carpeta. Las primeras dos herramientas usan Python 3.9 o posterior sin paquetes adicionales. Si `python` no funciona, pruebe `py`.

## 1. Estimador de carga de vehículos eléctricos

```powershell
python carga_vehiculo/estimar.py --bateria 60 --inicio 20 --fin 80 --potencia 7.2 --eficiencia 0.9 --tarifa 500
```

Ejemplo: 36 kWh hacia la batería, 40 kWh desde la red, 5,56 horas y 20.000 unidades monetarias. La tarifa es opcional y se expresa por kWh en la moneda elegida; el valor mostrado es ficticio. Se supone potencia de entrada y eficiencia constantes; no se representan la reducción de potencia, límites del vehículo o variaciones de temperatura.

## 2. Revisor de tensiones

```powershell
python revision_tensiones/revisar.py revision_tensiones/ejemplo.csv
```

Lee columnas `nodo,voltaje_pu`, informa el máximo, el mínimo y los valores fuera del intervalo. El ejemplo marca barra_2 a 0,946 pu. Cambie los límites con `--minimo` y `--maximo`; los valores predeterminados son ilustrativos y no establecen cumplimiento normativo.

## 3. Flujo de potencia sintético con OpenDSS

Este ejemplo nuevo utiliza una red radial trifásica equilibrada de dos tramos y 23 kV. Compara una carga base de 900 kW con el mismo caso más 300 kW de cargadores. Las impedancias, demandas y demás parámetros son **ficticios**; no es el sistema IEEE 33 ni representa un alimentador paraguayo.

Instale la dependencia una vez y ejecute:

```powershell
python -m pip install OpenDSSDirect.py==0.9.4
python modelo_opendss/simular.py
python revision_tensiones/revisar.py modelo_opendss/resultados/con_cargadores.csv
```

En la prueba realizada, ambos casos convergieron. El mínimo de tensión fue aproximadamente 0,99837 pu en el caso base y 0,99796 pu con cargadores; las pérdidas activas fueron aproximadamente 0,634 y 1,181 kW, respectivamente. Estos resultados dependen del modelo y de la versión del motor. Los CSV generados para cada escenario se guardan localmente en `modelo_opendss/resultados/`. La interfaz Python utiliza OpenDSSDirect.py y su motor compatible; no necesita ejecutar la interfaz gráfica de OpenDSS.

## Pruebas

```powershell
python -m unittest discover -s pruebas -v
```

La prueba de flujo de potencia se omite si no está instalada la dependencia opcional. Los programas tienen fines educativos; revise el modelo y valide los resultados antes de usarlos para decisiones técnicas.

## Colaboración

Son bienvenidas sugerencias y correcciones mediante issues o pull requests.
