"""
main.py - Orquestador del proceso ETL
"""
import sys
import logging
from pathlib import Path
from typing import Optional

import pandas as pd

import config
import etl
from db import conectar, crear_tablas, truncar_tablas, insertar_datos, registrar_control


def setup_logging() -> logging.Logger:
    """
    Configura el sistema de logging dual (consola + archivo).
    
    Returns:
        logging.Logger: Instancia del logger configurado.
    """
    logger = logging.getLogger('etl_textil')
    logger.setLevel(logging.DEBUG)
    
    if logger.handlers:
        logger.handlers.clear()
    
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    
    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(logging.INFO)
    ch.setFormatter(formatter)
    logger.addHandler(ch)
    
    fh = logging.FileHandler(config.LOG_PATH, encoding='utf-8')
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(formatter)
    logger.addHandler(fh)
    
    return logger


def main() -> bool:
    """
    Función principal que orquesta el ETL.
    
    Returns:
        bool: True si el proceso fue exitoso, False en caso contrario.
    """
    logger = setup_logging()
    logger.info("Iniciando proceso ETL")
    
    try:
        registros = etl.ejecutar_etl()
        
        logger.info(f"Proceso completado. {registros} registros cargados.")
        print(f"\nProceso completado. {registros} registros cargados en DuckDB.")
        return True
        
    except FileNotFoundError as e:
        logger.error(f"Archivo no encontrado: {e}")
        print(f"Error: Archivo no encontrado")
        return False
    except pd.errors.ParserError as e:
        logger.error(f"Error al parsear: {e}")
        print(f"Error al parsear archivo")
        return False
    except Exception as e:
        logger.error(f"Error inesperado: {e}")
        print(f"Error inesperado: {e}")
        return False


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)