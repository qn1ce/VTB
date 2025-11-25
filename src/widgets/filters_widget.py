from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, 
                             QLabel, QSlider, QComboBox, QPushButton)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap
import os

class FiltersWidget(QWidget):
    def __init__(self, data_processor, parent=None):
        super().__init__(parent)
        self.data_processor = data_processor
        self.data = data_processor.processed_data if data_processor else None
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Добавляем логотип ВТБ
        self.add_logo(layout)
        
        # Группа фильтров
        filters_group = QGroupBox("🔧 Фильтры анализа")
        filters_layout = QVBoxLayout()
        
        if self.data is not None:
            # Фильтр по возрасту
            age_layout = QHBoxLayout()
            age_layout.addWidget(QLabel("Возраст:"))
            self.age_min_label = QLabel(str(int(self.data['age'].min())))
            self.age_max_label = QLabel(str(int(self.data['age'].max())))
            
            self.age_slider = QSlider(Qt.Horizontal)
            self.age_slider.setMinimum(int(self.data['age'].min()))
            self.age_slider.setMaximum(int(self.data['age'].max()))
            self.age_slider.setValue(int(self.data['age'].min()))
            self.age_slider.valueChanged.connect(self.update_age_label)
            
            age_layout.addWidget(self.age_min_label)
            age_layout.addWidget(self.age_slider)
            age_layout.addWidget(self.age_max_label)
            filters_layout.addLayout(age_layout)
            
            # Фильтр по региону
            region_layout = QHBoxLayout()
            region_layout.addWidget(QLabel("Регион:"))
            self.region_combo = QComboBox()
            self.region_combo.addItem("Все")
            self.region_combo.addItems(sorted(self.data['region'].unique()))
            region_layout.addWidget(self.region_combo)
            filters_layout.addLayout(region_layout)
            
            # Фильтр по типу клиента
            client_type_layout = QHBoxLayout()
            client_type_layout.addWidget(QLabel("Тип клиента:"))
            self.client_type_combo = QComboBox()
            self.client_type_combo.addItem("Все")
            self.client_type_combo.addItems(sorted(self.data['client_type'].unique()))
            client_type_layout.addWidget(self.client_type_combo)
            filters_layout.addLayout(client_type_layout)
            
            # Фильтр по доходу
            income_layout = QHBoxLayout()
            income_layout.addWidget(QLabel("Доход:"))
            self.income_min_label = QLabel(f"{int(self.data['monthly_income'].min()):,}")
            self.income_max_label = QLabel(f"{int(self.data['monthly_income'].max()):,}")
            
            self.income_slider = QSlider(Qt.Horizontal)
            self.income_slider.setMinimum(int(self.data['monthly_income'].min()))
            self.income_slider.setMaximum(int(self.data['monthly_income'].max()))
            self.income_slider.setValue(int(self.data['monthly_income'].min()))
            self.income_slider.valueChanged.connect(self.update_income_label)
            
            income_layout.addWidget(self.income_min_label)
            income_layout.addWidget(self.income_slider)
            income_layout.addWidget(self.income_max_label)
            filters_layout.addLayout(income_layout)
        else:
            filters_layout.addWidget(QLabel("Данные не загружены"))
        
        # Кнопка применения фильтров
        self.apply_btn = QPushButton("Применить фильтры")
        self.apply_btn.setStyleSheet("""
            QPushButton {
                background-color: #1e3a8a;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3b82f6;
            }
        """)
        filters_layout.addWidget(self.apply_btn)
        
        filters_group.setLayout(filters_layout)
        layout.addWidget(filters_group)
        
        # Добавляем отступ снизу
        layout.addStretch()
        
        self.setLayout(layout)
    
    def add_logo(self, layout):
        """Добавление логотипа ВТБ"""
        try:
            logo_path = os.path.join('assets', 'img', 'vtb_logo.png')
            if os.path.exists(logo_path):
                logo_label = QLabel()
                pixmap = QPixmap(logo_path)
                # Масштабируем логотип до разумного размера
                scaled_pixmap = pixmap.scaled(250, 80, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                logo_label.setPixmap(scaled_pixmap)
                logo_label.setAlignment(Qt.AlignCenter)
                logo_label.setStyleSheet("QLabel { padding: 10px; }")
                layout.addWidget(logo_label)
            else:
                # Текстовая замена если логотип не найден
                logo_text = QLabel("ВТБ БАНК")
                logo_text.setAlignment(Qt.AlignCenter)
                logo_text.setStyleSheet("""
                    QLabel {
                        font-size: 18px;
                        font-weight: bold;
                        color: #1e3a8a;
                        padding: 15px;
                        background-color: #f8f9fa;
                        border-radius: 8px;
                        margin: 5px;
                    }
                """)
                layout.addWidget(logo_text)
        except Exception as e:
            print(f"Не удалось загрузить логотип: {e}")
            # Запасной вариант
            logo_text = QLabel("ВТБ Аналитика")
            logo_text.setAlignment(Qt.AlignCenter)
            logo_text.setStyleSheet("font-size: 16px; font-weight: bold; color: #1e3a8a; padding: 10px;")
            layout.addWidget(logo_text)
    
    def update_age_label(self, value):
        self.age_min_label.setText(str(value))
    
    def update_income_label(self, value):
        self.income_min_label.setText(f"{value:,}")
    
    def get_filters(self):
        """Возвращает текущие значения фильтров"""
        if self.data is None:
            return {}
            
        return {
            'min_age': self.age_slider.value(),
            'max_age': int(self.data['age'].max()),
            'region': self.region_combo.currentText(),
            'client_type': self.client_type_combo.currentText(),
            'min_income': self.income_slider.value(),
            'max_income': int(self.data['monthly_income'].max())
        }