from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, 
                             QGroupBox, QLabel, QFrame)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

class MetricsWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Группа метрик
        metrics_group = QGroupBox("📈 Ключевые показатели")
        metrics_layout = QGridLayout()
        
        # Создаем метрики
        self.metrics = {
            'total_clients': self.create_metric_card("👥 Всего клиентов", "0", "0"),
            'avg_balance': self.create_metric_card("💰 Средний баланс", "0 ₽", "0 ₽"),
            'avg_income': self.create_metric_card("📊 Средний доход", "0 ₽", "0 ₽"),
            'avg_assets': self.create_metric_card("🏦 Средние активы", "0 ₽", "0 ₽"),
            'avg_credit_score': self.create_metric_card("💳 Кред. рейтинг", "0", "0")
        }
        
        # Размещаем метрики в сетке
        metrics_layout.addWidget(self.metrics['total_clients'], 0, 0)
        metrics_layout.addWidget(self.metrics['avg_balance'], 0, 1)
        metrics_layout.addWidget(self.metrics['avg_income'], 0, 2)
        metrics_layout.addWidget(self.metrics['avg_assets'], 1, 0)
        metrics_layout.addWidget(self.metrics['avg_credit_score'], 1, 1)
        
        metrics_group.setLayout(metrics_layout)
        layout.addWidget(metrics_group)
        
        self.setLayout(layout)
    
    def create_metric_card(self, title, value, comparison):
        """Создает карточку с метрикой"""
        card = QFrame()
        card.setFrameStyle(QFrame.Box)
        card.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 8px;
                padding: 10px;
                border-left: 4px solid #1e3a8a;
            }
        """)
        
        layout = QVBoxLayout()
        
        # Заголовок
        title_label = QLabel(title)
        title_label.setStyleSheet("font-weight: bold; color: #6c757d;")
        
        # Значение
        value_label = QLabel(value)
        value_label.setFont(QFont("Arial", 16, QFont.Bold))
        value_label.setStyleSheet("color: #1e3a8a;")
        
        # Сравнение
        comp_label = QLabel(f"из {comparison} всего")
        comp_label.setStyleSheet("color: #6c757d; font-size: 10px;")
        
        layout.addWidget(title_label)
        layout.addWidget(value_label)
        layout.addWidget(comp_label)
        
        card.setLayout(layout)
        return card
    
    def update_metrics(self, filtered_metrics, total_metrics):
        """Обновляет значения метрик"""
        self.metrics['total_clients'].layout().itemAt(1).widget().setText(
            f"{filtered_metrics['total_clients']:,}"
        )
        self.metrics['total_clients'].layout().itemAt(2).widget().setText(
            f"из {total_metrics['total_clients']:,} всего"
        )
        
        self.metrics['avg_balance'].layout().itemAt(1).widget().setText(
            f"{filtered_metrics['avg_balance']:,.0f} ₽"
        )
        self.metrics['avg_balance'].layout().itemAt(2).widget().setText(
            f"{total_metrics['avg_balance']:,.0f} ₽ в среднем"
        )
        
        self.metrics['avg_income'].layout().itemAt(1).widget().setText(
            f"{filtered_metrics['avg_income']:,.0f} ₽"
        )
        self.metrics['avg_income'].layout().itemAt(2).widget().setText(
            f"{total_metrics['avg_income']:,.0f} ₽ в среднем"
        )
        
        self.metrics['avg_assets'].layout().itemAt(1).widget().setText(
            f"{filtered_metrics['avg_assets']:,.0f} ₽"
        )
        self.metrics['avg_assets'].layout().itemAt(2).widget().setText(
            f"{total_metrics['avg_assets']:,.0f} ₽ в среднем"
        )
        
        self.metrics['avg_credit_score'].layout().itemAt(1).widget().setText(
            f"{filtered_metrics['avg_credit_score']:.0f}"
        )
        self.metrics['avg_credit_score'].layout().itemAt(2).widget().setText(
            f"{total_metrics['avg_credit_score']:.0f} в среднем"
        )