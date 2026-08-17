## Introducción
El presente documento describe el desarrollo práctico referente al escenario del taller práctico. El escenario plantea el diseño de un flujo analítico reproducible para la consolidación de fuentes públicas y generación de reportes periódicos de forma escalable. 

El proyecto integra información proveniente de diferentes fuentes:

- Archivos CSV.
- Archivos Excel.
- Archivos JSON.
- Catálogos territoriales.

Los datos son procesados, validados, normalizados e integrados para generar un archivo consolidado de indicadores provinciales.

## Objetivo general
Proponer una solución técnica y metodológica para transformar un proceso manual de consolidación de datos en un flujo reproducible. Aplicará agrupamiento, agregación, combinación de datasets, automatización de archivos, gestión de entornos, organización de proyectos y control de versiones.

## Estructura del proyecto

```text
taller_caso_estudio_3/
│
├── data/
│   ├── raw/
│   │   ├── registros_administrativos_internos.csv
│   │   ├── indicadores_portal_publico.csv
│   │   ├── coordinaciones_regionales.xlsx
│   │   ├── captura_territorial.json
│   │   └── catalogo_territorial.csv
│   │
│   └── processed/
│       └── indicadores_consolidado.csv
│
├── reports/
│   ├── tables/
│   └── logs/
│       └── manifiesto_ejecucion.json
│
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Requisitos

El proyecto utiliza:

- Python
- pandas
- NumPy
- openpyxl

Las dependencias pueden instalarse mediante:

```bash
pip install pandas numpy openpyxl
```

## Ejecución

Desde la carpeta principal del proyecto ejecutar:

```bash
python taller_practico3.py
```
