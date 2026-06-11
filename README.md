# Contract Data Validator

Pipeline de validación de datos para contratos de arrendamiento. Este proyecto lee un CSV con datos de contratos, valida cada campo contra reglas definidas en YAML, y genera un reporte JSON con los errores encontrados por fila.

## Caso de Uso Real

Este proyecto está diseñado para inmobiliarias o empresas de gestión empresarial que necesitan validar grandes volúmenes de contratos de arrendamiento antes de procesarlos en sus sistemas. El pipeline automatiza la detección de errores comunes en datos de contratos, permitiendo:

- Detectar formatos incorrectos en DNI, email e IBAN
- Identificar fechas inválidas o inconsistentes
- Validar rangos de importes mensuales
- Asegurar que campos obligatorios no estén vacíos
- Generar reportes detallados de errores por contrato
- Exportar solo los contratos válidos para procesamiento posterior

## Estructura del Proyecto

```
contract-data-validator/
├── data/
│   ├── contratos.csv         # datos de entrada con contratos
│   └── contratos_limpios.csv # output: solo filas válidas
├── config/
│   └── reglas.yaml           # reglas de validación por campo
├── output/
│   └── reporte.json          # reporte de errores generado
├── src/
│   ├── loader.py             # carga el CSV con pandas
│   ├── validator.py          # aplica las reglas del YAML campo por campo
│   └── reporter.py           # genera el JSON de reporte y el CSV limpio
├── main.py                   # punto de entrada, orquesta todo el pipeline
├── requirements.txt
└── README.md
```

## Instalación

1. Clona o descarga este proyecto en tu máquina local.

2. Asegúrate de tener Python 3.10+ instalado.

3. Instala las dependencias requeridas:

```bash
pip install -r requirements.txt
```

Las dependencias incluyen:
- `pandas==2.2.2` - Para leer y manipular el CSV
- `PyYAML==6.0.1` - Para cargar las reglas desde el archivo YAML
- `pydantic` no es necesario en la versión actual: la validación se define en YAML y se aplica de forma genérica
- `colorama==0.4.6` - Para mostrar en consola los errores en rojo y los éxitos en verde

## Cómo Ejecutar el Pipeline

1. Asegúrate de que el archivo `data/contratos.csv` contiene tus datos de contratos con las siguientes columnas:
   - `id_contrato`
   - `nombre_inquilino`
   - `dni`
   - `email`
   - `iban`
   - `fecha_inicio`
   - `fecha_fin`
   - `importe_mensual`
   - `direccion`
   - `ciudad`

2. Ejecuta el pipeline desde la raíz del proyecto:

```bash
python main.py
```

3. El pipeline realizará los siguientes pasos:
   - Carga el CSV de contratos
   - Lee las reglas de validación desde `config/reglas.yaml`
   - Valida cada contrato contra cada regla
   - Genera un reporte JSON en `output/reporte.json`
   - Genera un CSV limpio con solo los contratos válidos en `data/contratos_limpios.csv`
   - Muestra un resumen en consola con colores (verde para válidos, rojo para errores)

## Cómo Modificar las Reglas en reglas.yaml

El archivo `config/reglas.yaml` define las reglas de validación para cada campo. Puedes adaptarlo a otros casos de uso modificando las reglas existentes o añadiendo nuevas.

### Estructura del archivo reglas.yaml

```yaml
dni:
  regex: "^[0-9]{8}[A-Z]$"
  mensaje_error: "DNI no cumple el formato 8 dígitos + letra mayúscula"

email:
  regex: "^[^@]+@[^@]+\\.[^@]+$"
  mensaje_error: "Email debe contener @ y un punto después"

iban:
  regex: "^ES[0-9]{22}$"
  mensaje_error: "IBAN debe empezar por ES y tener exactamente 24 caracteres"

fecha_inicio:
  formato: "DD/MM/YYYY"
  mensaje_error: "Fecha inicio debe tener formato DD/MM/YYYY"

fecha_fin:
  formato: "DD/MM/YYYY"
  mensaje_error: "Fecha fin debe tener formato DD/MM/YYYY y ser posterior a fecha inicio"

importe_mensual:
  minimo: 0
  maximo: 10000
  mensaje_error: "Importe mensual debe ser numérico, mayor que 0 y menor que 10000"

nombre_inquilino:
  min_longitud: 3
  mensaje_error: "Nombre del inquilino no puede estar vacío y debe tener mínimo 3 caracteres"

direccion:
  mensaje_error: "Dirección no puede estar vacía"

ciudad:
  mensaje_error: "Ciudad no puede estar vacía"
```

### Cómo añadir nuevas reglas

