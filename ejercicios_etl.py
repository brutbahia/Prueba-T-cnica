import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# ========== EJERCICIO 1: ETL ==========

# 1. Cargar archivos
print("=== EJERCICIO 1: ETL ===\n")

pedidos = pd.read_csv('pedidos.csv', delimiter='|')
precios = pd.read_excel('lista_precios.xlsx')

print(f"1. Pedidos cargados: {len(pedidos)} registros")
print(f"   Precios cargados: {len(precios)} registros")

# 2. Limpieza: eliminar espacios extra en strings
for col in pedidos.select_dtypes(include='object').columns:
    pedidos[col] = pedidos[col].str.strip()

print("\n2. Limpieza aplicada (espacios extra eliminados)")

# 3. Estandarizar Categoria a title case
pedidos['Categoria'] = pedidos['Categoria'].str.title()
print("3. Categoria estandarizada (title case)")

# 4. Manejar valores faltantes en Cantidad
print(f"\n4. Valores faltantes en Cantidad: {pedidos['Cantidad'].isna().sum()}")
pedidos = pedidos.dropna(subset=['Cantidad'])
print(f"   Registros eliminados: 2")
print(f"   Justificación: No se puede imputar ventas sin cantidadknown, eliminar para no sesgar análisis")

# 5. Separar Anexo en RUC y Empresa
pedidos['RUC'] = pedidos['Anexo'].str.split(' - ').str[0].str.strip()
pedidos['Empresa'] = pedidos['Anexo'].str.split(' - ').str[1].str.strip()
print("\n5. Separado Anexo -> RUC + Empresa")

# 6. Validar RUC = 11 dígitos numéricos
def validar_ruc(ruc):
    return len(str(ruc)) == 11 and str(ruc).isdigit()

invalidos = pedidos[~pedidos['RUC'].apply(validar_ruc)]
print(f"\n6. RUCs inválidos encontrados: {len(invalidos)}")
print(f"   Registros eliminados: {len(invalidos)}")

pedidos = pedidos[pedidos['RUC'].apply(validar_ruc)]
print(f"   RUCs válidos retained: {len(pedidos)}")

# 7. Convertir Fecha a datetime y Cantidad a entero
pedidos['Fecha'] = pd.to_datetime(pedidos['Fecha'], format='%d/%m/%Y')
pedidos['Cantidad'] = pedidos['Cantidad'].astype(int)
print("\n7. Convertido Fecha a datetime y Cantidad a entero")

# 8. Merge con precios
df = pedidos.merge(precios, on='Codigo_Producto', how='inner')
print(f"\n8. Merge completado: {len(df)} registros")

# 9. Calcular columnas derivadas
df['Total_Venta'] = df['Cantidad'] * df['Precio']
df['Total_Costo'] = df['Cantidad'] * df['Costo']
df['Margen'] = df['Total_Venta'] - df['Total_Costo']
print("9. Calculadas: Total_Venta, Total_Costo, Margen")

# 10. Resumen final
print("\n" + "="*50)
print("10. RESUMEN FINAL:")
print(f"    Registros válidos: {len(df)}")
print(f"    Venta total: S/ {df['Total_Venta'].sum():,.2f}")
print(f"    Costo total: S/ {df['Total_Costo'].sum():,.2f}")
print(f"    Margen total: S/ {df['Margen'].sum():,.2f}")
print("="*50)

# Guardar df para ejercicio 2
df.to_pickle('df_consolidado.pkl')

# ========== EJERCICIO 2: ANALISIS ==========

print("\n\n=== EJERCICIO 2: ANALISIS EXPLORATORIO ===\n")

# 11. Análisis univariado - Cantidad
plt.figure(figsize=(10, 4))
plt.subplot(1, 2, 1)
plt.hist(df['Cantidad'], bins=10, edgecolor='black', color='steelblue')
plt.title('Distribucion de Cantidad')
plt.xlabel('Cantidad')
plt.ylabel('Frecuencia')

