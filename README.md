# Dashboard Textil - Prueba Técnica

Proyecto de ETL y Dashboard para gestión de pedidos de una empresa textil peruana. Este proyecto forma parte de una evaluación técnica de Python para el nivel Básico, Intermedio y Avanzado.

## Descripción del Proyecto

El cliente es una empresa textile que necesita:
1. **Procesar pedidos** desde un archivo CSV
2. **Consolidar precios** desde un Excel
3. **Calcular comisiones y márgenes** de cada pedido
4. **Visualizar datos** en un dashboard interactivo

El sistema realiza un proceso ETL (Extract, Transform, Load) que:
- Extrae datos de pedidos (CSV) y precios (Excel)
- Limpia y valida los datos
- Calcula métricas (venta, costo, margen)
- Persiste en DuckDB
- Muestra dashboard en Streamlit

## Estructura del Proyecto

```
├── app.py                  # Dashboard Streamlit (interfaz)
├── main.py                # Orquestador ETL
├── etl.py                # Lógica de transformación
├── db.py                 # Módulo de base de datos (DuckDB)
├── config.py              # Configuración centralizada
├── requirements.txt       # Dependencias Python
├── Dockerfile            # Imagen Docker
├── docker-compose.yml    # Orquestación
├── .env                 # Variables de entorno
├── .env.example         # Plantilla de variables
├── tests/
│   └── test_etl.py      # Tests unitarios
├── pedidos.csv           # Datos de pedidos (50 registros)
├── lista_precios.xlsx   # Catálogo de precios
├── textil.duckdb        # Base de datos (auto-generado)
├── etl.log             # Log de ejecuciones
└── README.md           # Este archivo
```

## Tecnologías Usadas y Por Qué

| Tecnología | Uso | Por Qué |
|------------|-----|--------|
| **Python 3.11** | Lenguaje principal | Evaluación requerida |
| **pandas** | Manipulación de datos | Potencia para ETL y análisis |
| **DuckDB** | Base de datos analítica | Más rápido que SQLite para analytics embebido |
| **Streamlit** | Dashboard | fastest way to build data apps en Python |
| **Plotly** | Gráficos interactivos | Mejor visualización que matplotlib |
| **cryptography** | Encriptación Fernet | Bonus de seguridad |
| **pytest** | Testing | Bonus de tests |
| **Docker** | Contenedor | Despliegue reproducible |
| **python-dotenv** | Variables de entorno | Configuración sin código |

### ¿Por qué DuckDB en lugar de SQLite?

DuckDB es una base de datos analítica embebida que:
- ✅ Querys analíticas más rápidas (especialmente con GROUP BY)
- ✅ Mejora integración con pandas
- ✅ No requiere servidor (como SQLite)
- ✅ Formato columna optimizado para analytics

## Cómo Usar el Dashboard

### Opción 1: Con Docker 

```bash
# Construir y ejecutar
docker-compose up --build

# Acceder al dashboard
http://localhost:8501
```

### Opción 2: Sin Docker (local)

```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Ejecutar ETL (carga datos)
python main.py

# 3. Iniciar dashboard
streamlit run app.py

# Acceder al dashboard
http://localhost:8501
```

## Funcionalidades del Dashboard

### Pestaña Dashboard
- **KPIs**: Pedidos, Venta Total, Costo Total, Margen Total
- **Filtros**: RUC, Categoría, Fecha desde, Fecha hasta
- **Gráfico**: Tendencia de ventas por fecha
- **Tabla**: Detalle de pedidos filtrados

### Pestaña Historial ETL
- Muestra las ejecuciones del ETL
- Fecha, hora, registros cargados, estado

### Botón Ejecutar ETL
- Ejecuta el proceso ETL desde el dashboard
- Actualiza los datos automáticamente

## Proceso ETL (detalles)

### Pasos del ETL:
1. **Cargar** pedidos.csv y lista_precios.xlsx
2. **Limpiar** espacios, categorías, valores nulos
3. **Separar** campo Anexo en RUC y Empresa
4. **Validar** RUC (11 dígitos)
5. **Convertir** fechas y cantidades
6. **Merge** con precios
7. **Calcular** Total_Venta, Total_Costo, Margen
8. **Persistir** en DuckDB
9. **Registrar** en control_cargas

### Limpieza de datos:
- 50 registros originales
- -2 eliminados (sin Cantidad)
- -1 eliminado (RUC inválido)
- = **47 registros válidos**

## Tests

```bash
# Ejecutar tests
pytest tests/ -v

# Resultado esperado
# 9 passed, 4 warnings
```

Los tests cubren:
- Validación de RUC
- Limpieza de datos
- Cálculo de métricas
- Pipeline completo



## Variables de Entorno

```bash
# Configuración en .env
CSV_PATH=pedidos.csv
EXCEL_PATH=lista_precios.xlsx
DB_PATH=textil.duckdb
LOG_PATH=etl.log
FERNET_KEY=...  # Clave para encriptar RUC
```

## Zona Horaria

El sistema usa **America/Lima (UTC-5)** para todas las marcas de tiempo.


## Autor

Desarrollado como parte de la Prueba Técnica de Python.

## Licencia

MIT