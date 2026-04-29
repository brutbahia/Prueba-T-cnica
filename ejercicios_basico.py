# Ejercicio 1: Cálculo de comisiones de vendedores

def calcular_comision(ventas):
    if ventas < 10000:
        comision = ventas * 0.05
    elif ventas <= 25000:
        comision = ventas * 0.08
    else:
        comision = ventas * 0.12

    bono = 500 if ventas > 50000 else 0
    return comision + bono

vendedores = {
    "Ana": 8500,
    "Luis": 18000,
    "Carla": 30000,
    "Marco": 55000
}

print("=== Ejercicio 1: Comisiones ===")
for nombre, ventas in vendedores.items():
    total = calcular_comision(ventas)
    print(f"{nombre}: Ventas S/ {ventas:,} -> Comision S/ {total:,.2f}")

# Ejercicio 2: Gestión de inventario

inventario = {
    "arroz": {"precio": 4.50, "stock": 120},
    "azucar": {"precio": 3.80, "stock": 85},
    "aceite": {"precio": 12.00, "stock": 40},
    "fideos": {"precio": 2.50, "stock": 200},
    "leche": {"precio": 5.20, "stock": 60}
}

print("\n=== Ejercicio 2: Inventario ===")
print(f"Aceite: precio S/ {inventario['aceite']['precio']}, stock: {inventario['aceite']['stock']}")

valor_total = sum(item["precio"] * item["stock"] for item in inventario.values())
print(f"Valor total del inventario: S/ {valor_total:,.2f}")

def hay_disponibilidad(producto, cantidad):
    return inventario[producto]["stock"] >= cantidad

print(f"¿Hay aceite disponible (50 uds)? {hay_disponibilidad('aceite', 50)}")

productos_bajos = [prod for prod, item in inventario.items() if item["stock"] < 70]
print(f"Productos por reponer (stock < 70): {productos_bajos}")

# Ejercicio 3: Análisis de ventas anuales

ventas_mensuales = [15000, 18500, 22000, 19500, 25000, 28000,
                   31000, 27500, 24000, 26500, 32000, 38000]

print("\n=== Ejercicio 3: Ventas Anuales ===")
primer_trimestre = ventas_mensuales[0:3]
print(f"Primer trimestre: {primer_trimestre}")

ultimo_trimestre = ventas_mensuales[9:12]
print(f"Último trimestre: {ultimo_trimestre}")

promedio = sum(ventas_mensuales) / len(ventas_mensuales)
print(f"Promedio anual: S/ {promedio:,.2f}")

meses_arriba = sum(1 for v in ventas_mensuales if v > promedio)
print(f"Meses por encima del promedio: {meses_arriba}")

def clasificar_mes(monto):
    if monto < 20000:
        return "Bajo"
    elif monto <= 30000:
        return "Regular"
    return "Alto"

nombres_mes = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
print("\nClasificación por mes:")
for mes, venta in zip(nombres_mes, ventas_mensuales):
    print(f"{mes}: S/ {venta:,} -> {clasificar_mes(venta)}")