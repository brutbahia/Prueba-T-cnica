"""
config.py - Configuración del proyecto
"""
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).parent
load_dotenv()

CSV_PATH = os.getenv('CSV_PATH', str(BASE_DIR / 'pedidos.csv'))
EXCEL_PATH = os.getenv('EXCEL_PATH', str(BASE_DIR / 'lista_precios.xlsx'))
DB_PATH = os.getenv('DB_PATH', str(BASE_DIR / 'textil.duckdb'))
LOG_PATH = os.getenv('LOG_PATH', str(BASE_DIR / 'etl.log'))
FERNET_KEY = os.getenv('FERNET_KEY', '')

RUC_LENGTH = 11