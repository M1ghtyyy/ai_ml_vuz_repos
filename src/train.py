import os
import joblib
import pandas as pd
import numpy as np
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score, roc_auc_score
from catboost import CatBoostRegressor
from src.data_utils import load_datasets, preprocess

def main():
    paths = [
        'datasets/dataset.csv',
        'datasets/personals/dataset_ivanov.csv'
    ]

    # Загружаем и объединяем данные
    df = load_datasets(paths)
    X, y, _ = preprocess(df)

    # Отбрасываем пропуски
    mask = ~y.isna()
    X = X[mask]
    y = y[mask]

    # Создаем регрессионную модель CatBoost
    model = CatBoostRegressor(
        iterations=1000,
        depth=8,
        learning_rate=0.05,
        loss_function='RMSE',
        early_stopping_rounds=50,
        verbose=100
    )

    # Pipeline с предобработкой
    pipeline = Pipeline([
        ('imputer', SimpleImputer(strategy='median')),
        ('model', model)
    ])

    # Обучаем модель на всех данных
    pipeline.fit(X, y)

    # Предсказания
    pred_prob = pipeline.predict(X)             # значения от 0 до 100
    pred_class = (pred_prob > 50).astype(int)   # бинаризация по порогу

    # Метрики для регрессии
    mse = mean_squared_error(y, pred_prob)
    rmse = np.sqrt(mse)
    mae = mean_absolute_error(y, pred_prob)
    r2 = r2_score(y, pred_prob)

    print(f"RMSE: {rmse:.4f}")
    print(f"MAE: {mae:.4f}")
    print(f"R2: {r2:.4f}")

    # Метрика для бинарного класса
    roc_auc = roc_auc_score((y > 50).astype(int), pred_prob)
    print(f"ROC-AUC (binarized >50): {roc_auc:.4f}")

    # Сохраняем модель
    os.makedirs('models', exist_ok=True)
    joblib.dump(pipeline, 'models/catboost_pipeline.joblib')
    print("Model saved to models/catboost_pipeline.joblib")

    # Сохраняем предсказания в CSV
    results = X.copy()
    results['pred_class'] = pred_class
    results['pred_prob'] = pred_prob
    results.to_csv('predictions.csv', index=False)
    print("Predictions saved to predictions.csv")
    print(results.head(10))

if __name__ == '__main__':
    main()
