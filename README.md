# Dashboard Textil - Prueba Técnica

Proyecto de ETL y Dashboard para gestión de pedidos de una empresa textil.

## Características

- **ETL Modular** con Python, pandas, DuckDB
- **Dashboard** interactivo con Streamlit
- **Docker** para despliegue
- **Encriptación** de RUC con Fernet
- **Logging** dual (consola + archivo)
- **Tests** con pytest

## Estructura

```
├── app.py              # Dashboard Streamlit
├── main.py            # Orquestador ETL
├── etl.py             # Lógica ETL
├── db.py              # Módulo de base de datos
├── config.py         # Configuración
├── requirements.txt  # Dependencias
├── Dockerfile        # Imagen Docker
├── docker-compose.yml
├── tests/
│   └── test_etl.py   # Tests unitarios
├── pedidos.csv       # Datos de pedidos
└── lista_precios.xlsx # Catálogo de precios
```

## Uso

### Con Docker

```bash
docker-compose up --build
```

Acceder: http://localhost:8501

### Sin Docker

```bash
# Instalar dependencias
pip install -r requirements.txt

# Ejecutar ETL
python main.py

# Iniciar dashboard
streamlit run app.py
```

### Ejecutar tests

```bash
pytest tests/ -v
```

## Funcionalidades del Dashboard

- Filtros por RUC, Categoría, Fecha
- KPIs: Pedidos, Venta Total, Costo Total, Margen
- Gráfico de tendencia de ventas
- Tabla de pedidos filtrados
- Botón para ejecutar ETL desde el dashboard
- Pestaña historial de ejecuciones

## Tecnologías

- Python 3.11
- pandas, duckdb
- Streamlit, Plotly
- cryptography (Fernet)
- pytest