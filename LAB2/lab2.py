import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier, AdaBoostClassifier
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix
import warnings
import os


warnings.filterwarnings("ignore")

class SpamClassifierExperiment:
    def __init__(self, data_path):
        self.data_path = data_path
        self.df = None
        self.vectorizer = None
        self.X = None
        self.y = None
        self.results = []
        self.classifiers = {
            "LogisticRegression": LogisticRegression(random_state=42, max_iter=1000),
            "KNeighbors": KNeighborsClassifier(),
            "SVC": SVC(probability=True, random_state=42),
            "RandomForest": RandomForestClassifier(random_state=42),
            "MultinomialNB": MultinomialNB(),
            "AdaBoost": AdaBoostClassifier(random_state=42)
        }

    def load_and_preprocess_data(self):
        try:
            self.df = pd.read_csv(self.data_path, encoding='latin-1')
        except:
            self.df = pd.read_csv(self.data_path, encoding='utf-8')
        
        self.df = self.df.iloc[:, :2]
        self.df.columns = ['label', 'text']
        
        self.df['target'] = self.df['label'].map({'spam': 1, 'ham': 0})
        
        self.df['length'] = self.df['text'].apply(len)
        
    def get_subsets(self):
        median_len = self.df['length'].median()
        short_texts = self.df[self.df['length'] < median_len]
        long_texts = self.df[self.df['length'] >= median_len]
        
        return {
            "Все ": self.df,
            "Короткие ": short_texts,
            "Длинные ": long_texts
        }

    def run_experiment(self):
        subsets = self.get_subsets()
        
        if not os.path.exists("LAB2/plots"):
            os.makedirs("LAB2/plots")

        for subset_name, subset_df in subsets.items():
            print(f"\n--- Обработка подмножества: {subset_name.strip()} ({len(subset_df)} записей) ---")
            
            vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=5000, min_df=2, max_df=0.8)
            X = vectorizer.fit_transform(subset_df['text'])
            y = subset_df['target'].values
            
            for name, clf in self.classifiers.items():
                cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
                
                scoring = ['accuracy', 'precision', 'recall', 'f1', 'roc_auc']
                scores = cross_validate(clf, X, y, cv=cv, scoring=scoring)
                
                result = {
                    "subset": subset_name,
                    "model": name,
                    "accuracy": np.mean(scores['test_accuracy']),
                    "precision": np.mean(scores['test_precision']),
                    "recall": np.mean(scores['test_recall']),
                    "f1": np.mean(scores['test_f1']),
                    "roc_auc": np.mean(scores['test_roc_auc'])
                }
                self.results.append(result)
                
                X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
                clf.fit(X_train, y_train)
                y_pred = clf.predict(X_test)
                
                print(f"{name: <20} | F1: {result['f1']:.4f} | ROC-AUC: {result['roc_auc']:.4f}", end="")
                
                self.plot_confusion_matrix(y_test, y_pred, name, subset_name)
                print(" | График сохранен")

    def plot_confusion_matrix(self, y_true, y_pred, model_name, subset_name):
        cm = confusion_matrix(y_true, y_pred)
        plt.figure(figsize=(6, 5))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=['Ham', 'Spam'], yticklabels=['Ham', 'Spam'])
        plt.title(f'Матрица ошибок: {model_name} ({subset_name})')
        plt.ylabel('Истинный класс')
        plt.xlabel('Предсказанный класс')
        
        safe_subset_name = subset_name.split(' ')[0] 
        filename = f"LAB2/plots/cm_{model_name}_{safe_subset_name}.png"
        plt.savefig(filename)
        plt.close()

    def print_summary(self):
        print("\n=== Сводная таблица результатов ===")
        summary_df = pd.DataFrame(self.results)
        print(summary_df[['subset', 'model', 'f1', 'roc_auc']].sort_values(by=['subset', 'f1'], ascending=[True, False]))

if __name__ == "__main__":
    experiment = SpamClassifierExperiment("LAB2/spam.csv")
    experiment.load_and_preprocess_data()
    experiment.run_experiment()
    experiment.print_summary()
