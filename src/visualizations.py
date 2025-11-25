import matplotlib
matplotlib.use('Qt5Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import pandas as pd
import numpy as np

class SafeMplCanvas(FigureCanvas):
    """Безопасный canvas с фиксированными размерами"""
    def __init__(self, parent=None, width=6, height=4, dpi=100):
        # Гарантируем положительные размеры
        width = max(1.0, float(width))
        height = max(1.0, float(height))
        
        self.fig = Figure(figsize=(width, height), dpi=dpi)
        super().__init__(self.fig)
        self.setParent(parent)
        
        # Устанавливаем минимальный размер
        self.setMinimumSize(400, 300)

class Visualizations:
    @staticmethod
    def create_income_distribution(df):
        """Распределение доходов"""
        try:
            canvas = SafeMplCanvas(width=6, height=4)
            ax = canvas.fig.add_subplot(111)
            
            # Убедимся, что данные валидны
            valid_incomes = df['monthly_income'].dropna()
            if len(valid_incomes) > 0:
                ax.hist(valid_incomes, bins=15, color='#1f77b4', alpha=0.7, edgecolor='black')
                ax.set_title('Распределение месячных доходов', fontsize=12, fontweight='bold')
                ax.set_xlabel('Месячный доход (руб)')
                ax.set_ylabel('Количество клиентов')
                ax.grid(True, alpha=0.3)
                ax.ticklabel_format(style='plain', axis='x')
            else:
                ax.text(0.5, 0.5, 'Нет данных о доходах', 
                       ha='center', va='center', transform=ax.transAxes, fontsize=12)
                ax.set_xticks([])
                ax.set_yticks([])
            
            canvas.fig.tight_layout()
            return canvas
        except Exception as e:
            return Visualizations._create_error_canvas(str(e))

    @staticmethod
    def create_balance_by_age(df):
        """Баланс по возрастным группам"""
        try:
            canvas = SafeMplCanvas(width=7, height=5)
            ax = canvas.fig.add_subplot(111)
            
            # Группируем данные для boxplot
            data_to_plot = []
            labels = []
            
            for age_group in sorted(df['age_group'].dropna().unique()):
                group_data = df[df['age_group'] == age_group]['account_balance'].dropna()
                if len(group_data) > 0:
                    data_to_plot.append(group_data)
                    labels.append(str(age_group))
            
            if data_to_plot:
                boxplot = ax.boxplot(data_to_plot, labels=labels, patch_artist=True)
                # Раскрашиваем boxplot
                colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b']
                for i, (patch, color) in enumerate(zip(boxplot['boxes'], colors)):
                    patch.set_facecolor(color)
                    patch.set_alpha(0.7)
                
                ax.set_title('Балансы по возрастным группам', fontsize=12, fontweight='bold')
                ax.set_xlabel('Возрастная группа')
                ax.set_ylabel('Баланс счета (руб)')
                ax.grid(True, alpha=0.3)
                ax.ticklabel_format(style='plain', axis='y')
            else:
                ax.text(0.5, 0.5, 'Нет данных для анализа', 
                       ha='center', va='center', transform=ax.transAxes, fontsize=12)
                ax.set_xticks([])
                ax.set_yticks([])
            
            canvas.fig.tight_layout()
            return canvas
        except Exception as e:
            return Visualizations._create_error_canvas(str(e))

    @staticmethod
    def create_client_type_analysis(df):
        """Анализ по типам клиентов"""
        try:
            canvas = SafeMplCanvas(width=6, height=4)
            ax = canvas.fig.add_subplot(111)
            
            client_type_stats = df.groupby('client_type')['account_balance'].mean().dropna().sort_values(ascending=False)
            
            if not client_type_stats.empty:
                colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']
                x_pos = range(len(client_type_stats))
                bars = ax.bar(x_pos, client_type_stats.values, 
                             color=colors[:len(client_type_stats)], alpha=0.7)
                
                ax.set_title('Средний баланс по типам клиентов', fontsize=12, fontweight='bold')
                ax.set_ylabel('Средний баланс (руб)')
                ax.set_xticks(x_pos)
                ax.set_xticklabels(client_type_stats.index, rotation=45, ha='right')
                ax.grid(True, alpha=0.3)
                ax.ticklabel_format(style='plain', axis='y')
                
                # Добавляем значения на столбцы
                for bar in bars:
                    height = bar.get_height()
                    ax.text(bar.get_x() + bar.get_width()/2., height,
                           f'{height:,.0f}',
                           ha='center', va='bottom', fontsize=9)
            else:
                ax.text(0.5, 0.5, 'Нет данных для анализа', 
                       ha='center', va='center', transform=ax.transAxes, fontsize=12)
                ax.set_xticks([])
                ax.set_yticks([])
            
            canvas.fig.tight_layout()
            return canvas
        except Exception as e:
            return Visualizations._create_error_canvas(str(e))

    @staticmethod
    def create_regional_analysis(df):
        """Анализ по регионам"""
        try:
            canvas = SafeMplCanvas(width=7, height=5)
            ax = canvas.fig.add_subplot(111)
            
            regional_data = df.groupby('region').agg({
                'client_id': 'count',
                'account_balance': 'mean'
            }).reset_index()
            
            regional_data = regional_data.dropna()
            
            if len(regional_data) > 0:
                scatter = ax.scatter(regional_data['client_id'], regional_data['account_balance'],
                                   s=50, alpha=0.7, c=regional_data['account_balance'], cmap='viridis')
                
                ax.set_title('Клиенты и балансы по регионам', fontsize=12, fontweight='bold')
                ax.set_xlabel('Количество клиентов')
                ax.set_ylabel('Средний баланс (руб)')
                ax.grid(True, alpha=0.3)
                ax.ticklabel_format(style='plain', axis='y')
                
                # Добавляем подписи для регионов
                for i, row in regional_data.iterrows():
                    ax.annotate(row['region'], (row['client_id'], row['account_balance']),
                               xytext=(5, 5), textcoords='offset points', fontsize=8)
                
                # Добавляем цветовую шкалу
                cbar = canvas.fig.colorbar(scatter, ax=ax)
                cbar.set_label('Средний баланс (руб)')
            else:
                ax.text(0.5, 0.5, 'Нет данных для анализа', 
                       ha='center', va='center', transform=ax.transAxes, fontsize=12)
                ax.set_xticks([])
                ax.set_yticks([])
            
            canvas.fig.tight_layout()
            return canvas
        except Exception as e:
            return Visualizations._create_error_canvas(str(e))

    @staticmethod
    def create_correlation_heatmap(df):
        """Тепловая карта корреляций с русскими названиями"""
        try:
            canvas = SafeMplCanvas(width=7, height=5)
            ax = canvas.fig.add_subplot(111)
            
            # Словарь для перевода названий на русский
            column_translations = {
                'age': 'Возраст',
                'monthly_income': 'Месячный доход',
                'account_balance': 'Баланс счета', 
                'total_assets': 'Общие активы',
                'monthly_transactions': 'Транзакции в месяц',
                'credit_score': 'Кредитный рейтинг'
            }
            
            numeric_cols = ['age', 'monthly_income', 'account_balance', 
                           'total_assets', 'monthly_transactions', 'credit_score']
            
            # Проверяем, что все колонки существуют и имеют данные
            numeric_cols = [col for col in numeric_cols if col in df.columns]
            numeric_cols = [col for col in numeric_cols if df[col].notna().sum() > 1]
            
            if len(numeric_cols) > 1:
                corr_matrix = df[numeric_cols].corr()
                
                # Переводим названия колонок на русский
                russian_columns = [column_translations.get(col, col) for col in numeric_cols]
                
                im = ax.imshow(corr_matrix, cmap='RdBu_r', vmin=-1, vmax=1, aspect='auto')
                
                # Добавляем подписи на русском
                ax.set_xticks(range(len(corr_matrix.columns)))
                ax.set_yticks(range(len(corr_matrix.columns)))
                ax.set_xticklabels(russian_columns, rotation=45, ha='right', fontsize=9)
                ax.set_yticklabels(russian_columns, fontsize=9)
                
                # Добавляем значения в ячейки
                for i in range(len(corr_matrix.columns)):
                    for j in range(len(corr_matrix.columns)):
                        ax.text(j, i, f'{corr_matrix.iloc[i, j]:.2f}',
                               ha="center", va="center", color="black", fontsize=8)
                
                # Добавляем цветовую шкалу
                cbar = canvas.fig.colorbar(im, ax=ax)
                cbar.set_label('Уровень корреляции')
            else:
                ax.text(0.5, 0.5, 'Недостаточно данных\nдля корреляционного анализа', 
                       ha='center', va='center', transform=ax.transAxes, fontsize=12)
                ax.set_xticks([])
                ax.set_yticks([])
            
            ax.set_title('Тепловая карта корреляций', fontsize=12, fontweight='bold')
            canvas.fig.tight_layout()
            return canvas
        except Exception as e:
            return Visualizations._create_error_canvas(str(e))

    @staticmethod
    def create_assets_vs_income(df):
        """Соотношение активов и доходов"""
        try:
            canvas = SafeMplCanvas(width=7, height=5)
            ax = canvas.fig.add_subplot(111)
            
            # Фильтруем NaN значения
            plot_data = df[['monthly_income', 'total_assets', 'account_balance']].dropna()
            
            if len(plot_data) > 0:
                scatter = ax.scatter(plot_data['monthly_income'], plot_data['total_assets'], 
                                   c=plot_data['account_balance'], alpha=0.6, cmap='viridis', 
                                   s=30)
                
                ax.set_title('Соотношение доходов и активов', fontsize=12, fontweight='bold')
                ax.set_xlabel('Месячный доход (руб)')
                ax.set_ylabel('Общие активы (руб)')
                ax.grid(True, alpha=0.3)
                ax.ticklabel_format(style='plain', axis='both')
                
                # Добавляем цветовую шкалу
                cbar = canvas.fig.colorbar(scatter, ax=ax)
                cbar.set_label('Баланс счета (руб)')
            else:
                ax.text(0.5, 0.5, 'Нет данных для анализа', 
                       ha='center', va='center', transform=ax.transAxes, fontsize=12)
                ax.set_xticks([])
                ax.set_yticks([])
            
            canvas.fig.tight_layout()
            return canvas
        except Exception as e:
            return Visualizations._create_error_canvas(str(e))

    @staticmethod
    def create_age_distribution(df):
        """Распределение по возрастам"""
        try:
            canvas = SafeMplCanvas(width=6, height=4)
            ax = canvas.fig.add_subplot(111)
            
            age_counts = df['age_group'].value_counts().sort_index()
            
            if not age_counts.empty:
                colors = plt.cm.Set3(np.linspace(0, 1, len(age_counts)))
                bars = ax.bar(age_counts.index.astype(str), age_counts.values, color=colors, alpha=0.7)
                
                ax.set_title('Распределение по возрастным группам', fontsize=12, fontweight='bold')
                ax.set_xlabel('Возрастная группа')
                ax.set_ylabel('Количество клиентов')
                ax.tick_params(axis='x', rotation=45)
                
                # Добавляем значения на столбцы
                for bar in bars:
                    height = bar.get_height()
                    ax.text(bar.get_x() + bar.get_width()/2., height,
                           f'{int(height)}',
                           ha='center', va='bottom')
            else:
                ax.text(0.5, 0.5, 'Нет данных о возрастных группах', 
                       ha='center', va='center', transform=ax.transAxes, fontsize=12)
                ax.set_xticks([])
                ax.set_yticks([])
            
            canvas.fig.tight_layout()
            return canvas
        except Exception as e:
            return Visualizations._create_error_canvas(str(e))

    @staticmethod
    def _create_error_canvas(error_message):
        """Создает canvas с сообщением об ошибке"""
        canvas = SafeMplCanvas(width=6, height=4)
        ax = canvas.fig.add_subplot(111)
        ax.text(0.5, 0.5, f'Ошибка построения графика:\n{error_message}', 
               ha='center', va='center', transform=ax.transAxes, fontsize=10, color='red')
        ax.set_xticks([])
        ax.set_yticks([])
        return canvas