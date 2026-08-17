#######################################################
# Titulo: Taller practico 3
# Autores: Fabara Ericka, Guerrero Lenin, Vinueza Jorge
# Version: 1.0
#######################################################

##Importación de librerías
import sys
import json
import hashlib
from datetime import datetime
from pathlib import Path

import pandas as pd
import numpy as np

## Registro de trazabilidad inicial
registro_ejecucion = {
    "fecha_iso": datetime.now().isoformat(timespec="seconds"),
    "version_python": sys.version.split()[0],
    "version_pandas": pd.__version__,
    "version_numpy": np.__version__,
    "entorno": "Local Workstation",
    "responsable": "Grupo 4: Ericka Fabara, Jorge Proaño, Lenin Guerrero"
}

print("\nREGISTRO DE TRAZABILIDAD INICIAL")

for k, v in registro_ejecucion.items():
    print(f" - {k}: {v}")

## Creación de estructura de directorios
RUTA_BASE = Path("taller_caso_estudio_3")

ESTRUCTURA = {
    "raw": RUTA_BASE / "data" / "raw",
    "processed": RUTA_BASE / "data" / "processed",
    "outputs": RUTA_BASE / "reports" / "tables",
    "logs": RUTA_BASE / "reports" / "logs"
}

for ruta in ESTRUCTURA.values():
    ruta.mkdir(parents=True, exist_ok=True)

print("\nEstructura de directorios creada correctamente")


ruta_admin = ESTRUCTURA["raw"] / "registros_administrativos_internos.csv"
ruta_portal = ESTRUCTURA["raw"] / "indicadores_portal_publico.csv"
ruta_excel = ESTRUCTURA["raw"] / "coordinaciones_regionales.xlsx"
ruta_json = ESTRUCTURA["raw"] / "captura_territorial.json"
ruta_catalogo = ESTRUCTURA["raw"] / "catalogo_territorial.csv"

##Lectura de archivos
df_admin = pd.read_csv(
    ruta_admin,
    sep=",",
    encoding="utf-8-sig",
    dtype={"cod_provincia": str}
)

df_portal = pd.read_csv(
    ruta_portal,
    sep=";",
    encoding="latin-1",
    dtype={"cod_provincia": str}
)

df_regional = pd.read_excel(
    ruta_excel,
    sheet_name="Indicadores",
    skiprows=2,
    dtype={"codigo_prov": str}
)

df_catalogo = pd.read_csv(
    ruta_catalogo,
    sep=",",
    encoding="utf-8-sig",
    dtype={"cod_provincia": str}
)

with open(ruta_json, "r", encoding="utf-8") as f:
    datos_json = json.load(f)

df_json = pd.json_normalize(
    datos_json["registros"],
    sep="_"
)


print("\nREGISTROS CARGADOS")

print("Administrativos:", len(df_admin))
print("Portal público:", len(df_portal))
print("Regional:", len(df_regional))
print("JSON:", len(df_json))
print("Catálogo:", len(df_catalogo))

## Validación de columnas, nulos y duplicados
def validar(df, nombre, columnas):
    faltantes = set(columnas) - set(df.columns)

    if faltantes:
        raise ValueError(
            f"FALLÓ [{nombre}]: faltan columnas {faltantes}"
        )

    print(f"{nombre} validado correctamente")


validar(
    df_admin,
    "Administrativos",
    [
        "cod_provincia",
        "provincia",
        "periodo",
        "tipo_indicador",
        "valor"
    ]
)

validar(
    df_portal,
    "Portal",
    [
        "cod_provincia",
        "Provincia",
        "periodo",
        "indicador",
        "valor_indicador"
    ]
)

validar(
    df_regional,
    "Regional",
    [
        "codigo_prov",
        "jurisdiccion",
        "mes_reporte",
        "tipo_indicador",
        "valor_reportado"
    ]
)

validar(
    df_json,
    "JSON",
    [
        "territorio_cod_provincia",
        "territorio_provincia",
        "medicion_periodo",
        "medicion_indicador",
        "medicion_valor"
    ]
)


filas_admin_antes = len(df_admin)

df_admin = df_admin.drop_duplicates(
    subset=[
        "cod_provincia",
        "periodo",
        "tipo_indicador"
    ]
)

duplicados_eliminados = (
    filas_admin_antes - len(df_admin)
)

df_catalogo = df_catalogo.drop_duplicates(
    subset=["cod_provincia"]
)

## Estandarización de nombres de columnas y fuentes de datos
df_admin = df_admin.rename(
    columns={
        "provincia": "provincia_fuente",
        "valor": "valor_indicador"
    }
)

df_admin["fuente_datos"] = "Administrativo"


df_portal = df_portal.rename(
    columns={
        "Provincia": "provincia_fuente",
        "indicador": "tipo_indicador"
    }
)

df_portal["fuente_datos"] = "Portal público"


