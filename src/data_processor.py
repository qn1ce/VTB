import pandas as pd
import numpy as np
from datetime import datetime

class DataProcessor:
    def __init__(self, data):
        self.data = data
        self.processed_data = None
    
    def clean_data(self):
        """Очистка и предобработка данных"""
        df = self.data.copy()
        
        # Удаление дубликатов
        df = df.drop_duplicates()
        
        # Заполнение пропущенных значений (если есть)
        numeric_columns = ['monthly_income', 'account_balance', 'total_assets', 
                          'monthly_transactions', 'credit_score', 'products_count']
        
        for col in numeric_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
                df[col] = df[col].fillna(df[col].median())
        
        # Создание категорий по возрасту
        df['age_group'] = pd.cut(df['age'], 
                                bins=[0, 25, 35, 45, 55, 65, 100],
                                labels=['18-25', '26-35', '36-45', '46-55', '56-65', '65+'])
        
        # Создание категорий по доходу
        df['income_group'] = pd.cut(df['monthly_income'],
                                   bins=[0, 30000, 70000, 150000, 300000, float('inf')],
                                   labels=['<30k', '30-70k', '70-150k', '150-300k', '>300k'])
        
        self.processed_data = df
        return df
    
    def calculate_metrics(self):
        """Расчет ключевых метрик"""
        if self.processed_data is None:
            self.clean_data()
        
        df = self.processed_data
        
        metrics = {
            'total_clients': len(df),
            'avg_balance': df['account_balance'].mean(),
            'avg_income': df['monthly_income'].mean(),
            'avg_assets': df['total_assets'].mean(),
            'avg_transactions': df['monthly_transactions'].mean(),
            'avg_credit_score': df['credit_score'].mean(),
            'total_assets_sum': df['total_assets'].sum()
        }
        
        return metrics
    
    def get_top_clients(self, n=5, by='account_balance'):
        """Получение топ-N клиентов по указанному параметру"""
        if self.processed_data is None:
            self.clean_data()
        
        return self.processed_data.nlargest(n, by)[['client_id', 'age', 'region', 'client_type', by]]
    
    def get_regional_stats(self):
        """Статистика по регионам"""
        if self.processed_data is None:
            self.clean_data()
        
        regional_stats = self.processed_data.groupby('region').agg({
            'client_id': 'count',
            'monthly_income': 'mean',
            'account_balance': 'mean',
            'total_assets': 'mean',
            'credit_score': 'mean'
        }).round(2)
        
        regional_stats = regional_stats.rename(columns={
            'client_id': 'clients_count',
            'monthly_income': 'avg_income',
            'account_balance': 'avg_balance',
            'total_assets': 'avg_assets',
            'credit_score': 'avg_credit_score'
        })
        
        return regional_stats.sort_values('clients_count', ascending=False)
    
    def get_age_group_stats(self):
        """Статистика по возрастным группам с явным указанием observed=False"""
        if self.processed_data is None:
            self.clean_data()
        
        age_stats = self.processed_data.groupby('age_group', observed=False).agg({
            'monthly_income': 'mean',
            'account_balance': 'mean',
            'total_assets': 'mean'
        }).round(2)
        
        return age_stats