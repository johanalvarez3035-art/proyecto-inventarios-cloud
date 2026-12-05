import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
N = 300

catalogo = {
    "Abarrotes": ["Arroz 1kg", "Frijol 1kg", "Aceite 1L", "Azucar 1kg", "Harina 1kg", "Atun lata", "Pasta 200g", "Sal 1kg"],
    "Bebidas": ["Refresco 600ml", "Agua 1L", "Jugo 1L", "Cafe soluble", "Leche 1L", "Te caja"],
    "Limpieza": ["Detergente 1kg", "Cloro 1L", "Jabon barra", "Suavizante 1L", "Limpiador multiusos"],
    "Papeleria": ["Cuaderno", "Lapiz caja", "Boligrafos pack", "Folder paquete", "Papel bond resma"],
    "Electronica": ["Cable USB", "Audifonos", "Memoria USB 32GB", "Pila AA pack", "Foco LED"],
}
rango_costo = {"Abarrotes": (15, 60), "Bebidas": (10, 45), "Limpieza": (18, 70),
               "Papeleria": (8, 90), "Electronica": (40, 300)}
efecto_cat = {"Abarrotes": 30, "Bebidas": 40, "Limpieza": 15, "Papeleria": 10, "Electronica": 0}
proveedores = ["Distribuidora Veracruz", "Mayoreo del Golfo", "Comercial Xalapa", "Suministros Coatepec"]
almacenes = ["Xalapa Centro", "Xalapa Norte", "Coatepec"]

categorias = rng.choice(list(catalogo), N)
productos = [rng.choice(catalogo[c]) for c in categorias]
costo = np.array([rng.uniform(*rango_costo[c]) for c in categorias]).round(2)
venta = (costo * rng.uniform(1.15, 1.6, N)).round(2)
stock_min = rng.integers(10, 61, N)
dias_reab = rng.integers(2, 16, N)
stock_act = rng.integers(0, 301, N)
demanda = (15 + 2.2 * stock_min - 1.5 * dias_reab - 0.1 * venta
           + np.array([efecto_cat[c] for c in categorias]) + rng.normal(0, 8, N))
demanda = np.clip(demanda, 1, None).round().astype(int)
fechas = pd.to_datetime("2026-01-01") + pd.to_timedelta(rng.integers(0, 335, N), unit="D")

df = pd.DataFrame({
    "id_inventario": [f"INV-{i:04d}" for i in range(1, N + 1)],
    "producto": productos,
    "categoria": categorias,
    "proveedor": rng.choice(proveedores, N),
    "almacen": rng.choice(almacenes, N),
    "stock_actual": stock_act,
    "stock_minimo": stock_min,
    "precio_costo": costo,
    "precio_venta": venta,
    "dias_reabasto": dias_reab,
    "fecha_ultimo_ingreso": fechas.strftime("%Y-%m-%d"),
    "demanda_mensual": demanda,
})

# ---- Errores intencionales ----
# 1) Formatos inconsistentes en categoria (mayusculas, minusculas, espacios)
idx = rng.choice(df.index, 25, replace=False)
df.loc[idx, "categoria"] = [rng.choice([c.upper(), c.lower(), f"  {c} "]) for c in df.loc[idx, "categoria"]]

# 2) Fechas en otro formato (dd/mm/yyyy)
idx = rng.choice(df.index, 30, replace=False)
df.loc[idx, "fecha_ultimo_ingreso"] = pd.to_datetime(df.loc[idx, "fecha_ultimo_ingreso"]).dt.strftime("%d/%m/%Y")

# 3) Valores nulos
for col, n in [("stock_actual", 10), ("proveedor", 12), ("precio_costo", 8)]:
    df[col] = df[col].astype(object)
    df.loc[rng.choice(df.index, n, replace=False), col] = np.nan

# 4) Registros invalidos (stock negativo, costo en cero)
df.loc[rng.choice(df.index, 6, replace=False), "stock_actual"] = -5
df.loc[rng.choice(df.index, 4, replace=False), "precio_costo"] = 0

# 5) Duplicados exactos
df = pd.concat([df, df.sample(20, random_state=1)], ignore_index=True)
df = df.sample(frac=1, random_state=7).reset_index(drop=True)

df.to_csv("data/raw/inventario_raw.csv", index=False)
print(f"Dataset crudo generado: {df.shape[0]} filas, {df.shape[1]} columnas")