1. Para añadir validación por regex, define el patrón en la clave `regex`:
   ```yaml
   telefono:
     regex: "^[0-9]{9}$"
     mensaje_error: "Teléfono debe tener 9 dígitos"
   ```

2. Para validaciones numéricas con rangos, usa `minimo` y `maximo`:
   ```yaml
   edad:
     minimo: 18
     maximo: 99
     mensaje_error: "Edad debe estar entre 18 y 99"
   ```

3. Para validaciones de longitud mínima, usa `min_longitud`:
   ```yaml
   codigo_postal:
     min_longitud: 5
     mensaje_error: "Código postal debe tener al menos 5 caracteres"
   ```

4. Después de modificar `reglas.yaml`, no hace falta tocar `src/validator.py` si usas las claves soportadas por el motor genérico. Las reglas actuales aceptan `required`, `regex`, `min_longitud`, `minimo`, `maximo`, `formato` y `posterior_a`.

## Outputs Generados

### 1. reporte.json

El archivo `output/reporte.json` contiene un resumen de la validación con la siguiente estructura:

```json
{
  "resumen": {
    "total_contratos": 15,
    "contratos_validos": 10,
    "contratos_con_errores": 5,
    "total_errores": 8
  },
  "errores_por_contrato": [
    {
      "id_contrato": "C003",
      "errores": [
        {
          "campo": "dni",
          "valor_actual": "1234A",
          "motivo": "DNI no cumple el formato 8 dígitos + letra mayúscula"
        },
        {
          "campo": "fecha_fin",
          "valor_actual": "01/03/2024 - 01/02/2024",
          "motivo": "Fecha fin debe ser posterior a fecha inicio"
        }
      ]
    }
  ]
}
```

### 2. contratos_limpios.csv

El archivo `data/contratos_limpios.csv` contiene solo las filas del CSV original que no tienen ningún error de validación. Este archivo puede ser usado directamente para procesamiento posterior o importación a otros sistemas.

## Ejemplo de Salida en Consola

Al ejecutar el pipeline, verás una salida como esta:

```
Iniciando pipeline de validación de contratos...

Paso 1: Cargando contratos desde CSV...
   ✓ 15 contratos cargados

Paso 2: Cargando reglas de validación...
   ✓ Reglas cargadas

Paso 3: Validando contratos...
   ✓ Validación completada

Paso 4: Generando reporte JSON...
   ✓ Reporte guardado en output/reporte.json

Paso 5: Generando CSV con contratos válidos...
   ✓ CSV limpio guardado en data/contratos_limpios.csv

Paso 6: Resumen de validación:
✓ Contrato C001 válido
✓ Contrato C002 válido
✗ Contrato C003 — 2 error(es) encontrado(s)
✓ Contrato C004 válido
✓ Contrato C005 válido
✗ Contrato C006 — 2 error(es) encontrado(s)
✗ Contrato C007 — 1 error(es) encontrado(s)
✓ Contrato C008 válido
✗ Contrato C009 — 1 error(es) encontrado(s)
✓ Contrato C010 válido
✓ Contrato C011 válido
✓ Contrato C012 válido
✗ Contrato C013 — 1 error(es) encontrado(s)
✗ Contrato C014 — 1 error(es) encontrado(s)
✗ Contrato C015 — 1 error(es) encontrado(s)

==================================================
RESUMEN
==================================================
Total contratos: 15
Contratos válidos: 10
Contratos con errores: 5
Total errores: 8

Pipeline completado exitosamente.
```

## Posibles Extensiones

Este proyecto puede extenderse de varias maneras:

1. **Conexión a Base de Datos**: Modificar el pipeline para leer contratos directamente de una base de datos (MySQL, PostgreSQL, MongoDB) en lugar de un CSV.

2. **Validación Avanzada con más reglas YAML**: Añadir nuevas claves al archivo de reglas para soportar más casos, como comparaciones entre campos o validaciones condicionales.

3. **Interfaz Web**: Crear una interfaz web con Flask o FastAPI para permitir la carga de archivos CSV y visualización de resultados en línea.

4. **Notificaciones por Email**: Añadir funcionalidad para enviar reportes por email a los responsables cuando se detecten errores.

5. **Historial de Validaciones**: Implementar un sistema que guarde el historial de validaciones para seguimiento y auditoría.

6. **Soporte para Múltiples Idiomas**: Internacionalizar los mensajes de error y la interfaz para soportar múltiples idiomas.

7. **Validación en Tiempo Real**: Integrar el validador en sistemas de gestión inmobiliaria para validar contratos en tiempo real mientras se crean.

8. **Exportación a Otros Formatos**: Añadir opciones para exportar reportes en Excel, PDF u otros formatos además de JSON.

## Licencia

Este proyecto es de código abierto y está disponible para uso educativo y comercial.
