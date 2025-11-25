import sys
import pandas as pd
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QTabWidget, QStatusBar, QMessageBox, QAction, 
                             QMenu, QFileDialog, QSplitter, QTextEdit, QLabel)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon, QFont

from src.data_processor import DataProcessor
from src.pdf_exporter import PDFExporter
from src.widgets.filters_widget import FiltersWidget
from src.widgets.metrics_widget import MetricsWidget
from src.widgets.charts_widget import ChartsWidget

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.data_processor = None
        self.filtered_data = None
        self.filters_widget = None
        self.metrics_widget = None
        self.charts_widget = None
        self.init_ui()
        self.load_data()
        
    def init_ui(self):
        self.setWindowTitle("🏦 ВТБ - Панель управления аналитикой данных")
        self.setGeometry(100, 100, 1400, 900)
        
        # Создаем центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Основной layout
        main_layout = QHBoxLayout(central_widget)
        
        # Создаем сплиттер для разделения фильтров и контента
        self.splitter = QSplitter(Qt.Horizontal)
        
        # Левая панель с фильтрами (пока пустая, заполнится после загрузки данных)
        self.filters_container = QWidget()
        self.filters_container.setMaximumWidth(300)
        filters_layout = QVBoxLayout(self.filters_container)
        filters_layout.addWidget(QLabel("Загрузка данных..."))
        self.filters_container.setLayout(filters_layout)
        
        # Правая панель с контентом
        content_widget = QWidget()
        self.content_layout = QVBoxLayout(content_widget)
        
        # Сообщение о загрузке
        self.loading_label = QLabel("Загрузка данных...")
        self.loading_label.setAlignment(Qt.AlignCenter)
        self.content_layout.addWidget(self.loading_label)
        
        # Добавляем виджеты в сплиттер
        self.splitter.addWidget(self.filters_container)
        self.splitter.addWidget(content_widget)
        self.splitter.setSizes([300, 1100])
        
        main_layout.addWidget(self.splitter)
        
        # Создаем меню
        self.create_menu()
        
        # Создаем статус бар
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Загрузка данных...")
        
    def create_ui_components(self):
        """Создает компоненты UI после загрузки данных"""
        # Очищаем контент
        for i in reversed(range(self.content_layout.count())):
            widget = self.content_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()
        
        # Создаем вкладки для разных разделов
        self.tabs = QTabWidget()
        
        # Вкладка дашборда
        self.dashboard_tab = QWidget()
        self.dashboard_layout = QVBoxLayout(self.dashboard_tab)
        
        # Добавляем метрики
        self.metrics_widget = MetricsWidget()
        self.dashboard_layout.addWidget(self.metrics_widget)
        
        # Добавляем графики
        self.charts_widget = ChartsWidget()
        self.dashboard_layout.addWidget(self.charts_widget)
        
        # Вкладка инсайтов
        self.insights_tab = QWidget()
        self.insights_layout = QVBoxLayout(self.insights_tab)
        self.insights_text = QTextEdit()
        self.insights_text.setReadOnly(True)
        self.insights_layout.addWidget(self.insights_text)
        
        # Вкладка данных
        self.data_tab = QWidget()
        self.data_layout = QVBoxLayout(self.data_tab)
        self.data_text = QTextEdit()
        self.data_text.setReadOnly(True)
        self.data_layout.addWidget(self.data_text)
        
        self.tabs.addTab(self.dashboard_tab, "📊 Дашборд")
        self.tabs.addTab(self.insights_tab, "🔍 Инсайты")
        self.tabs.addTab(self.data_tab, "📋 Данные")
        
        self.content_layout.addWidget(self.tabs)
        
        # Создаем виджет фильтров
        self.filters_widget = FiltersWidget(self.data_processor)
        self.filters_widget.apply_btn.clicked.connect(self.apply_filters)
        
        # Заменяем контейнер фильтров
        self.filters_container.deleteLater()
        self.splitter.insertWidget(0, self.filters_widget)
        
        # Обновляем интерфейс с данными
        self.apply_filters()
        
    def create_menu(self):
        menubar = self.menuBar()
        
        # Меню Файл
        file_menu = menubar.addMenu('Файл')
        
        load_action = QAction('Загрузить данные', self)
        load_action.triggered.connect(self.load_data_file)
        file_menu.addAction(load_action)
        
        # Новый пункт для экспорта PDF
        export_pdf_action = QAction('Экспорт PDF отчета', self)
        export_pdf_action.triggered.connect(self.export_pdf_report)
        file_menu.addAction(export_pdf_action)
        
        export_excel_action = QAction('Экспорт Excel', self)
        export_excel_action.triggered.connect(self.export_report)
        file_menu.addAction(export_excel_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction('Выход', self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        
    def load_data(self, file_path='data/clients.csv'):
        """Загрузка данных из файла"""
        try:
            self.data = pd.read_csv(file_path, encoding='utf-8')
            self.data_processor = DataProcessor(self.data)
            self.data_processor.clean_data()
            self.filtered_data = self.data_processor.processed_data
            
            # Создаем UI компоненты после загрузки данных
            self.create_ui_components()
            
            self.status_bar.showMessage(f"Данные загружены: {len(self.data)} записей")
            
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить данные: {str(e)}")
            self.loading_label.setText(f"Ошибка загрузки данных: {str(e)}")
            
    def load_data_file(self):
        """Загрузка данных из выбранного файла"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Выберите файл с данными", "", "CSV Files (*.csv);;All Files (*)"
        )
        if file_path:
            self.load_data(file_path)
            
    def apply_filters(self):
        """Применение фильтров к данным"""
        if self.data_processor is None:
            return
            
        filters = self.filters_widget.get_filters()
        df = self.data_processor.processed_data.copy()
        
        # Применяем фильтры
        filtered_df = df[
            (df['age'] >= filters['min_age']) & 
            (df['age'] <= filters['max_age']) &
            (df['monthly_income'] >= filters['min_income']) & 
            (df['monthly_income'] <= filters['max_income'])
        ]
        
        if filters['region'] != 'Все':
            filtered_df = filtered_df[filtered_df['region'] == filters['region']]
            
        if filters['client_type'] != 'Все':
            filtered_df = filtered_df[filtered_df['client_type'] == filters['client_type']]
            
        self.filtered_data = filtered_df
        
        # Обновляем интерфейс
        self.update_metrics()
        self.update_charts()
        self.update_insights()
        self.update_data_view()
        
        self.status_bar.showMessage(
            f"Применены фильтры: {len(filtered_df)} из {len(df)} записей"
        )
        
    def update_metrics(self):
        """Обновление метрик"""
        if self.filtered_data is not None:
            filtered_processor = DataProcessor(self.filtered_data)
            filtered_metrics = filtered_processor.calculate_metrics()
            total_metrics = self.data_processor.calculate_metrics()
            
            if hasattr(self, 'metrics_widget'):
                self.metrics_widget.update_metrics(filtered_metrics, total_metrics)
            
    def update_charts(self):
        """Обновление графиков"""
        if self.filtered_data is not None and hasattr(self, 'charts_widget'):
            self.charts_widget.update_charts(self.filtered_data)
            
    def update_insights(self):
        """Обновление аналитических инсайтов"""
        if self.filtered_data is not None and hasattr(self, 'insights_text'):
            insights = self.generate_insights()
            self.insights_text.setHtml(insights)
            
    def update_data_view(self):
        """Обновление просмотра данных"""
        if self.filtered_data is not None and hasattr(self, 'data_text'):
            # Показываем первые 100 строк
            data_preview = self.filtered_data.head(100).to_string(max_cols=8)
            self.data_text.setPlainText(data_preview)
            
    def generate_insights(self):
        """Генерация аналитических инсайтов"""
        df = self.filtered_data
        processor = DataProcessor(df)
        
        insights_html = """
        <html>
        <head>
            <style>
                body { font-family: Arial, sans-serif; margin: 20px; }
                h2 { color: #1e3a8a; border-bottom: 2px solid #e2e8f0; padding-bottom: 10px; }
                .insight { background: #f8f9fa; padding: 15px; margin: 10px 0; border-radius: 8px; border-left: 4px solid #1e3a8a; }
                .metric { font-weight: bold; color: #1e3a8a; }
                .highlight { background: #fff3cd; padding: 5px; border-radius: 4px; }
            </style>
        </head>
        <body>
        """
        
        insights_html += "<h2>🔍 Аналитические инсайты</h2>"
        
        # Основные метрики
        metrics = processor.calculate_metrics()
        insights_html += f"""
        <div class='insight'>
            <h3>📈 Основные показатели</h3>
            <p>• <span class='metric'>Всего клиентов:</span> {metrics['total_clients']:,}</p>
            <p>• <span class='metric'>Средний баланс:</span> {metrics['avg_balance']:,.0f} ₽</p>
            <p>• <span class='metric'>Средний доход:</span> {metrics['avg_income']:,.0f} ₽/мес</p>
            <p>• <span class='metric'>Общие активы:</span> {metrics['total_assets_sum']:,.0f} ₽</p>
        </div>
        """
        
        # Топ клиенты
        top_clients = processor.get_top_clients(5, 'account_balance')
        insights_html += "<div class='insight'><h3>🏆 Топ-5 клиентов по балансу</h3>"
        for _, client in top_clients.iterrows():
            insights_html += f"<p>• ID {client['client_id']}: {client['account_balance']:,.0f} ₽ ({client['client_type']}, {client['region']})</p>"
        insights_html += "</div>"
        
        # Региональная статистика
        regional_stats = processor.get_regional_stats().head()
        insights_html += "<div class='insight'><h3>📍 Топ регионов по клиентской базе</h3>"
        for region, stats in regional_stats.head(3).iterrows():
            insights_html += f"<p>• {region}: {stats['clients_count']} клиентов, средний баланс {stats['avg_balance']:,.0f} ₽</p>"
        insights_html += "</div>"
        
        # Наблюдения
        insights_html += "<div class='insight'><h3>💡 Ключевые наблюдения</h3>"
        
        if not df.empty:
            # Самая прибыльная возрастная группа
            age_group_stats = df.groupby('age_group', observed=False)['monthly_income'].mean()
            if not age_group_stats.empty:
                top_age_group = age_group_stats.idxmax()
                insights_html += f"<p>• <span class='highlight'>Самая прибыльная возрастная группа:</span> {top_age_group}</p>"
            
            # Корреляция доход-активы
            correlation = df['monthly_income'].corr(df['total_assets'])
            insights_html += f"<p>• <span class='highlight'>Корреляция доход-активы:</span> {correlation:.2f}</p>"
            
            # Распределение по типам клиентов
            client_dist = df['client_type'].value_counts()
            insights_html += f"<p>• <span class='highlight'>Распределение клиентов:</span> "
            insights_html += ", ".join([f"{k}: {v}" for k, v in client_dist.items()]) + "</p>"
        
        insights_html += "</div></body></html>"
        
        return insights_html
        
    def export_report(self):
        """Экспорт отчета"""
        try:
            if self.filtered_data is None:
                QMessageBox.warning(self, "Предупреждение", "Нет данных для экспорта")
                return
                
            file_path, _ = QFileDialog.getSaveFileName(
                self, "Сохранить отчет", "vtb_analytics_report.xlsx", 
                "Excel Files (*.xlsx);;All Files (*)"
            )
            
            if file_path:
                with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                    self.filtered_data.to_excel(writer, sheet_name='Данные клиентов', index=False)
                    self.data_processor.get_regional_stats().to_excel(writer, sheet_name='Статистика по регионам')
                    
                QMessageBox.information(self, "Успех", f"Отчет сохранен: {file_path}")
                
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить отчет: {str(e)}")
            
    def export_pdf_report(self):
        """Экспорт полного отчета в PDF"""
        if self.filtered_data is None or len(self.filtered_data) == 0:
            QMessageBox.warning(self, "Предупреждение", "Нет данных для экспорта в PDF")
            return
        
        try:
            exporter = PDFExporter(self.data_processor, self.filtered_data)
            exporter.export_to_pdf(self)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при экспорте PDF: {str(e)}")

            
    def refresh_data(self):
        """Обновление данных"""
        self.load_data()
        
    def show_about(self):
        """Показ информации о программе"""
        about_text = """
        <h2>ВТБ - Панель управления аналитикой данных</h2>
        <p><b>Версия:</b> 1.0</p>
        <p><b>Описание:</b> Десктопное приложение для анализа клиентских данных банка ВТБ</p>
        <p><b>Технологии:</b> PyQt5, pandas, matplotlib</p>
        <p><b>Разработчик:</b> Участник очного этапа</p>
        <hr>
        <p>Приложение создано для анализа клиентской базы и выявления ключевых тенденций.</p>
        """
        
        QMessageBox.about(self, "О программе", about_text)