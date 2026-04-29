"""
etl.py - Módulo ETL con type hints completos
"""
import pandas as pd
import logging
from pathlib import Path
from typing import Any

import config
from db import conectar, crear_tablas, truncar_tablas, insertar_datos, registrar_control

logger = logging.getLogger(__name__)


def validar_ruc(ruc: str) -> bool:
    """
    Valida que el RUC tenga exactamente 11 dígitos numéricos.
    
    Args:
        ruc: Cadena con el número de RUC a validar.
        
    Returns:
        bool: True si el RUC es válido (11 dígitos), False en caso contrario.
    """
    ruc_str = str(ruc)
    return len(ruc_str) == config.RUC_LENGTH and ruc_str.isdigit()


def cargar_pedidos(path: str) -> pd.DataFrame:
    """
    Carga el archivo CSV de pedidos.
    
    Args:
        path: Ruta al archivo CSV.
        
    Returns:
        pd.DataFrame: DataFrame con los datos del CSV.
        
    Raises:
        FileNotFoundError: Si el archivo no existe.
        pd.errors.ParserError: Si hay error al parsear el CSV.
    """
    try:
        logger.info(f"Cargando pedidos desde {path}")
        df: pd.DataFrame = pd.read_csv(path, delimiter='|')
        logger.info(f"Pedidos cargados: {len(df)} registros")
        return df
    except FileNotFoundError:
        logger.error(f"Archivo no encontrado: {path}")
        raise
    except pd.errors.ParserError as e:
        logger.error(f"Error al parsear CSV: {e}")
        raise


def cargar_precios(path: str) -> pd.DataFrame:
    """
    Carga el archivo Excel de precios.
    
    Args:
        path: Ruta al archivo Excel.
        
    Returns:
        pd.DataFrame: DataFrame con los precios.
        
    Raises:
        FileNotFoundError: Si el archivo no existe.
    """
    try:
        logger.info(f"Cargando precios desde {path}")
        df: pd.DataFrame = pd.read_excel(path)
        logger.info(f"Precios cargados: {len(df)} registros")
        return df
    except FileNotFoundError:
        logger.error(f"Archivo no encontrado: {path}")
        raise


def limpiar_datos(df: pd.DataFrame) -> pd.DataFrame:
    """
    Limpia los datos: elimina espacios y maneja valores faltantes.
    
    Args:
        df: DataFrame con datos originales.
        
    Returns:
        pd.DataFrame: DataFrame limpio.
    """
    logger.info("Iniciando limpieza de datos")
    
    for col in df.select_dtypes(include='object').columns:
        df[col] = df[col].str.strip()
    
    df['Categoria'] = df['Categoria'].str.title()
    
    faltantes: int = df['Cantidad'].isna().sum()
    if faltantes > 0:
        logger.warning(f"Eliminando {faltantes} registros sin cantidad")
        df = df.dropna(subset=['Cantidad'])
    
    return df


def separar_anexo(df: pd.DataFrame) -> pd.DataFrame:
    """
    Separa el campo Anexo en RUC y Empresa.
    
    Args:
        df: DataFrame con la columna Anexo.
        
    Returns:
        pd.DataFrame: DataFrame con columnas RUC y Empresa separadas.
    """
    logger.info("Separando Anexo en RUC y Empresa")
    df['RUC'] = df['Anexo'].str.split(' - ').str[0].str.strip()
    df['Empresa'] = df['Anexo'].str.split(' - ').str[1].str.strip()
    return df


def validar_rucs(df: pd.DataFrame) -> pd.DataFrame:
    """
    Valida que los RUCs tengan 11 dígitos.
    
    Args:
        df: DataFrame con columna RUC.
        
    Returns:
        pd.DataFrame: DataFrame solo con RUCs válidos.
    """
    logger.info("Validando RUCs")
    mascara = df['RUC'].apply(validar_ruc)
    invalidos = (~mascara).sum()
    if invalidos > 0:
        logger.warning(f"Eliminando {invalidos} RUCs inválidos")
        df = df[mascara].copy()
    return df


def convertir_tipos(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convierte tipos de datos.
    
    Args:
        df: DataFrame con tipos originales.
        
    Returns:
        pd.DataFrame: DataFrame con tipos convertidos.
    """
    logger.info("Convertiendo tipos de datos")
    df['Fecha'] = pd.to_datetime(df['Fecha'], format='%d/%m/%Y')
    df['Cantidad'] = df['Cantidad'].astype(int)
    return df


def merge_precios(pedidos: pd.DataFrame, precios: pd.DataFrame) -> pd.DataFrame:
    """
    Merge entre pedidos y precios.
    
    Args:
        pedidos: DataFrame de pedidos.
        precios: DataFrame de precios.
        
    Returns:
        pd.DataFrame: DataFrame mergeado.
    """
    logger.info("Haciendo merge con precios")
    df = pedidos.merge(precios, on='Codigo_Producto', how='inner')
    logger.info(f"Registros después del merge: {len(df)}")
    return df


def calcular_metricas(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calcula columnas derivadas.
    
    Args:
        df: DataFrame base.
        
    Returns:
        pd.DataFrame: DataFrame conTotal_Venta, Total_Costo, Margen.
    """
    logger.info("Calculando métricas")
    df['Total_Venta'] = df['Cantidad'] * df['Precio']
    df['Total_Costo'] = df['Cantidad'] * df['Costo']
    df['Margen'] = df['Total_Venta'] - df['Total_Costo']
    return df


def ejecutar_etl() -> int:
    """
    Ejecuta todo el proceso ETL.
    
    Returns:
        int: Número de registros insertados.
    """
    logger.info("=" * 50)
    logger.info("INICIO DEL PROCESO ETL")
    logger.info("=" * 50)
    
    pedidos = cargar_pedidos(config.CSV_PATH)
    precios = cargar_precios(config.EXCEL_PATH)
    
    pedidos = limpiar_datos(pedidos)
    pedidos = separar_anexo(pedidos)
    pedidos = validar_rucs(pedidos)
    pedidos = convertir_tipos(pedidos)
    
    df = merge_precios(pedidos, precios)
    df = calcular_metricas(df)
    
    conn = conectar()
    crear_tablas(conn)
    truncar_tablas(conn)
    registros = insertar_datos(conn, df)
    registrar_control(conn, registros, 'OK')
    conn.close()
    
    logger.info("=" * 50)
    logger.info(f"FIN DEL PROCESO ETL - {registros} registros válidos")
    logger.info("=" * 50)
    
    return registros


if __name__ == '__main__':
    ejecutar_etl()