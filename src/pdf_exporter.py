import os
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from datetime import datetime
from PyQt5.QtWidgets import QMessageBox, QFileDialog
from PyQt5.QtGui import QPixmap
import numpy as np

class PDFExporter:
    def __init__(self, data_processor, filtered_data):
        self.data_processor = data_processor
        self.filtered_data = filtered_data
        self.total_data = data_processor.processed_data
        self.prepared_data = {}
        
    def prepare_all_data(self):
        """Подготовка всех данных перед созданием отчета"""
        # Основные метрики
        self.prepared_data['filtered_metrics'] = self._calculate_detailed_metrics(self.filtered_data)
        self.prepared_data['total_metrics'] = self._calculate_detailed_metrics(self.total_data)
        
        # Топ клиенты
        self.prepared_data['top_clients'] = self.filtered_data.nlargest(3, 'account_balance')
        
        # Региональная статистика
        self.prepared_data['regional_stats'] = self.filtered_data.groupby('region').agg({
            'client_id': 'count',
            'account_balance': 'mean'
        }).nlargest(3, 'client_id')
        
        # Статистика по типам клиентов
        self.prepared_data['client_stats'] = self.filtered_data['client_type'].value_counts()
        
        # Статистика по возрастам
        self.prepared_data['age_stats'] = self.filtered_data['age_group'].value_counts().sort_index()
        
        # Статистика по регионам
        self.prepared_data['region_stats'] = self.filtered_data['region'].value_counts().head(5)
        
        # Статистика по продуктам
        self.prepared_data['products_stats'] = self.filtered_data['products_count'].describe()
        
        # Корреляция
        self.prepared_data['correlation'] = self.filtered_data['monthly_income'].corr(self.filtered_data['total_assets'])
        
    def export_to_pdf(self, parent_window):
        """Экспорт полного отчета в PDF"""
        try:
            # Сначала подготавливаем все данные
            self.prepare_all_data()
            
            file_path, _ = QFileDialog.getSaveFileName(
                parent_window, "Сохранить PDF отчет", 
                f"VTB_analytics_report_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf", 
                "PDF Files (*.pdf)"
            )
            
            if not file_path:
                return
                
            with PdfPages(file_path) as pdf:
                # Создаем страницы по очереди
                self._create_title_page(pdf)
                self._create_metrics_page(pdf)
                self._create_analytics_page(pdf)
                self._create_charts_page(pdf)
                self._create_data_page(pdf)
                self._create_conclusion_page(pdf)
                
            QMessageBox.information(parent_window, "Успех", f"PDF отчет сохранен:\n{file_path}")
            
        except Exception as e:
            QMessageBox.critical(parent_window, "Ошибка", f"Не удалось сохранить PDF отчет:\n{str(e)}")
    
    def _create_title_page(self, pdf):
        """Создание титульной страницы с компактным логотипом в правом верхнем углу"""
        fig, ax = plt.subplots(figsize=(8.27, 11.69))
        fig.patch.set_facecolor('white')
        
        # Пытаемся добавить логотип в правый верхний угол
        try:
            logo_path = os.path.join('assets', 'img', 'vtb_logo.png')
            if os.path.exists(logo_path):
                img = plt.imread(logo_path)
                # Компактный логотип в правом верхнем углу - узкий и высокий
                ax.imshow(img, extent=[0.8, 0.95, 0.88, 0.95], aspect='auto', alpha=0.9)
            else:
                # Если логотипа нет, создаем текстовую замену в правом углу
                ax.text(0.875, 0.915, 'ВТБ', fontsize=14, fontweight='bold', 
                    ha='center', va='center', transform=ax.transAxes, color='#1e3a8a')
        except Exception as e:
            print(f"Не удалось загрузить логотип: {e}")
            # Текстовая замена если логотип не найден
            ax.text(0.875, 0.915, 'ВТБ', fontsize=14, fontweight='bold', 
                ha='center', va='center', transform=ax.transAxes, color='#1e3a8a')
        
        # Основной заголовок отчета (центрированный)
        ax.text(0.5, 0.68, 'АНАЛИТИЧЕСКИЙ ОТЧЕТ', fontsize=18, fontweight='bold',
            ha='center', va='center', transform=ax.transAxes, color='#333333')
        ax.text(0.5, 0.63, 'по клиентской базе', fontsize=14,
            ha='center', va='center', transform=ax.transAxes, color='#666666')
        
        # Информация о данных
        info_text = f"""Дата формирования: {datetime.now().strftime('%d.%m.%Y %H:%M')}

    Всего клиентов в базе: {len(self.total_data):,}
    Клиентов в выборке: {len(self.filtered_data):,}

    Период анализа: {self.total_data['registration_date'].min()} - {self.total_data['registration_date'].max()}"""
        
        ax.text(0.5, 0.45, info_text, fontsize=10, ha='center', va='center', 
            transform=ax.transAxes, color='#333333')
        
        # Дополнительная информация
        ax.text(0.5, 0.3, 'Система аналитики клиентских данных', fontsize=11,
            ha='center', va='center', transform=ax.transAxes, color='#666666')
        
        # Футер
        ax.text(0.5, 0.1, 'Конфиденциально', fontsize=10, 
            ha='center', va='center', transform=ax.transAxes, color='#999999',
            style='italic')
        
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')
        
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()


    # ... остальные методы без изменений (как в предыдущей версии)
    def _create_metrics_page(self, pdf):
        """Создание страницы с ключевыми метриками"""
        fig, ax = plt.subplots(figsize=(8.27, 11.69))
        fig.patch.set_facecolor('white')
        
        ax.text(0.5, 0.95, 'КЛЮЧЕВЫЕ МЕТРИКИ', fontsize=16, fontweight='bold', 
               ha='center', va='center', transform=ax.transAxes, color='#1e3a8a')
        
        # Используем подготовленные данные
        filtered_metrics = self.prepared_data['filtered_metrics']
        total_metrics = self.prepared_data['total_metrics']
        
        # Таблица метрик
        metrics_data = [
            ['Показатель', 'Текущая выборка', 'Общая база', 'Изменение'],
            ['Количество клиентов', 
             f"{filtered_metrics['total_clients']:,}", 
             f"{total_metrics['total_clients']:,}",
             f"{filtered_metrics['total_clients']/total_metrics['total_clients']*100:.1f}%"],
            ['Средний баланс', 
             f"{filtered_metrics['avg_balance']:,.0f} ₽", 
             f"{total_metrics['avg_balance']:,.0f} ₽",
             f"{(filtered_metrics['avg_balance']-total_metrics['avg_balance'])/total_metrics['avg_balance']*100:+.1f}%"],
            ['Средний доход', 
             f"{filtered_metrics['avg_income']:,.0f} ₽", 
             f"{total_metrics['avg_income']:,.0f} ₽",
             f"{(filtered_metrics['avg_income']-total_metrics['avg_income'])/total_metrics['avg_income']*100:+.1f}%"],
            ['Общие активы', 
             f"{filtered_metrics['total_assets']:,.0f} ₽", 
             f"{total_metrics['total_assets']:,.0f} ₽",
             f"{(filtered_metrics['total_assets']-total_metrics['total_assets'])/total_metrics['total_assets']*100:+.1f}%"],
        ]
        
        # Размещаем таблицу с фиксированными координатами
        table = ax.table(cellText=metrics_data, cellLoc='center', loc='center',
                        bbox=[0.1, 0.55, 0.8, 0.35])
        
        table.auto_set_font_size(False)
        table.set_fontsize(9)
        table.scale(1, 2.0)
        
        # Стилизация заголовка
        for i in range(len(metrics_data[0])):
            table[(0, i)].set_facecolor('#1e3a8a')
            table[(0, i)].set_text_props(weight='bold', color='white')
        
        # Чередующаяся заливка строк
        for i in range(1, len(metrics_data)):
            for j in range(len(metrics_data[0])):
                if i % 2 == 1:
                    table[(i, j)].set_facecolor('#f8f9fa')
        
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')
        
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
    
    def _create_analytics_page(self, pdf):
        """Создание страницы с аналитикой - с фиксированным расположением"""
        fig, ax = plt.subplots(figsize=(8.27, 11.69))
        fig.patch.set_facecolor('white')
        
        ax.text(0.5, 0.95, 'АНАЛИТИКА И ИНСАЙТЫ', fontsize=16, fontweight='bold', 
               ha='center', va='center', transform=ax.transAxes, color='#1e3a8a')
        
        # Блок 1: Топ клиенты (фиксированная позиция)
        top_clients = self.prepared_data['top_clients']
        clients_text = "ТОП-3 КЛИЕНТА ПО БАЛАНСУ:\n\n"
        for i, (_, client) in enumerate(top_clients.iterrows(), 1):
            clients_text += f"{i}. ID {client['client_id']}\n"
            clients_text += f"   Баланс: {client['account_balance']:,.0f} ₽\n"
            clients_text += f"   {client['client_type']}, {client['region']}\n\n"
        
        ax.text(0.1, 0.8, clients_text, fontsize=9, ha='left', va='top',
               transform=ax.transAxes, color='#333333')
        
        # Блок 2: Региональная статистика (фиксированная позиция)
        regional_stats = self.prepared_data['regional_stats']
        regional_text = "ТОП-3 РЕГИОНА:\n\n"
        for region, stats in regional_stats.iterrows():
            regional_text += f"• {region}\n"
            regional_text += f"  Клиентов: {stats['client_id']}\n"
            regional_text += f"  Ср.баланс: {stats['account_balance']:,.0f} ₽\n\n"
        
        ax.text(0.55, 0.8, regional_text, fontsize=9, ha='left', va='top',
               transform=ax.transAxes, color='#333333')
        
        # Блок 3: Ключевые инсайты (фиксированная позиция)
        insights_text = "КЛЮЧЕВЫЕ ИНСАЙТЫ:\n\n"
        insights_text += f"• Корреляция доходы-активы: {self.prepared_data['correlation']:.2f}\n\n"
        
        avg_products = self.prepared_data['products_stats']['mean']
        insights_text += f"• Среднее продуктов: {avg_products:.1f}\n\n"
        
        main_client_type = self.prepared_data['client_stats'].index[0]
        insights_text += f"• Основной тип: {main_client_type}"
        
        ax.text(0.1, 0.45, insights_text, fontsize=9, ha='left', va='top',
               transform=ax.transAxes, color='#333333')
        
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')
        
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
    
    def _create_charts_page(self, pdf):
        """Создание страницы с графиками - чистые графики без текста"""
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(8.27, 11.69))
        fig.suptitle('ВИЗУАЛИЗАЦИЯ ДАННЫХ', fontsize=16, fontweight='bold', color='#1e3a8a')
        
        # График 1: Распределение доходов
        incomes = self.filtered_data['monthly_income'].dropna()
        if len(incomes) > 0:
            ax1.hist(incomes, bins=12, color='#1e3a8a', alpha=0.7, edgecolor='white')
            ax1.set_title('Распределение доходов', fontsize=12, fontweight='bold')
            ax1.set_xlabel('Доход (руб)', fontsize=9)
            ax1.set_ylabel('Количество клиентов', fontsize=9)
            ax1.ticklabel_format(style='plain', axis='x')
            ax1.grid(True, alpha=0.3)
        
        # График 2: Распределение по типам клиентов
        client_counts = self.prepared_data['client_stats']
        colors = ['#1e3a8a', '#3b82f6', '#60a5fa', '#93c5fd']
        ax2.pie(client_counts.values, labels=client_counts.index, 
               colors=colors[:len(client_counts)], startangle=90)
        ax2.set_title('Типы клиентов', fontsize=12, fontweight='bold')
        
        # График 3: Балансы по возрастным группам
        age_balance = self.filtered_data.groupby('age_group')['account_balance'].mean().dropna()
        if not age_balance.empty:
            ax3.bar(age_balance.index.astype(str), age_balance.values, 
                   color='#3b82f6', alpha=0.7)
            ax3.set_title('Баланс по возрастам', fontsize=12, fontweight='bold')
            ax3.set_xlabel('Возрастная группа', fontsize=9)
            ax3.set_ylabel('Баланс (руб)', fontsize=9)
            ax3.tick_params(axis='x', rotation=45)
            ax3.ticklabel_format(style='plain', axis='y')
            ax3.grid(True, alpha=0.3)
        
        # График 4: Корреляция доходов и активов
        plot_data = self.filtered_data[['monthly_income', 'total_assets']].dropna()
        if len(plot_data) > 0:
            ax4.scatter(plot_data['monthly_income'], plot_data['total_assets'], 
                       alpha=0.6, color='#1e3a8a', s=20)
            ax4.set_title('Доходы vs Активы', fontsize=12, fontweight='bold')
            ax4.set_xlabel('Доход (руб)', fontsize=9)
            ax4.set_ylabel('Активы (руб)', fontsize=9)
            ax4.ticklabel_format(style='plain', axis='both')
            ax4.grid(True, alpha=0.3)
        
        plt.tight_layout(rect=[0, 0, 1, 0.96])
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
    
    def _create_data_page(self, pdf):
        """Создание страницы с детальной статистикой - фиксированное расположение"""
        fig, ax = plt.subplots(figsize=(8.27, 11.69))
        fig.patch.set_facecolor('white')
        
        ax.text(0.5, 0.95, 'ДЕТАЛЬНАЯ СТАТИСТИКА', fontsize=16, fontweight='bold', 
               ha='center', va='center', transform=ax.transAxes, color='#1e3a8a')
        
        # Левая колонка: Типы клиентов и возрастные группы
        left_text = "ТИПЫ КЛИЕНТОВ:\n\n"
        client_stats = self.prepared_data['client_stats']
        for client_type, count in client_stats.items():
            percentage = count / len(self.filtered_data) * 100
            left_text += f"{client_type}:\n"
            left_text += f"  {count} клиентов ({percentage:.1f}%)\n\n"
        
        left_text += "\nВОЗРАСТНЫЕ ГРУППЫ:\n\n"
        age_stats = self.prepared_data['age_stats']
        for age_group, count in age_stats.items():
            left_text += f"{age_group}: {count} клиентов\n"
        
        ax.text(0.1, 0.8, left_text, fontsize=9, ha='left', va='top',
               transform=ax.transAxes, color='#333333')
        
        # Правая колонка: Регионы и продукты
        right_text = "ТОП-5 РЕГИОНОВ:\n\n"
        region_stats = self.prepared_data['region_stats']
        for region, count in region_stats.items():
            right_text += f"{region}: {count} клиентов\n"
        
        right_text += "\n\nСТАТИСТИКА ПО ПРОДУКТАМ:\n\n"
        products_stats = self.prepared_data['products_stats']
        right_text += f"Среднее: {products_stats['mean']:.1f}\n"
        right_text += f"Максимум: {products_stats['max']:.0f}\n"
        right_text += f"Минимум: {products_stats['min']:.0f}\n"
        right_text += f"Медиана: {products_stats['50%']:.1f}"
        
        ax.text(0.55, 0.8, right_text, fontsize=9, ha='left', va='top',
               transform=ax.transAxes, color='#333333')
        
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')
        
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
    
    def _create_conclusion_page(self, pdf):
        """Создание заключительной страницы"""
        fig, ax = plt.subplots(figsize=(8.27, 11.69))
        fig.patch.set_facecolor('white')
        
        ax.text(0.5, 0.9, 'ЗАКЛЮЧЕНИЕ', fontsize=16, fontweight='bold', 
               ha='center', va='center', transform=ax.transAxes, color='#1e3a8a')
        
        # Заключение
        conclusion_text = "ОСНОВНЫЕ ВЫВОДЫ:\n\n"
        
        total_clients = len(self.filtered_data)
        avg_balance = self.prepared_data['filtered_metrics']['avg_balance']
        total_balance = self.filtered_data['account_balance'].sum()
        
        conclusion_text += f"• Проанализировано клиентов: {total_clients}\n"
        conclusion_text += f"• Совокупный баланс: {total_balance:,.0f} ₽\n"
        conclusion_text += f"• Средний баланс: {avg_balance:,.0f} ₽\n\n"
        
        conclusion_text += "РЕКОМЕНДАЦИИ:\n\n"
        
        # Простые рекомендации
        if avg_balance > self.prepared_data['total_metrics']['avg_balance']:
            conclusion_text += "• Сегмент с высокой платежеспособностью\n"
            conclusion_text += "• Рекомендуются премиальные продукты\n"
        else:
            conclusion_text += "• Сегмент требует программ лояльности\n"
            conclusion_text += "• Рекомендуются мотивационные предложения\n"
        
        avg_products = self.prepared_data['products_stats']['mean']
        if avg_products < 3:
            conclusion_text += "• Потенциал для кросс-продаж\n"
        
        ax.text(0.1, 0.7, conclusion_text, fontsize=10, ha='left', va='top', 
               transform=ax.transAxes, color='#333333')
        
        # Контактная информация
        contact_text = f"""Отчет сгенерирован: {datetime.now().strftime('%d.%m.%Y %H:%M')}
ВТБ Банк - Система аналитики"""
        
        ax.text(0.5, 0.2, contact_text, fontsize=10, ha='center', va='center', 
               transform=ax.transAxes, color='#666666')
        
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')
        
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
    
    def _calculate_detailed_metrics(self, data):
        """Расчет детальных метрик"""
        return {
            'total_clients': len(data),
            'avg_balance': data['account_balance'].mean(),
            'avg_income': data['monthly_income'].mean(),
            'total_assets': data['total_assets'].sum(),
            'avg_credit_score': data['credit_score'].mean(),
            'avg_transactions': data['monthly_transactions'].mean(),
            'avg_products': data['products_count'].mean()
        }