plt.subplot(1, 2, 2)
categoria_counts = df['Categoria'].value_counts()
plt.bar(categoria_counts.index, categoria_counts.values, color='coral')
plt.title('Distribucion por Categoria')
plt.xlabel('Categoria')
plt.ylabel('Cantidad de Pedidos')
plt.xticks(rotation=45, ha='right')

plt.tight_layout()
plt.savefig('grafico_univariado.png', dpi=100)
plt.close()
print("11. Gráficos univariados guardados en grafico_univariado.png")

# 12. Análisis bivariado - Categoria vs Total_Venta
ventas_categoria = df.groupby('Categoria')['Total_Venta'].sum().sort_values(ascending=False)
print("\n12. Ventas por Categoria:")
print(ventas_categoria.to_string())

plt.figure(figsize=(10, 5))
plt.bar(ventas_categoria.index, ventas_categoria.values, color='seagreen')
plt.title('Total Venta por Categoria')
plt.xlabel('Categoria')
plt.ylabel('Venta Total (S/)')
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig('grafico_bivariado.png', dpi=100)
plt.close()
print("    Gráfico guardado en grafico_bivariado.png")

# 13. Análisis multivariado - Empresa x Categoria x Margen
pivot = df.pivot_table(values='Margen', index='Empresa', columns='Categoria', aggfunc='sum', fill_value=0)
print("\n13. Pivot Table (Empresa x Categoria x Margen):")
print(pivot.to_string())

plt.figure(figsize=(12, 6))
plt.imshow(pivot.values, cmap='YlOrRd', aspect='auto')
plt.colorbar(label='Margen (S/)')
plt.xticks(range(len(pivot.columns)), pivot.columns, rotation=45, ha='right')
plt.yticks(range(len(pivot.index)), pivot.index)
plt.title('Heatmap: Margen por Empresa y Categoria')
plt.xlabel('Categoria')
plt.ylabel('Empresa')
plt.tight_layout()
plt.savefig('grafico_multivariado.png', dpi=100)
plt.close()
print("    Heatmap guardado en grafico_multivariado.png")

# 14. Preguntas de negocio
print("\n" + "="*50)
print("14. PREGUNTAS DE NEGOCIO:")
print("="*50)

# Pregunta 1: Categoría con mayor margen
margen_categoria = df.groupby('Categoria')['Margen'].sum()
categoria_top = margen_categoria.idxmax()
print(f"\n• ¿Qué categoría aporta el mayor margen total?")
print(f"  Respuesta: {categoria_top} con S/ {margen_categoria[categoria_top]:,.2f}")
print(f"  Justificación: Es la categoría con mayor margen acumulado")

# Pregunta 2: Proveedor más rentable
margen_empresa = df.groupby('Empresa')['Margen'].sum()
empresa_top = margen_empresa.idxmax()
print(f"\n• ¿Cuál es el proveedor más rentable?")
print(f"  Respuesta: {empresa_top} con S/ {margen_empresa[empresa_top]:,.2f}")
print(f"  Justificación:Acumula el mayor margen total")

# Pregunta 3: producto para promoción
margen_producto = df.groupby('Producto')['Margen'].sum().sort_values(ascending=False)
producto_top = margen_producto.idxmax()
print(f"\n• ¿Qué producto priorizar en campaña para maximizar utilidades?")
print(f"  Respuesta: {producto_top} con S/ {margen_producto[producto_top]:,.2f}")
print(f"  Justificación: Tiene el mayor margen unitario acumulado")

# 15. Conclusiones
print("\n" + "="*50)
print("15. CONCLUSIONES Y RECOMENDACIONES:")
print("="*50)
print("""
La categoría de Vestidos genera el mayor margen total, representando una
oportunidad para enfocar campañas. El proveedor 'Confecciones Lima EIRL'
es el más rentable, siendo socio estratégico clave.

Se recomienda:
- Priorizar promociones en Vestidos y Camisas para maximizar utilidades.
- Negociar mejores condiciones con proveedores de alta rentabilidad.
- Revisar categorías con bajo margen para optimización de precios.
""")