from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTabWidget, 
                             QGroupBox, QScrollArea, QLabel)
from PyQt5.QtCore import Qt
from src.visualizations import Visualizations

class ChartsWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.visualizations = Visualizations()
        self.current_charts = []
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Создаем область прокрутки для графиков
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        
        # Контейнер для графиков
        self.charts_container = QWidget()
        self.charts_layout = QVBoxLayout(self.charts_container)
        
        # Группа графиков
        charts_group = QGroupBox("📊 Визуализация данных")
        charts_group_layout = QVBoxLayout()
        
        # Создаем вкладки для разных категорий графиков
        self.tabs = QTabWidget()
        
        # Вкладка основных графиков
        self.basic_tab = QWidget()
        self.basic_layout = QVBoxLayout(self.basic_tab)
        
        # Вкладка регионального анализа
        self.regional_tab = QWidget()
        self.regional_layout = QVBoxLayout(self.regional_tab)
        
        # Вкладка корреляционного анализа
        self.correlation_tab = QWidget()
        self.correlation_layout = QVBoxLayout(self.correlation_tab)
        
        # Вкладка дополнительного анализа
        self.additional_tab = QWidget()
        self.additional_layout = QVBoxLayout(self.additional_tab)
        
        self.tabs.addTab(self.basic_tab, "Основные графики")
        self.tabs.addTab(self.regional_tab, "Региональный анализ")
        self.tabs.addTab(self.correlation_tab, "Корреляции")
        self.tabs.addTab(self.additional_tab, "Дополнительно")
        
        charts_group_layout.addWidget(self.tabs)
        charts_group.setLayout(charts_group_layout)
        
        self.charts_layout.addWidget(charts_group)
        scroll.setWidget(self.charts_container)
        layout.addWidget(scroll)
        
        self.setLayout(layout)
    
    def update_charts(self, filtered_df):
        """Обновляет все графики с новыми данными"""
        self.clear_charts()
        
        if filtered_df.empty:
            # Показываем сообщение, если нет данных
            no_data_label = QLabel("Нет данных для отображения. Попробуйте изменить фильтры.")
            no_data_label.setAlignment(Qt.AlignCenter)
            self.basic_layout.addWidget(no_data_label)
            return
        
        try:
            # Основные графики
            income_chart = self.visualizations.create_income_distribution(filtered_df)
            balance_chart = self.visualizations.create_balance_by_age(filtered_df)
            client_type_chart = self.visualizations.create_client_type_analysis(filtered_df)
            age_chart = self.visualizations.create_age_distribution(filtered_df)
            
            self.basic_layout.addWidget(income_chart)
            self.basic_layout.addWidget(balance_chart)
            self.basic_layout.addWidget(client_type_chart)
            self.basic_layout.addWidget(age_chart)
            
            # Региональный анализ
            regional_chart = self.visualizations.create_regional_analysis(filtered_df)
            self.regional_layout.addWidget(regional_chart)
            
            # Корреляционный анализ
            correlation_chart = self.visualizations.create_correlation_heatmap(filtered_df)
            self.correlation_layout.addWidget(correlation_chart)
            
            # Дополнительный анализ
            assets_income_chart = self.visualizations.create_assets_vs_income(filtered_df)
            self.additional_layout.addWidget(assets_income_chart)
            
            # Сохраняем ссылки на текущие графики
            self.current_charts = [
                income_chart, balance_chart, client_type_chart, age_chart,
                regional_chart, correlation_chart, assets_income_chart
            ]
            
        except Exception as e:
            error_label = QLabel(f"Ошибка при создании графиков: {str(e)}")
            error_label.setAlignment(Qt.AlignCenter)
            self.basic_layout.addWidget(error_label)
    
    def clear_charts(self):
        """Очищает все графики"""
        # Очищаем все вкладки
        layouts = [
            self.basic_layout,
            self.regional_layout, 
            self.correlation_layout,
            self.additional_layout
        ]
        
        for layout in layouts:
            for i in reversed(range(layout.count())):
                widget = layout.itemAt(i).widget()
                if widget:
                    widget.deleteLater()
        
        # Очищаем список текущих графиков
        self.current_charts = []