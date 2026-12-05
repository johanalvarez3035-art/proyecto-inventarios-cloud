from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data" / "processed" / "inventario_clean.csv"
MODELS = BASE / "models"
MODELS.mkdir(exist_ok=True)

CATEGORICAS = ["categoria", "almacen", "proveedor"]
NUMERICAS = ["stock_minimo", "precio_venta", "dias_reabasto"]
OBJETIVO = "demanda_mensual"


def main():
    df = pd.read_csv(DATA)
    X = df[CATEGORICAS + NUMERICAS]
    y = df[OBJETIVO]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    prep = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAS),
        ("num", StandardScaler(), NUMERICAS),
    ])

    candidatos = {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(n_estimators=200, random_state=42),
        "Gradient Boosting": GradientBoostingRegressor(random_state=42),
    }

    resultados, pipelines = [], {}
    for nombre, algoritmo in candidatos.items():
        pipe = Pipeline([("prep", prep), ("modelo", algoritmo)])
        pipe.fit(X_train, y_train)
        pred = pipe.predict(X_test)
        resultados.append({
            "modelo": nombre,
            "MAE": round(mean_absolute_error(y_test, pred), 2),
            "RMSE": round(float(np.sqrt(mean_squared_error(y_test, pred))), 2),
            "R2": round(r2_score(y_test, pred), 4),
        })
        pipelines[nombre] = pipe

    tabla = pd.DataFrame(resultados).sort_values("R2", ascending=False).reset_index(drop=True)
    mejor = tabla.loc[0, "modelo"]
    tabla.to_csv(MODELS / "comparacion_modelos.csv", index=False)
    joblib.dump(pipelines[mejor], MODELS / "mejor_modelo.joblib")

    print(tabla.to_string(index=False))
    print(f"\nMejor modelo: {mejor} (guardado en models/mejor_modelo.joblib)")


if __name__ == "__main__":
    main()