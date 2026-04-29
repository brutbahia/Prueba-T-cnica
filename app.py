"""
app.py - Dashboard Streamlit
"""
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
from typing import Optional

import config
import etl
from db import conectar, obtener_datos, obtener_rucs, obtener_categorias, obtener_fechas, obtener_historial

st.set_page_config(page_title='Dashboard Textil', layout='wide')
st.title('Dashboard - Pedidos Textiles')


@st.cache_data
def cargar_datos() -> pd.DataFrame:
    """
    Carga datos desde DuckDB.
    
    Returns:
        pd.DataFrame: Datos de pedidos.
    """
    try:
        conn = conectar()
        df = obtener_datos(conn, descifrar=True)
        conn.close()
        return df
    except Exception as e:
        st.error(f"Error al cargar datos: {e}")
        return pd.DataFrame()


def cargar_historial() -> pd.DataFrame:
    """
    Carga el historial de ejecuciones del ETL.
    
    Returns:
        pd.DataFrame: Historial de cargas.
    """
    try:
        conn = conectar()
        df = obtener_historial(conn)
        conn.close()
        return df
    except Exception:
        return pd.DataFrame()


def obtener_filtros(df: pd.DataFrame) -> tuple:
    """
    Genera los filtros en la sidebar.
    
    Args:
        df: DataFrame con datos.
        
    Returns:
        tuple: (ruc, categoria, fecha_desde, fecha_hasta)
    """
    st.sidebar.header('Filtros')
    
    rucs = ['Todos'] + obtener_rucs(conectar())
    ruc_seleccionado = st.sidebar.selectbox('RUC', rucs)
    
    cats = ['Todas'] + obtener_categorias(conectar())
    cat_seleccionada = st.sidebar.selectbox('Categoria', cats)
    
    conn = conectar()
    fecha_min, fecha_max = obtener_fechas(conn)
    conn.close()
    
    if isinstance(fecha_min, str):
        fecha_min = pd.to_datetime(fecha_min).date()
    if isinstance(fecha_max, str):
        fecha_max = pd.to_datetime(fecha_max).date()
    
    fecha_desde = st.sidebar.date_input('Desde', fecha_min)
    fecha_hasta = st.sidebar.date_input('Hasta', fecha_max)
    
    return ruc_seleccionado, cat_seleccionada, fecha_desde, fecha_hasta


def aplicar_filtros(
    df: pd.DataFrame,
    ruc: str,
    categoria: str,
    fecha_desde: datetime.date,
    fecha_hasta: datetime.date
) -> pd.DataFrame:
    """
    Aplica los filtros al DataFrame.
    
    Args:
        df: DataFrame original.
        ruc: RUC seleccionado.
        categoria: Categoría seleccionada.
        fecha_desde: Fecha inicial.
        fecha_hasta: Fecha final.
        
    Returns:
        pd.DataFrame: DataFrame filtrado.
    """
    df_f = df.copy()
    
    if ruc != 'Todos':
        df_f = df_f[df_f['RUC'] == ruc]
    
    if categoria != 'Todas':
        df_f = df_f[df_f['Categoria'] == categoria]
    
    df_f = df_f[
        (df_f['Fecha'].dt.date >= fecha_desde) & 
        (df_f['Fecha'].dt.date <= fecha_hasta)
    ]
    
    return df_f


def mostrar_kpis(df: pd.DataFrame) -> None:
    """
    Muestra los KPIs en el dashboard.
    
    Args:
        df: DataFrame con datos filtrados.
    """
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric('Pedidos', len(df))
    with col2:
        st.metric('Venta Total', f"S/ {df['Total_Venta'].sum():,.2f}")
    with col3:
        st.metric('Costo Total', f"S/ {df['Total_Costo'].sum():,.2f}")
    with col4:
        st.metric('Margen Total', f"S/ {df['Margen'].sum():,.2f}")


def mostrar_tabla(df: pd.DataFrame) -> None:
    """
    Muestra la tabla de pedidos.
    
    Args:
        df: DataFrame con datos.
    """
    columnas = ['Fecha', 'RUC', 'Empresa', 'Producto', 'Categoria', 'Cantidad', 'Total_Venta', 'Margen']
    df_display = df[columnas].copy()
    df_display['Fecha'] = df_display['Fecha'].dt.strftime('%Y-%m-%d')
    df_display['Total_Venta'] = df_display['Total_Venta'].round(2)
    df_display['Margen'] = df_display['Margen'].round(2)
    
    st.dataframe(df_display, use_container_width=True)


def mostrar_grafico(df: pd.DataFrame, categoria: str) -> None:
    """
    Muestra el gráfico de tendencia.
    
    Args:
        df: DataFrame con datos.
        categoria: Categoría seleccionada.
    """
    if df.empty:
        st.info('No hay datos para los filtros seleccionados.')
        return
    
    df_grafico = df.groupby(['Fecha', 'Categoria'])['Total_Venta'].sum().reset_index()
    
    if categoria != 'Todas':
        df_grafico = df_grafico[df_grafico['Categoria'] == categoria]
        titulo = f'Tendencia de Ventas - {categoria}'
    else:
        titulo = 'Tendencia de Ventas por Categoria'
    
    fig = px.line(
        df_grafico, 
        x='Fecha', 
        y='Total_Venta', 
        color='Categoria',
        title=titulo, 
        markers=True
    )
    fig.update_layout(xaxis_title='Fecha', yaxis_title='Venta Total (S/)')
    
    st.plotly_chart(fig, use_container_width=True)


def ejecutar_etl() -> bool:
    """
    Ejecuta el proceso ETL desde el dashboard.
    
    Returns:
        bool: True si fue exitoso.
    """
    try:
        etl.ejecutar_etl()
        return True
    except Exception as e:
        st.error(f"Error al ejecutar ETL: {e}")
        return False


def main() -> None:
    """
    Función principal del dashboard.
    """
    st.sidebar.markdown('---')
    
    if st.sidebar.button('Ejecutar ETL', type='primary'):
        with st.spinner('Ejecutando ETL...'):
            if ejecutar_etl():
                st.sidebar.success('ETL ejecutado exitosamente')
                st.rerun()
            else:
                st.sidebar.error('Error al ejecutar ETL')
    
    tab1, tab2 = st.tabs(['Dashboard', 'Historial ETL'])
    
    with tab1:
        df = cargar_datos()
        
        if df.empty:
            st.warning('No hay datos. Ejecuta el ETL primero.')
            return
        
        ruc, cat, fecha_desde, fecha_hasta = obtener_filtros(df)
        
        if fecha_desde > fecha_hasta:
            st.error('La fecha "Desde" no puede ser mayor que "Hasta"')
            return
        
        df_f = aplicar_filtros(df, ruc, cat, fecha_desde, fecha_hasta)
        
        st.header('KPIs')
        mostrar_kpis(df_f)
        
        st.header('Tendencia de Ventas')
        mostrar_grafico(df_f, cat)
        
        st.header('Detalle de Pedidos')
        if df_f.empty:
            st.info('No hay pedidos que coincidan con los filtros.')
        else:
            mostrar_tabla(df_f)
    
    with tab2:
        st.header('Historial de Ejecuciones del ETL')
        
        df_historial = cargar_historial()
        
        if df_historial.empty:
            st.info('No hay ejecuciones registradas.')
        else:
            df_historial['timestamp'] = df_historial['timestamp'].dt.strftime('%Y-%m-%d %H:%M:%S')
            st.dataframe(df_historial, use_container_width=True)


if __name__ == '__main__':
    main()