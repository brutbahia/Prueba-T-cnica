"""
tests/test_etl.py - Tests unitarios del ETL
"""
import pytest
import pandas as pd
from datetime import datetime

import sys
sys.path.insert(0, '.')

from etl import validar_ruc, limpiar_datos, calcular_metricas, convertir_tipos


class TestValidarRUC:
    """Tests para la función validar_ruc."""
    
    def test_validar_ruc_valido(self):
        """Test RUC válido de 11 dígitos."""
        assert validar_ruc('20454321098') is True
    
    def test_validar_ruc_invalido_corto(self):
        """Test RUC con menos de 11 dígitos."""
        assert validar_ruc('123') is False
    
    def test_validar_ruc_invalido_largo(self):
        """Test RUC con más de 11 dígitos."""
        assert validar_ruc('204543210981') is False
    
    def test_validar_ruc_con_letras(self):
        """Test RUC con letras."""
        assert validar_ruc('2045432109A') is False
    
    def test_validar_ruc_vacio(self):
        """Test RUC vacío."""
        assert validar_ruc('') is False


class TestLimpiarDatos:
    """Tests para la función limpiar_datos."""
    
    def test_limpiar_espacios(self):
        """Test eliminación de espacios extra."""
        df = pd.DataFrame({
            'Producto': ['  Camisa  ', '  Pantalon  '],
            'Categoria': ['Camisas ', ' Polos'],
            'Cantidad': [10, 5]
        })
        df_limpio = limpiar_datos(df)
        
        assert df_limpio['Producto'].iloc[0] == 'Camisa'
        assert df_limpio['Categoria'].iloc[0] == 'Camisas'
    
    def test_eliminar_cantidad_nula(self):
        """Test eliminación de registros sin cantidad."""
        df = pd.DataFrame({
            'Producto': ['Camisa', 'Pantalón', 'Polo'],
            'Cantidad': [10, None, 5],
            'Categoria': ['Camisas', 'Pantalones', 'Polos']
        })
        df_limpio = limpiar_datos(df)
        
        assert len(df_limpio) == 2
    
    def test_title_case_categoria(self):
        """Test estandarización de categoría."""
        df = pd.DataFrame({
            'Categoria': ['camisas', 'PANTALONES', 'Polos'],
            'Cantidad': [1, 2, 3]
        })
        df_limpio = limpiar_datos(df)
        
        assert df_limpio['Categoria'].iloc[0] == 'Camisas'
        assert df_limpio['Categoria'].iloc[1] == 'Pantalones'


class TestIntegracion:
    """Tests de integración."""
    
    def test_pipeline_completo(self):
        """Test del pipeline completo."""
        df = pd.DataFrame({
            'Anexo': ['20454321098 - Empresa SAC'],
            'Cantidad': [10],
            'Codigo_Producto': ['CAM0001'],
            'Producto': ['Camisa'],
            'Categoria': ['camisas'],
            'Fecha': ['05/08/2025']
        })
        
        df = limpiar_datos(df)
        
        df['RUC'] = df['Anexo'].str.split(' - ').str[0].str.strip()
        df['Empresa'] = df['Anexo'].str.split(' - ').str[1].str.strip()
        
        df = convertir_tipos(df)
        
        assert validar_ruc(df['RUC'].iloc[0]) is True
        assert df['Categoria'].iloc[0] == 'Camisas'