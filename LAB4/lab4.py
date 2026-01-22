import pandas as pd
import numpy as np
from sklearn.cluster import KMeans, AgglomerativeClustering, MeanShift, MiniBatchKMeans, estimate_bandwidth
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, calinski_harabasz_score, davies_bouldin_score
from sklearn.decomposition import PCA
import matplotlib.pyplot as plt
import warnings
import time
import seaborn as sns

warnings.filterwarnings('ignore')


class ClusteringAnalyzer:
    def __init__(self):
        self.results = {}

        self.sample_size = 20000 
        self.models = {}

    def init_models(self, X):
        bandwidth = estimate_bandwidth(X, quantile=0.2, n_samples=3000)
        
        self.models = {
            'KMeans': KMeans(n_clusters=8, random_state=42, n_init=10),
            'MiniBatchKMeans': MiniBatchKMeans(n_clusters=8, random_state=42, n_init=10),
            'Agglomerative': AgglomerativeClustering(n_clusters=8),
            'GaussianMixture': GaussianMixture(n_components=8, random_state=42),
            'MeanShift': MeanShift(bandwidth=bandwidth, bin_seeding=True)
        }

    def load_data(self):
        try:
            data = pd.read_csv('dataset.csv')
        except FileNotFoundError:
            print("Файл dataset.csv не найден!")
            return None
            
        print(f"Загружены данные Spotify: {data.shape}")
        
        if 'track_id' in data.columns:
            data = data.drop_duplicates(subset=['track_id'])
            
        if len(data) > self.sample_size:
            print(f"\nДатасет слишком большой ({len(data)} строк). Берем случайную выборку из {self.sample_size} записей для анализа.")
            data = data.sample(n=self.sample_size, random_state=42)
            
        print("\nОбзор датасета:")
        print(f"Всего записей в обработке: {len(data)}")
        print("\nТипы столбцов:")
        print(data.dtypes.head())
        print("\nПропущенные значения по столбцам:")
        print(data.isnull().sum()[data.isnull().sum() > 0])
        return data

    def plot_correlation_matrix(self, data):
        """Строит тепловую карту корреляции признаков"""
        plt.figure(figsize=(10, 8))
        correlation = data.corr()
        sns.heatmap(correlation, annot=True, cmap='coolwarm', fmt=".2f", linewidths=0.5)
        plt.title('Матрица корреляции признаков', fontsize=14)
        plt.tight_layout()
        plt.savefig('correlation_matrix.png')
        print("Матрица корреляции сохранена в correlation_matrix.png")
        plt.close()

    def prepare_features(self, data):
        data = data.copy()
        print("\nПодготовка признаков для кластеризации...")

        feature_cols = [
            'danceability', 'energy', 'loudness', 'speechiness', 
            'acousticness', 'instrumentalness', 'liveness', 'valence', 'tempo'
        ]
        
        available_cols = [col for col in feature_cols if col in data.columns]
        
        if not available_cols:
            print("Подходящие признаки для кластеризации не найдены!")
            return None

        features = data[available_cols].copy()
        print(f"\nИспользуемые признаки: {available_cols}")

        self.plot_correlation_matrix(features)

        for col in features.columns:
            if features[col].isnull().sum() > 0:
                features[col] = features[col].fillna(features[col].median())
                print(f"Пропущенные значения в {col} заполнены медианой")

        scaler = StandardScaler()
        scaled_features = scaler.fit_transform(features)
        
        pca = PCA(n_components=0.95)
        pca_features = pca.fit_transform(scaled_features)
        
        return pd.DataFrame(pca_features)

    def evaluate_clustering(self, model, X, model_name):
        start_time = time.time()
        
        X_clean = np.nan_to_num(X.values, nan=0.0, posinf=0.0, neginf=0.0)

        if hasattr(model, 'fit_predict'):
            labels = model.fit_predict(X_clean)
        else:
            model.fit(X_clean)
            labels = model.predict(X_clean)

        train_time = time.time() - start_time
        unique_labels = np.unique(labels)
        
        if -1 in unique_labels:
            n_clusters = len(unique_labels) - 1
            n_noise = np.sum(labels == -1)
            cluster_info = f"{n_clusters} кластеров, {n_noise} шум"
        else:
            n_clusters = len(unique_labels)
            cluster_info = f"{n_clusters} кластеров"

        if n_clusters > 1 and len(unique_labels) > 1:
            silhouette = silhouette_score(X_clean, labels)
            calinski = calinski_harabasz_score(X_clean, labels)
            davies = davies_bouldin_score(X_clean, labels)
        else:
            silhouette = -1
            calinski = -1
            davies = -1

        metrics = {
            'n_clusters': cluster_info,
            'Silhouette': silhouette,
            'Calinski_Harabasz': calinski,
            'Davies_Bouldin': davies,
            'Train_Time': train_time
        }
        self.results[model_name] = metrics
        
        print(f"  -> Выполнено за {train_time:.2f} сек. ({cluster_info}, Sil={silhouette:.4f})")

        return labels

    def plot_clusters_2d(self, X, labels, model_name):
        try:
            X_clean = np.nan_to_num(X.values, nan=0.0, posinf=0.0, neginf=0.0)
            
            pca = PCA(n_components=2)
            X_pca = pca.fit_transform(X_clean)
            explained_var = pca.explained_variance_ratio_
            
            plt.figure(figsize=(10, 6))
            scatter = plt.scatter(X_pca[:, 0], X_pca[:, 1], c=labels, cmap='viridis', s=20, alpha=0.6)
            plt.colorbar(scatter, label='ID кластера')
            plt.title(f'Кластеры {model_name} (PCA)', fontsize=14)
            plt.xlabel(f'PC1 ({explained_var[0]:.1%})')
            plt.ylabel(f'PC2 ({explained_var[1]:.1%})')
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            
            filename = f"cluster_{model_name.lower()}.png"
            plt.savefig(filename)
            print(f"График сохранен в {filename}")
            
            plt.close() 
        except Exception as e:
            print(f"Ошибка при построении графика {model_name}: {str(e)}")

    def _create_comparison_plots(self, results_df):
        """Создает графики сравнения метрик (как в примере)"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('Сравнение алгоритмов кластеризации', fontsize=16, fontweight='bold')

        metrics = [
            ('Silhouette', 'Индекс силуэта (чем выше, тем лучше)', 'skyblue'),
            ('Calinski_Harabasz', 'Индекс Калинского-Харабаша', 'lightgreen'),
            ('Davies_Bouldin', 'Индекс Дэвиса-Болдуина (чем ниже, тем лучше)', 'salmon'),
            ('Train_Time', 'Время обучения (сек)', 'gold')
        ]

        for i, (metric, title, color) in enumerate(metrics):
            ax = axes[i // 2, i % 2]
            
            values = results_df[metric].sort_values(ascending=(metric == 'Davies_Bouldin'))
            
            if not values.isna().all():
                values.plot(kind='barh', ax=ax, color=color, edgecolor='black')
                ax.set_title(title, fontsize=12, fontweight='bold')
                ax.grid(axis='x', alpha=0.3)
                
                for j, v in enumerate(values):
                    if not pd.isna(v):
                        ax.text(v, j, f' {v:.2f}', va='center', fontweight='bold')

        plt.tight_layout(rect=[0, 0, 1, 0.96])
        plt.savefig('comparison_metrics.png')
        print("График сравнения метрик сохранен в comparison_metrics.png")
        plt.close()

    def compare_models(self):
        results_df = pd.DataFrame(self.results).T
        print("\n" + "="*80)
        print("СРАВНИТЕЛЬНЫЕ РЕЗУЛЬТАТЫ КЛАСТЕРИЗАЦИИ")
        print("="*80)
        
        results_df = results_df.sort_values('Silhouette', ascending=False)

        pd.set_option('display.max_columns', None)
        pd.set_option('display.width', 1000)
        
        display_df = results_df.copy()
        display_df.columns = ['Кластеры', 'Silhouette', 'Calinski-H', 'Davies-B', 'Время (с)']
        
        print(display_df.to_string(float_format=lambda x: "{:.4f}".format(x)))
        print("="*80)
            
        self._create_comparison_plots(results_df)

        return results_df

def main():
    analyzer = ClusteringAnalyzer()
    data = analyzer.load_data()
    
    if data is None:
        return

    X = analyzer.prepare_features(data)
    
    if X is None:
        return
        
    analyzer.init_models(X)

    print("\nЗАПУСК АЛГОРИТМОВ КЛАСТЕРИЗАЦИИ")

    for model_name, model in analyzer.models.items():
        print(f"Обработка: {model_name}")
        labels = analyzer.evaluate_clustering(model, X, model_name)
        if labels is not None:
            analyzer.plot_clusters_2d(X, labels, model_name)

    print("\nИТОГОВЫЙ АНАЛИЗ")
    analyzer.compare_models()

if __name__ == "__main__":
    main()
