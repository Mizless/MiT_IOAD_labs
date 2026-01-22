import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression, ElasticNet
from sklearn.svm import SVR
from sklearn.neighbors import KNeighborsRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score, explained_variance_score
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
import matplotlib.pyplot as plt
import warnings
import time

warnings.filterwarnings('ignore')


class AirQualityAnalyzer:
    def __init__(self):
        self.results = {}
        self.models = {
            'LinearRegression': LinearRegression(),
            'ElasticNet': ElasticNet(alpha=0.1, l1_ratio=0.5, random_state=42),
            'SVR': SVR(kernel='rbf', C=100, epsilon=0.1),
            'RandomForest': RandomForestRegressor(
                n_estimators=100,
                max_depth=20,
                random_state=42,
                n_jobs=-1
            ),
            'GradientBoosting': GradientBoostingRegressor(
                n_estimators=100,
                learning_rate=0.1,
                max_depth=6,
                random_state=42
            ),
            'KNeighbors': KNeighborsRegressor(n_neighbors=5)
        }

    def load_data(self):
        try:
            data = pd.read_csv('AirQuality.csv', sep=';', decimal=',')
            
            data = data.dropna(axis=1, how='all')
            
            print(f"Загружено строк: {data.shape[0]}")
            return data
        except FileNotFoundError:
            print("Файл AirQuality.csv не найден.")
            return None

    def prepare_features(self, data, target_column='C6H6(GT)'):
        if target_column not in data.columns:
            print(f"Ошибка: Колонка {target_column} не найдена")
            return None, None, None, None

        data.replace(-200, np.nan, inplace=True)

        data = data.dropna(subset=[target_column])
        
        if 'Time' in data.columns:
            data['Hour'] = data['Time'].astype(str).apply(lambda x: int(x.split('.')[0]) if '.' in x else 0)
        

        cols_to_drop = ['Date', 'Time', target_column, 'PT08.S2(NMHC)']
        

        gt_cols = [col for col in data.columns if '(GT)' in col and col != target_column]
        cols_to_drop.extend(gt_cols)
        
        features_df = data.drop(columns=cols_to_drop, errors='ignore')
        target = data[target_column]

        imputer = SimpleImputer(strategy='median')
        features_imputed = imputer.fit_transform(features_df)
        features_imputed = pd.DataFrame(features_imputed, columns=features_df.columns)

        scaler = StandardScaler()
        features_scaled = scaler.fit_transform(features_imputed)
        features_final = pd.DataFrame(features_scaled, columns=features_df.columns)

        X_train, X_test, y_train, y_test = train_test_split(
            features_final, target, test_size=0.3, random_state=42, shuffle=True
        )

        print(f"Обучающая выборка: {X_train.shape}")
        print(f"Тестовая выборка: {X_test.shape}")

        return X_train, X_test, y_train, y_test

    def evaluate_model(self, model, X_train, X_test, y_train, y_test, model_name):
        start_time = time.time()

        try:
            model.fit(X_train, y_train)
            train_time = time.time() - start_time

            y_pred = model.predict(X_test)

            metrics = {
                'MSE': mean_squared_error(y_test, y_pred),
                'RMSE': np.sqrt(mean_squared_error(y_test, y_pred)),
                'MAE': mean_absolute_error(y_test, y_pred),
                'R2': r2_score(y_test, y_pred),
                'Explained_Variance': explained_variance_score(y_test, y_pred),
                'Train_Time': train_time
            }

            cv_scores = cross_val_score(model, X_train, y_train, cv=3, scoring='r2')
            metrics['CV_R2_Mean'] = cv_scores.mean()
            metrics['CV_R2_Std'] = cv_scores.std()

            self.results[model_name] = metrics

            print(f"\n{model_name}:")
            print(f"R2: {metrics['R2']:.4f} | RMSE: {metrics['RMSE']:.4f}")
            print(f"Время обучения: {metrics['Train_Time']:.4f}с")
            print(f"Кросс-валидация R2: {metrics['CV_R2_Mean']:.4f} (±{metrics['CV_R2_Std']:.4f})")

            return metrics, y_pred

        except Exception as e:
            print(f"Ошибка в {model_name}: {str(e)}")
            return None, None

    def plot_predictions(self, y_true, y_pred, model_name):
        plt.figure(figsize=(12, 4))

        plt.subplot(1, 2, 1)
        plt.scatter(y_true, y_pred, alpha=0.5, s=20)
        min_val = min(y_true.min(), y_pred.min())
        max_val = max(y_true.max(), y_pred.max())
        plt.plot([min_val, max_val], [min_val, max_val], 'r--', lw=2)
        plt.xlabel('Истинные значения')
        plt.ylabel('Предсказания')
        plt.title(f'{model_name}\nПредсказания vs Истинные значения')

        plt.subplot(1, 2, 2)
        residuals = y_true - y_pred
        plt.scatter(y_pred, residuals, alpha=0.5, s=20)
        plt.axhline(y=0, color='r', linestyle='--')
        plt.xlabel('Предсказания')
        plt.ylabel('Остатки')
        plt.title('Диаграмма остатков')

        plt.tight_layout()
        plt.show()

    def plot_feature_importance(self, model, feature_names, model_name, X_test, y_test, top_n=10):
        importances = None
        
        if hasattr(model, 'feature_importances_'):
            importances = model.feature_importances_
        elif hasattr(model, 'coef_'):
            importances = np.abs(model.coef_)
        else:
            result = permutation_importance(model, X_test, y_test, n_repeats=5, random_state=42, n_jobs=-1)
            importances = result.importances_mean

        if importances is not None:
            indices = np.argsort(importances)[-top_n:]

            plt.figure(figsize=(10, 6))
            plt.barh(range(len(indices)), importances[indices])
            plt.yticks(range(len(indices)), [feature_names[i] for i in indices])
            plt.xlabel('Важность признака')
            plt.title(f'Топ-{top_n} важных признаков: {model_name}')
            plt.tight_layout()
            plt.show()

    def compare_models(self):
        if not self.results:
            return None

        results_df = pd.DataFrame(self.results).T
        results_df = results_df.sort_values('R2', ascending=False)

        print("\nСРАВНЕНИЕ МОДЕЛЕЙ")
        print("-" * 100)
        print(f"{'Модель':<20} | {'R2':<10} | {'RMSE':<10} | {'MAE':<10} | {'Время (с)':<10}")
        print("-" * 100)

        for model_name in results_df.index:
            row = results_df.loc[model_name]
            print(f"{model_name:<20} | {row['R2']:<10.4f} | {row['RMSE']:<10.4f} | {row['MAE']:<10.4f} | {row['Train_Time']:<10.4f}")

        plt.figure(figsize=(15, 10))

        plt.subplot(2, 2, 1)
        results_df['R2'].sort_values().plot(kind='barh', color='skyblue')
        plt.title('Сравнение R² score')
        plt.xlabel('R²')

        plt.subplot(2, 2, 2)
        results_df['RMSE'].sort_values(ascending=False).plot(kind='barh', color='lightcoral')
        plt.title('Сравнение RMSE')
        plt.xlabel('RMSE')

        plt.subplot(2, 2, 3)
        results_df['Train_Time'].sort_values().plot(kind='barh', color='lightgreen')
        plt.title('Время обучения моделей')
        plt.xlabel('Время (секунды)')

        plt.subplot(2, 2, 4)
        results_df['CV_R2_Mean'].sort_values().plot(kind='barh', color='gold')
        plt.title('R² кросс-валидации')
        plt.xlabel('R²')

        plt.tight_layout()
        plt.show()

        return results_df


def main():
    analyzer = AirQualityAnalyzer()

    print("--- Исследование данных качества воздуха ---")
    data = analyzer.load_data()

    if data is None:
        return

    target = 'C6H6(GT)'
    print(f"\nЦелевая переменная: {target}")
    
    X_train, X_test, y_train, y_test = analyzer.prepare_features(data, target_column=target)

    if X_train is None:
        return

    print("\nОбучение и оценка моделей:")

    for model_name, model in analyzer.models.items():
        metrics, y_pred = analyzer.evaluate_model(
            model, X_train, X_test, y_train, y_test, model_name
        )

        if model_name == 'SVR':
            analyzer.plot_predictions(y_test, y_pred, model_name)
            analyzer.plot_feature_importance(model, X_train.columns.tolist(), model_name, X_test, y_test)

    results_df = analyzer.compare_models()

    if results_df is not None:
        best_model_name = results_df.index[0]
        best_model_metrics = results_df.iloc[0]

        print(f"\nЛУЧШАЯ МОДЕЛЬ: {best_model_name}")
        print(f"R2: {best_model_metrics['R2']:.4f}")
        print(f"RMSE: {best_model_metrics['RMSE']:.4f}")


if __name__ == "__main__":
    main()
