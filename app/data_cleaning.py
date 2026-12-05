import pandas as pd
import numpy as np

RAW = "data/raw/inventario_raw.csv"
CLEAN = "data/processed/inventario_clean.csv"
COMPARACION = "data/processed/comparacion_antes_despues.csv"


def eliminar_duplicados(df):
    return df.drop_duplicates(subset="id_inventario", keep="first")


def normalizar_texto(df):
    df = df.copy()
    for col in ["producto", "categoria", "proveedor", "almacen"]:
        df[col] = df[col].astype("string").str.strip().str.title()
    return df


def normalizar_fechas(df):
    df = df.copy()
    s = df["fecha_ultimo_ingreso"].astype("string")
    iso = pd.to_datetime(s, format="%Y-%m-%d", errors="coerce")
    latino = pd.to_datetime(s, format="%d/%m/%Y", errors="coerce")
    df["fecha_ultimo_ingreso"] = iso.fillna(latino)
    return df


def tratar_invalidos(df):
    df = df.copy()
    df["stock_actual"] = pd.to_numeric(df["stock_actual"], errors="coerce")
    df["precio_costo"] = pd.to_numeric(df["precio_costo"], errors="coerce")
    df = df[(df["stock_actual"].isna()) | (df["stock_actual"] >= 0)]   # stock negativo = invalido
    df.loc[df["precio_costo"] <= 0, "precio_costo"] = np.nan           # costo 0 = invalido -> se imputa
    return df


def tratar_nulos(df):
    df = df.copy()
    df["stock_actual"] = df["stock_actual"].fillna(df.groupby("categoria")["stock_actual"].transform("median")).round()
    df["precio_costo"] = df["precio_costo"].fillna(df.groupby("producto")["precio_costo"].transform("median"))
    df["precio_costo"] = df["precio_costo"].fillna(df.groupby("categoria")["precio_costo"].transform("median")).round(2)
    df["proveedor"] = df["proveedor"].fillna("Sin Proveedor")
    df["stock_actual"] = df["stock_actual"].astype(int)
    return df


def transformar(df):
    """Cuatro transformaciones: columnas derivadas."""
    df = df.copy()
    df["valor_inventario"] = (df["stock_actual"] * df["precio_costo"]).round(2)           # T1
    df["margen_pct"] = ((df["precio_venta"] - df["precio_costo"]) / df["precio_costo"] * 100).round(1)  # T2
    df["mes_ingreso"] = df["fecha_ultimo_ingreso"].dt.month                                # T3
    df["estado_stock"] = np.select(                                                       # T4
        [df["stock_actual"] == 0,
         df["stock_actual"] <= df["stock_minimo"],
         df["stock_actual"] > df["stock_minimo"] * 5],
        ["Agotado", "Bajo", "Exceso"],
        default="Normal",
    )
    return df


def resumen(df, etapa):
    return {
        "etapa": etapa,
        "registros": len(df),
        "columnas": df.shape[1],
        "duplicados": int(df.duplicated(subset="id_inventario").sum()),
        "nulos_totales": int(df.isna().sum().sum()),
    }


def main():
    crudo = pd.read_csv(RAW)
    df = eliminar_duplicados(crudo)
    df = normalizar_texto(df)
    df = normalizar_fechas(df)
    df = tratar_invalidos(df)
    df = tratar_nulos(df)
    df = transformar(df)

    df.to_csv(CLEAN, index=False)
    comp = pd.DataFrame([resumen(crudo, "Original"), resumen(df, "Procesado")])
    comp.to_csv(COMPARACION, index=False)
    print(comp.to_string(index=False))
    print(f"\nArchivo limpio guardado en {CLEAN}")


if __name__ == "__main__":
    main()