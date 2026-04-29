"""
db.py - Módulo de base de datos con DuckDB
"""
import duckdb
import logging
from pathlib import Path
from datetime import datetime, timezone, timedelta

import pandas as pd
from cryptography.fernet import Fernet

import config

logger = logging.getLogger(__name__)

# Zona horaria de Lima (UTC-5)
TZ_LIMA = timezone(timedelta(hours=-5))


def get_fernet() -> Fernet | None:
    """Obtiene instancia de Fernet para cifrado."""
    if config.FERNET_KEY:
        return Fernet(config.FERNET_KEY.encode())
    return None


def cifrar_ruc(ruc: str) -> str:
    """Cifra el RUC usando Fernet."""
    fernet = get_fernet()
    if fernet:
        return fernet.encrypt(ruc.encode()).decode()
    return ruc


def descifrar_ruc(ruc_cifrado: str) -> str:
    """Descifra el RUC."""
    fernet = get_fernet()
    if fernet:
        return fernet.decrypt(ruc_cifrado.encode()).decode()
    return ruc_cifrado


def crear_tablas(conn: duckdb.DuckDBPyConnection) -> None:
    """Crea las tablas necesarias."""
    logger.info("Creando tablas")
    
    conn.execute("""
        CREATE TABLE IF NOT EXISTS pedidos_consolidado (
            Cantidad INTEGER,
            Codigo_Producto VARCHAR,
            Producto VARCHAR,
            Categoria VARCHAR,
            Fecha DATE,
            RUC VARCHAR,
            Empresa VARCHAR,
            Precio DOUBLE,
            Costo DOUBLE,
            Total_Venta DOUBLE,
            Total_Costo DOUBLE,
            Margen DOUBLE
        )
    """)
    
    conn.execute("""
        CREATE TABLE IF NOT EXISTS control_cargas (
            timestamp TIMESTAMP,
            registros_cargados INTEGER,
            estado VARCHAR
        )
    """)
    # No es necesario un ID primario ya que usamos sequential
    logger.info("Tablas creadas correctamente")


def truncar_tablas(conn: duckdb.DuckDBPyConnection) -> None:
    """Trunca las tablas para carga idempotente."""
    logger.info("Truncando tablas para carga idempotente")
    conn.execute("DELETE FROM pedidos_consolidado")
    # NO truncamos control_cargas para mantener historial


def insertar_datos(conn: duckdb.DuckDBPyConnection, df: pd.DataFrame) -> int:
    """Inserta los datos en la tabla con RUC cifrado."""
    logger.info(f"Insertando {len(df)} registros")
    
    fernet = get_fernet()
    
    columns = [
        'Cantidad', 'Codigo_Producto', 'Producto', 'Categoria', 'Fecha',
        'RUC', 'Empresa', 'Precio', 'Costo', 'Total_Venta', 'Total_Costo', 'Margen'
    ]
    df_insert = df[columns].copy()
    df_insert['Fecha'] = df_insert['Fecha'].dt.strftime('%Y-%m-%d')
    if fernet:
        df_insert['RUC'] = df_insert['RUC'].apply(cifrar_ruc)
    
    conn.execute("DELETE FROM pedidos_consolidado")
    
    df_insert['Precio'] = df_insert['Precio'].astype(float)
    df_insert['Costo'] = df_insert['Costo'].astype(float)
    df_insert['Total_Venta'] = df_insert['Total_Venta'].astype(float)
    df_insert['Total_Costo'] = df_insert['Total_Costo'].astype(float)
    df_insert['Margen'] = df_insert['Margen'].astype(float)
    df_insert['Cantidad'] = df_insert['Cantidad'].astype(int)
    
    conn.append('pedidos_consolidado', df_insert)
    
    logger.info(f"Insertados {len(df)} registros")
    return len(df)


def registrar_control(conn: duckdb.DuckDBPyConnection, registros: int, estado: str = 'OK') -> None:
    """Registra la ejecución del ETL en la tabla de control."""
    logger.info(f"Registrando control: {registros} registros, estado: {estado}")
    
    timestamp_lima = datetime.now(TZ_LIMA)
    
    conn.execute("""
        INSERT INTO control_cargas (timestamp, registros_cargados, estado)
        VALUES (?, ?, ?)
    """, (timestamp_lima, registros, estado))


def obtener_datos(conn: duckdb.DuckDBPyConnection, descifrar: bool = True) -> pd.DataFrame:
    """Obtiene todos los datos de la tabla."""
    try:
        df = pd.read_sql("SELECT * FROM pedidos_consolidado", conn)
        df['Fecha'] = pd.to_datetime(df['Fecha'])
        
        if descifrar and config.FERNET_KEY:
            df['RUC'] = df['RUC'].apply(descifrar_ruc)
        
        return df
    except Exception as e:
        logger.error(f"Error al leer la BD: {e}")
        raise


def obtener_rucs(conn: duckdb.DuckDBPyConnection) -> list:
    """Obtiene lista de RUCs únicos (descifrados)."""
    try:
        df = pd.read_sql("SELECT DISTINCT RUC FROM pedidos_consolidado", conn)
        rucs = df['RUC'].tolist()
        
        if config.FERNET_KEY:
            rucs = [descifrar_ruc(r) for r in rucs]
        
        return sorted(rucs)
    except Exception:
        return []


def obtener_categorias(conn: duckdb.DuckDBPyConnection) -> list:
    """Obtiene lista de categorías únicas."""
    df = pd.read_sql("SELECT DISTINCT Categoria FROM pedidos_consolidado ORDER BY Categoria", conn)
    return df['Categoria'].tolist()


def obtener_fechas(conn: duckdb.DuckDBPyConnection) -> tuple:
    """Obtiene fecha mínima y máxima."""
    df = pd.read_sql("SELECT MIN(Fecha) as min, MAX(Fecha) as max FROM pedidos_consolidado", conn)
    return df['min'].iloc[0], df['max'].iloc[0]


def obtener_historial(conn: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Obtiene el historial de ejecuciones del ETL."""
    df = pd.read_sql("SELECT * FROM control_cargas ORDER BY timestamp DESC", conn)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df


def conectar() -> duckdb.DuckDBPyConnection:
    """Conecta a la base de datos DuckDB."""
    return duckdb.connect(config.DB_PATH)