df_regional = df_regional.rename(
    columns={
        "codigo_prov": "cod_provincia",
        "jurisdiccion": "provincia_fuente",
        "mes_reporte": "periodo",
        "valor_reportado": "valor_indicador"
    }
)

df_regional["fuente_datos"] = "Coordinación regional"


df_json = df_json.rename(
    columns={
        "territorio_cod_provincia": "cod_provincia",
        "territorio_provincia": "provincia_fuente",
        "medicion_periodo": "periodo",
        "medicion_indicador": "tipo_indicador",
        "medicion_valor": "valor_indicador",
        "medicion_unidad": "unidad"
    }
)

df_json["fuente_datos"] = "Captura territorial"


columnas_finales = [
    "cod_provincia",
    "provincia_fuente",
    "periodo",
    "tipo_indicador",
    "valor_indicador",
    "unidad",
    "fuente_datos"
]

df_admin = df_admin[columnas_finales]
df_portal = df_portal[columnas_finales]
df_regional = df_regional[columnas_finales]
df_json = df_json[columnas_finales]


lista_df = [
    df_admin,
    df_portal,
    df_regional,
    df_json
]

for df in lista_df:

    df["cod_provincia"] = (
        df["cod_provincia"]
        .astype(str)
        .str.strip()
        .str.zfill(2)
    )

    df["valor_indicador"] = pd.to_numeric(
        df["valor_indicador"],
        errors="coerce"
    )


df_catalogo["cod_provincia"] = (
    df_catalogo["cod_provincia"]
    .astype(str)
    .str.strip()
    .str.zfill(2)
)

## Concatenación de los DataFrames y auditoría del merge con el catálogo, para evitar inconsistencias en los códigos de provincia
df_indicadores = pd.concat(
    lista_df,
    ignore_index=True
)


print("\nDIMENSIÓN DESPUÉS DEL CONCAT")
print(df_indicadores.shape)


consolidado = df_indicadores.merge(
    df_catalogo[
        [
            "cod_provincia",
            "provincia_oficial",
            "region"
        ]
    ],
    on="cod_provincia",
    how="left",
    indicator=True,
    validate="many_to_one"
)


print("\nAUDITORÍA DEL MERGE")
print(consolidado["_merge"].value_counts())

## Validación de claves sin correspondencia y valores nulos
claves_sin_correspondencia = consolidado[
    consolidado["_merge"] == "left_only"
]["cod_provincia"].unique()


print("\nCLAVES SIN CORRESPONDENCIA")
print(claves_sin_correspondencia)


nulos = consolidado[
    "valor_indicador"
].isnull().sum()


consolidado = consolidado.drop(
    columns=["_merge"]
)

## Creación del archivo de salida 
consolidado = consolidado.sort_values(
    [
        "cod_provincia",
        "periodo",
        "tipo_indicador"
    ]
).reset_index(drop=True)


ruta_salida = (
    ESTRUCTURA["processed"]
    / "indicadores_consolidado.csv"
)

consolidado.to_csv(
    ruta_salida,
    index=False,
    encoding="utf-8-sig"
)

### Cálculo del hash SHA256 del archivo de salida
def calcular_sha256(ruta):
    hasher = hashlib.sha256()

    with open(ruta, "rb") as f:
        hasher.update(f.read())

    return hasher.hexdigest()


hash_csv = calcular_sha256(
    ruta_salida
)

## Manifiesto de ejecución
total_registros = (
    filas_admin_antes
    + len(df_portal)
    + len(df_regional)
    + len(df_json)
    + len(df_catalogo)
)


manifiesto = {
    **registro_ejecucion,
    "archivo_salida": ruta_salida.name,
    "archivos_procesados": 5,
    "registros_leidos": total_registros,
    "duplicados_eliminados": duplicados_eliminados,
    "claves_sin_correspondencia": len(
        claves_sin_correspondencia
    ),
    "valores_nulos": int(nulos),
    "filas_salida": len(consolidado),
    "columnas_salida": len(consolidado.columns),
    "sha256": hash_csv
}

## Guardado del manifiesto de ejecución en formato JSON
ruta_log = (
    ESTRUCTURA["logs"]
    / "manifiesto_ejecucion.json"
)

with open(
    ruta_log,
    "w",
    encoding="utf-8"
) as f:

    json.dump(
        manifiesto,
        f,
        indent=4,
        ensure_ascii=False
    )

## Resumen de la ejecución
print("\nPROCESO FINALIZADO")

print("Archivos procesados: 5")
print("Registros leídos:", total_registros)
print("Duplicados eliminados:", duplicados_eliminados)
print(
    "Claves sin correspondencia:",
    len(claves_sin_correspondencia)
)
print("Valores nulos:", nulos)
print("Dimensión final:", consolidado.shape)

print("\nArchivo generado:")
print(ruta_salida)

print("\nSHA256:")
print(hash_csv)

print("\nManifiesto:")
print(ruta_log)

## FIN