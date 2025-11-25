import sys
import os
import pandas as pd
from PyQt5.QtWidgets import QApplication

# Добавляем путь к src в Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.main_window import MainWindow

def create_sample_data():
    """Создание примерных данных, если они отсутствуют"""
    data_dir = 'data'
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
    
    data_file = os.path.join(data_dir, 'clients.csv')
    if not os.path.exists(data_file):
        print("Создание примерных данных...")
        from data.generate_data import generate_clients_data
        df = generate_clients_data(100)
        df.to_csv(data_file, index=False, encoding='utf-8')
        print(f"Создан файл с данными: {data_file}")

def main():
    # Создаем примерные данные если нужно
    create_sample_data()
    
    app = QApplication(sys.argv)
    app.setApplicationName("ВТБ Аналитика")
    app.setApplicationVersion("1.0")
    
    # Создаем главное окно
    main_window = MainWindow()
    main_window.show()
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()