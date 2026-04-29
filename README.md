# Dashboard Textil - Prueba Técnica

Proyecto de ETL y Dashboard para gestión de pedidos de una empresa textil peruana. Este proyecto forma parte de una evaluación técnica de Python para el nivel Básico, Intermedio y Avanzado.

## Descripción del Proyecto

El cliente es una empresa textil que necesita:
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

## Archivos por Nivel

### Nivel Básico
| Archivo | Descripción |
|---------|-------------|
| `ejercicios_basico.py` | 5 ejercicios de lógica de programación (suma, conversión, par/impar, mayor, Fibonacci) |
| `01 - Aplicación Practica (Básico).pdf` | Enunciados del nivel básico |

### Nivel Intermedio
| Archivo | Descripción |
|---------|-------------|
| `ejercicios_etl.py` | ETL + análisis exploratorio con pandas |
| `pedidos.csv` | 50 registros de pedidos (delimitado por `\|`) |
| `lista_precios.xlsx` | Catálogo de productos con precio y costo |
| `grafico_univariado.png` | Distribución de Cantidad y Categoría |
| `grafico_bivariado.png` | Ventas por Categoría |
| `grafico_multivariado.png` | Heatmap Empresa × Categoría × Margen |
| `02 - Aplicación Practica (Intermedio).pdf` | Enunciados del nivel intermedio |

### Nivel Avanzado
| Archivo | Descripción |
|---------|-------------|
| `app.py` | Dashboard Streamlit (interfaz) |
| `main.py` | Orquestador ETL |
| `etl.py` | Lógica de transformación |
| `db.py` | Módulo de base de datos (DuckDB) |
| `config.py` | Configuración centralizada |
| `tests/test_etl.py` | Tests unitarios con pytest |
| `Dockerfile` | Imagen Docker |
| `docker-compose.yml` | Orquestación |
| `03 - Aplicación Practica (Avanzado).pdf` | Enunciados del nivel avanzado |

## Capturas de Pantalla

### Gráfico Univariado - Distribución de Cantidad y Categoría
![Gráfico Univariado](grafico_univariado.png)

### Gráfico Bivariado - Ventas por Categoría
![Gráfico Bivariado](grafico_bivariado.png)

### Gráfico Multivariado - Heatmap Empresa × Categoría × Margen
![Gráfico Multivariado](grafico_multivariado.png)

## Estructura Completa del Proyecto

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
│   └── test_etl.py      # Tests unitarios (9 tests)
├── pedidos.csv           # Datos de pedidos (50 registros)
├── lista_precios.xlsx   # Catálogo de precios (18 productos)
├── textil.duckdb        # Base de datos (auto-generado)
├── etl.log             # Log de ejecuciones
├── grafico_univariado.png   # Gráfico análisis univariado
├── grafico_bivariado.png    # Gráfico análisis bivariado
├── grafico_multivariado.png # Gráfico análisis multivariado
├── ejercicios_basico.py     # Ejercicios nivel básico
├── ejercicios_etl.py        # Ejercicios nivel intermedio
├── 01 - Aplicación Practica (Básico).pdf
├── 02 - Aplicación Practica (Intermedio).pdf
├── 03 - Aplicación Practica (Avanzado).pdf
└── README.md           # Este archivo
```

## Tecnologías Usadas y Por Qué

| Tecnología | Uso | Por Qué |
|------------|-----|--------|
| **Python 3.11** | Lenguaje principal | Evaluación requerida |
| **pandas** | Manipulación de datos | Potencia para ETL y análisis |
| **DuckDB** | Base de datos analítica | Más rápido que SQLite para analytics embebido |
| **Streamlit** | Dashboard | Fastest way to build data apps en Python |
| **Plotly** | Gráficos interactivos | Mejor visualización que matplotlib |
| **cryptography** | Encriptación Fernet | Bonus de seguridad (+2 pts) |
| **pytest** | Testing | Bonus de tests (+3 pts) |
| **Docker** | Contenedor | Despliegue reproducible |
| **python-dotenv** | Variables de entorno | Configuración sin código |

### ¿Por qué DuckDB en lugar de SQLite?

DuckDB es una base de datos analítica embebida que:
- ✅ Querys analíticas más rápidas (especialmente con GROUP BY)
- ✅ Mejora integración con pandas
- ✅ No requiere servidor (como SQLite)
- ✅ Formato columna optimizado para analytics

## Cómo Usar el Proyecto

### Opción 1: Docker (Recomendado)

```bash
# Construir y ejecutar
docker-compose up --build

# Acceder al dashboard
http://localhost:8501
```

### Opción 2: Sin Docker (Local)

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
- Fecha, hora (zona horaria Lima), registros cargados, estado

### Botón Ejecutar ETL
- Ejecuta el proceso ETL desde el dashboard
- Actualiza los datos automáticamente

## Proceso ETL (Detalles)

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
- Validación de RUC (5 tests)
- Limpieza de datos (3 tests)
- Pipeline completo (1 test)

## Bonus Implementados (+10 pts)

| Bonus | Puntos | Estado |
|-------|-------|--------|
| Tabla de control de cargas | +3 pts | ✅ Registra cada ejecución |
| Encriptación Fernet del RUC | +2 pts | ✅ Cifrado al persistir |
| Type hints y docstrings | +2 pts | ✅ Comentados |
| Tests con pytest | +3 pts | ✅ 9 tests passing |
| **Total** | **+10 pts** | ✅ |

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

## Resultados Obtenidos

| Métrica | Valor |
|---------|-------|
| Registros válidos | 47 |
| Venta total | S/ 154,918.19 |
| Costo total | S/ 92,035.22 |
| Margen total | S/ 62,882.97 |
| Categoría mayor margen | Vestidos (S/ 16,932.74) |
| Proveedor más rentable | Confecciones Lima EIRL (S/ 16,069.07) |
| Tests | 9 passed |

### Ventas por Categoría (Top 3)
| Categoría | Venta Total |
|-----------|-------------|
| Vestidos | S/ 40,317.20 |
| Sacos | S/ 29,402.34 |
| Casacas | S/ 28,483.90 |

## Autor

Desarrollado como parte de la Prueba Técnica de Python para Aúrica S.A.C.

## Licencia

MIT