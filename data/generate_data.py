import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_clients_data(num_records=100):
    """Генерация фиктивных данных клиентов ВТБ"""
    
    np.random.seed(42)
    
    # Регионы России
    regions = ['Москва', 'Санкт-Петербург', 'Новосибирск', 'Екатеринбург', 'Казань', 
               'Нижний Новгород', 'Челябинск', 'Самара', 'Омск', 'Ростов-на-Дону']
    
    # Категории клиентов
    client_types = ['Физическое лицо', 'Малый бизнес', 'Премиум', 'Private Banking']
    
    data = []
    
    for i in range(num_records):
        age = np.random.randint(18, 80)
        region = np.random.choice(regions)
        client_type = np.random.choice(client_types, p=[0.6, 0.25, 0.1, 0.05])
        
        # Доход в зависимости от типа клиента и возраста
        if client_type == 'Физическое лицо':
            income = np.random.normal(50000, 15000)
        elif client_type == 'Малый бизнес':
            income = np.random.normal(150000, 50000)
        elif client_type == 'Премиум':
            income = np.random.normal(300000, 100000)
        else:  # Private Banking
            income = np.random.normal(1000000, 300000)
        
        income = max(20000, income)
        
        # Баланс счета (зависит от дохода)
        balance = np.random.normal(income * 3, income * 1.5)
        balance = max(1000, balance)
        
        # Активы
        assets = np.random.normal(balance * 2, balance)
        assets = max(5000, assets)
        
        # Количество транзакций в месяц
        transactions = np.random.poisson(25)
        
        # Кредитная история (score)
        credit_score = np.random.randint(300, 850)
        
        # Продукты банка
        products_count = np.random.randint(1, 8)
        
        # Дата регистрации (последние 5 лет)
        days_since_registration = np.random.randint(0, 1825)
        registration_date = datetime.now() - timedelta(days=days_since_registration)
        
        data.append({
            'client_id': i + 1000,
            'age': age,
            'region': region,
            'client_type': client_type,
            'monthly_income': round(income),
            'account_balance': round(balance),
            'total_assets': round(assets),
            'monthly_transactions': transactions,
            'credit_score': credit_score,
            'products_count': products_count,
            'registration_date': registration_date.strftime('%Y-%m-%d'),
            'years_with_bank': round(days_since_registration / 365, 1)
        })
    
    return pd.DataFrame(data)

if __name__ == "__main__":
    df = generate_clients_data(100)
    df.to_csv('clients.csv', index=False, encoding='utf-8')
    print("Данные сгенерированы и сохранены в clients.csv")
    print(f"Всего записей: {len(df)}")