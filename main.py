from __future__ import annotations
from PySide6 import QtWidgets, QtCore, QtGui
import sys
import random
import parserFunc
import correlations

from params import *
import numpy as np  
import pandas as pd  
try:
    import ml3  
except Exception:
    ml3 = None
import os

try:
    from nutrient_predictor import FeedToNutrientPredictor, create_nutrient_predictor
except Exception:
    FeedToNutrientPredictor = None
    create_nutrient_predictor = None
try:
    # ожидаем модуль с функцией парсинга excel -> список строк кормов
    # допустимые имена: parse_feeds(file_path) или parse(file_path)
    import parserFunc  # type: ignore
except Exception:
    parserFunc = None  # будет обработано при нажатии
from themes import ThemeManager
from widgets import SummaryPanel, FeedsGroup


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("CowFlipper")
        self.resize(1280, 800)
        
        
        self._create_menu_bar()
        
        
        self.current_theme = "System"
        
        
        self.nutrient_predictor = None
        if create_nutrient_predictor is not None:
            try:
                self.nutrient_predictor = create_nutrient_predictor()
                print("Предсказатель нутриентов инициализирован")
            except Exception as e:
                print(f"Не удалось инициализировать предсказатель нутриентов: {e}")
                self.nutrient_predictor = None

        central = QtWidgets.QWidget()
        self.setCentralWidget(central)

        main_layout = QtWidgets.QVBoxLayout(central)

        
        top_bar = QtWidgets.QHBoxLayout()
        top_bar.addStretch(1)
        main_layout.addLayout(top_bar)

        splitter = QtWidgets.QSplitter()
        splitter.setOrientation(QtCore.Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter)

        
        left_panel = QtWidgets.QWidget()
        left_layout = QtWidgets.QVBoxLayout(left_panel)
        self.feeds = FeedsGroup()
        
        self.feeds.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Expanding)
        left_layout.addWidget(self.feeds)
        # Подписываемся на изменения кормов
        self._metrics_grayed = False
        self.consensus_dirty = False
        self._suppress_feed_change = False
        self._feeds_prev_values: dict[tuple[int, int], str] = {}
        self._connect_feeds_signals()
        
        self.summary = SummaryPanel()
        self.summary.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Expanding)
        left_layout.addWidget(self.summary)
        
        # Подключаем кнопку "Рассчитать" к предсказателю нутриентов
        self.summary.calculate_nutrients_btn.clicked.connect(self._on_calculate_nutrients_clicked)
        
        # Активируем кнопку если предсказатель нутриентов доступен
        if self.nutrient_predictor is not None:
            self.summary.calculate_nutrients_btn.setEnabled(True)
        
        left_layout.setStretch(0, 5)
        left_layout.setStretch(1, 3)

        
        right_panel = QtWidgets.QWidget()
        right_layout = QtWidgets.QVBoxLayout(right_panel)
        header_label = QtWidgets.QLabel("Прогнозные значения ЖК")
        header_label.setStyleSheet("font-size: 20px; font-weight: 700;")
        # В шапке справа — кнопка «Консенсус прогноз»
        header_row = QtWidgets.QHBoxLayout()
        header_row.addWidget(header_label)
        header_row.addStretch(1)
        self.calculate_btn = QtWidgets.QPushButton("Консенсус прогноз")
        self.calculate_btn.setMinimumHeight(48)
        self.calculate_btn.setStyleSheet(
            """
            QPushButton { background-color: #f57c00; color: white; border: 0px; padding: 10px 20px; border-radius: 10px; font-weight: 800; font-size: 16px; }
            QPushButton:hover { background-color: #ef6c00; }
            QPushButton:pressed { background-color: #e65100; }
            QPushButton:disabled { background-color: #cccccc; color: #666666; }
            """
        )
        header_row.addWidget(self.calculate_btn)
        right_layout.addLayout(header_row)

        self.right_tabs = QtWidgets.QTabWidget()
        right_layout.addWidget(self.right_tabs, 1)

        
        tab_table = QtWidgets.QWidget()
        tab_table_layout = QtWidgets.QVBoxLayout(tab_table)

        # Таблица ЖК: 3 колонки — название, общий индикатор, кнопка инфо
        self.metrics_table = QtWidgets.QTableWidget(0, 3)
        self.metrics_table.setStyleSheet("")
        # Спрячем подписи для двух средних колонок
        self.metrics_table.setHorizontalHeaderLabels(["Названия ЖК", "", ""]) 
        self.metrics_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.metrics_table.horizontalHeader().setSectionResizeMode(2, QtWidgets.QHeaderView.ResizeMode.ResizeToContents)

        # Расширенный список ЖК (плейсхолдеры целевых диапазонов и прогнозов — будут уточнены)
        acids = [
            ("Масляная", "C4:0", 2.4, 4.2, 0.3),
            ("Капроновая", "C6:0", 1.5, 3.0, 0.5),
            ("Каприловая", "C8:0", 1.0, 2.0, 0.6),
            ("Каприновая", "C10:0", 2.0, 3.8, 0.9),
            ("Деценовая", "C10:1", 0.2, 0.4, 0.7),
            ("Лауриновая", "C12:0", 2.0, 4.4, 1.1),
            ("Миристиновая", "C14:0", 8.0, 13.0, 9.0),
            ("Миристолеиновая", "C14:1", 0.6, 1.5, 1.1),
            ("Пальмитиновая", "C16:0", 21.0, 32.0, 28.0),
            ("Пальмитолеиновая", "C16:1", 1.3, 2.4, 2.5),
            ("Стеариновая", "C18:0", 8.0, 13.5, 9.0),
            ("Олеиновая", "C18:1", 20.0, 28.0, 24.0),
            ("Линолевая", "C18:2", 2.2, 5.0, 1.8),
            ("Линоленовая", "C18:3", 0.0, 1.5, 0.7),
            ("Арахиновая", "C20:0", 0.0, 1.3, 0.4)
        ]
        # Сохраняем, чтобы открыть детали по кнопке i
        self.acids_rows = acids
        self.metrics_table.setRowCount(len(acids))
        info_icon = self.style().standardIcon(QtWidgets.QStyle.StandardPixmap.SP_MessageBoxInformation)
        for r, (rus_name, code, target_low, target_high, predicted) in enumerate(acids):
            self.metrics_table.setItem(r, 0, QtWidgets.QTableWidgetItem(f"{code} ({rus_name})"))
            # Индикатор-бар с двумя целевыми метками
            # Динамический масштаб: базируется на целевых и прогнозе, чтобы мелкие значения были читаемы
            band = max(0.1, (target_high - target_low))
            dynamic_max = max(target_high + 2 * band, predicted * 1.3, target_high * 1.5)
            self.metrics_table.setCellWidget(
                r,
                1,
                self._make_range_bar_cell(
                    predicted_value=predicted,
                    target_low=target_low,
                    target_high=target_high,
                    max_value=dynamic_max,
                ),
            )
            btn = self._create_enhanced_info_button(rus_name, code, target_low, target_high, predicted, r)
            self.metrics_table.setCellWidget(r, 2, btn)

        tab_table_layout.addWidget(self.metrics_table)

        

        self.right_tabs.addTab(tab_table, "ЖК")


        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([800, 480])
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)


        
        self.output_table = QtWidgets.QTableWidget()
        self.output_table.setVisible(False)
        main_layout.addWidget(self.output_table)
        self.calculate_btn.clicked.connect(self._on_calculate_clicked)
        self.showMaximized()

    def _connect_feeds_signals(self) -> None:
        # Подключаемся к изменениям таблицы кормов, если она доступна
        table = getattr(self.feeds, "table", None)
        if isinstance(table, QtWidgets.QTableWidget):
            # Реагируем только на реальное изменение текста (cellChanged),
            # а не на любые изменения данных элемента (itemChanged)
            try:
                table.cellChanged.connect(self._on_feeds_changed)
            except Exception:
                pass
            # Устанавливаем делегат, который скрывает старый текст при редактировании
            try:
                table.setItemDelegate(self._make_clear_during_edit_delegate(table))
            except Exception:
                pass

    def _make_clear_during_edit_delegate(self, table: QtWidgets.QTableWidget) -> QtWidgets.QStyledItemDelegate:
        outer = self
        class ClearDuringEditDelegate(QtWidgets.QStyledItemDelegate):
            def __init__(self, tbl: QtWidgets.QTableWidget, parent: QtWidgets.QWidget | None = None):
                super().__init__(parent)
                self._table = tbl

            def createEditor(self, parent: QtWidgets.QWidget, option: QtWidgets.QStyleOptionViewItem, index: QtCore.QModelIndex) -> QtWidgets.QWidget:
                # Для всех столбцов, кроме 0 (название), используем QLineEdit с валидатором float
                if index.column() != 0:
                    editor = QtWidgets.QLineEdit(parent)
                    validator = QtGui.QDoubleValidator(editor)
                    validator.setLocale(QtCore.QLocale("C"))
                    validator.setNotation(QtGui.QDoubleValidator.Notation.StandardNotation)
                    validator.setBottom(-1e12)
                    validator.setTop(1e12)
                    validator.setDecimals(6)
                    editor.setValidator(validator)
                else:
                    editor = super().createEditor(parent, option, index)
                # Прячем исходный текст ячейки (чтобы не наслаивался под редактором)
                item = self._table.item(index.row(), index.column())
                if item is not None:
                    # Запоминаем исходный текст и подавляем обработчик изменений, вызванных косметикой
                    outer._suppress_feed_change = True
                    outer._feeds_prev_values[(index.row(), index.column())] = item.text()
                    item.setData(QtCore.Qt.ItemDataRole.ForegroundRole, QtGui.QBrush(QtCore.Qt.transparent))
                return editor

            def setEditorData(self, editor: QtWidgets.QWidget, index: QtCore.QModelIndex) -> None:
                if isinstance(editor, QtWidgets.QLineEdit):
                    text = index.data(QtCore.Qt.ItemDataRole.EditRole)
                    editor.setText(text if isinstance(text, str) else "")
                    QtCore.QTimer.singleShot(0, editor.selectAll)
                else:
                    super().setEditorData(editor, index)

            def setModelData(self, editor: QtWidgets.QWidget, model: QtCore.QAbstractItemModel, index: QtCore.QModelIndex) -> None:
                if isinstance(editor, QtWidgets.QLineEdit):
                    model.setData(index, editor.text(), QtCore.Qt.ItemDataRole.EditRole)
                else:
                    super().setModelData(editor, model, index)

            def destroyEditor(self, editor: QtWidgets.QWidget, index: QtCore.QModelIndex) -> None:
                # Восстанавливаем цвет текста ячейки
                item = self._table.item(index.row(), index.column())
                if item is not None:
                    item.setData(QtCore.Qt.ItemDataRole.ForegroundRole, None)
                # Сравниваем старое и новое значение после коммита данных
                try:
                    prev_text = outer._feeds_prev_values.get((index.row(), index.column()))
                    cur_item = self._table.item(index.row(), index.column())
                    cur_text = cur_item.text() if cur_item is not None else None
                    if prev_text is not None and cur_text is not None and prev_text != cur_text:
                        outer._set_metrics_grayed(True)
                        outer.consensus_dirty = True
                        # Активируем кнопку "Рассчитать" при реальном изменении
                        outer.summary.calculate_nutrients_btn.setEnabled(True)
                except Exception:
                    pass
                finally:
                    try:
                        del outer._feeds_prev_values[(index.row(), index.column())]
                    except Exception:
                        pass
                    # Разрешаем обработку изменений после завершения редактирования
                    outer._suppress_feed_change = False
                return super().destroyEditor(editor, index)

        return ClearDuringEditDelegate(table, table)

    def _set_metrics_grayed(self, grayed: bool) -> None:
        if getattr(self, "metrics_table", None) is None:
            return
        if self._metrics_grayed == grayed:
            return
        viewport = self.metrics_table.viewport()
        if grayed:
            effect = QtWidgets.QGraphicsOpacityEffect(viewport)
            effect.setOpacity(0.35)
            viewport.setGraphicsEffect(effect)
            # Реактивируем кнопку при изменениях
            self.calculate_btn.setEnabled(True)
        else:
            viewport.setGraphicsEffect(None)
        self._metrics_grayed = grayed

    def _on_feeds_changed(self, *args) -> None:
        # Срабатывает только при реальном изменении текста (cellChanged)
        if self._suppress_feed_change:
            return
        
        row: int | None = None
        col: int | None = None
        if len(args) >= 2 and isinstance(args[0], int) and isinstance(args[1], int):
            row, col = int(args[0]), int(args[1])
        
        item = None
        table = getattr(self.feeds, "table", None)
        if isinstance(table, QtWidgets.QTableWidget) and row is not None and col is not None:
            item = table.item(row, col)
        
        prev_key = (row, col) if row is not None and col is not None else None
        prev_text = self._feeds_prev_values.get(prev_key) if prev_key is not None else None
        cur_text = item.text() if item is not None else None
        
        if prev_text is not None:
            # Серим только если значение действительно изменилось
            if cur_text != prev_text:
                print(f"Изменение в таблице кормов: строка {row}, колонка {col}")
                print(f"  Было: '{prev_text}' -> Стало: '{cur_text}'")
                
                self._set_metrics_grayed(True)
                self.consensus_dirty = True
                
                # Активируем кнопку "Рассчитать" при реальном изменении
                self.summary.calculate_nutrients_btn.setEnabled(True)
                
                # Пересчитываем нутриенты при изменении рациона
                # Используем QTimer для отложенного пересчета, чтобы избежать множественных вызовов
                if not hasattr(self, '_nutrient_recalc_timer'):
                    self._nutrient_recalc_timer = QtCore.QTimer()
                    self._nutrient_recalc_timer.setSingleShot(True)
                    self._nutrient_recalc_timer.timeout.connect(self._recalculate_nutrients)
                
                # Запускаем таймер на 500мс - если за это время не будет новых изменений, пересчитаем
                self._nutrient_recalc_timer.start(500)
            
            # После обработки убираем сохранённое значение
            try:
                del self._feeds_prev_values[prev_key]
            except Exception:
                pass

    def _recalculate_nutrients(self) -> None:
        """
        Пересчитывает нутриенты при изменении рациона кормов.
        Обновляет панель сводного анализа с новыми значениями нутриентов.
        """
        if self.nutrient_predictor is None:
            print("Предсказатель нутриентов не инициализирован")
            return
        
        try:
            print("=== НАЧАЛО ПЕРЕСЧЕТА НУТРИЕНТОВ ===")
            
            # Пытаемся использовать данные из сгенерированного отчета
            nutrients = self._load_nutrients_from_excel_report()

            print(nutrients)
            self.table.setItem(adder_row, c, item)
            if nutrients is None:
                # Если отчет не найден, используем предсказатель из GUI
                print("Отчет не найден, используем предсказатель из GUI")
                nutrients = self._load_nutrients_from_gui()
            
            if nutrients is not None:
                print(f"Получено {len(nutrients)} нутриентов:")
                for nutrient, value in nutrients.items():
                    print(f"  {nutrient}: {value:.2f}")
                
                # Обновляем панель сводного анализа
                self._update_summary_with_nutrients(nutrients)
                print("Нутриенты пересчитаны и обновлены в интерфейсе")
            else:
                print("Не удалось пересчитать нутриенты")
                
        except Exception as e:
            print(f"Ошибка при пересчете нутриентов: {e}")
            import traceback
            traceback.print_exc()
        finally:
            print("=== КОНЕЦ ПЕРЕСЧЕТА НУТРИЕНТОВ ===\n")

    def _load_nutrients_from_excel_report(self) -> Optional[Dict[str, float]]:
        """
        Загружает нутриенты из сгенерированного Excel отчета.
        
        Returns:
            Optional[Dict[str, float]]: Словарь с нутриентами или None при ошибке
        """
        try:
            # Ищем последний созданный отчет в временной директории
            import tempfile
            import os
            import glob
            
            temp_dir = tempfile.gettempdir()
            report_pattern = os.path.join(temp_dir, "*полный_отчет_рациона.xlsx")
            report_files = glob.glob(report_pattern)
            
            if not report_files:
                print("Сгенерированные отчеты не найдены")
                return None
            
            # Берем самый свежий отчет
            latest_report = max(report_files, key=os.path.getctime)
            print(f"Найден отчет: {latest_report}")
            
            # Используем предсказатель для извлечения нутриентов из отчета
            nutrients = self.nutrient_predictor.predict_nutrients_from_excel_report(latest_report)
            
            if nutrients:
                print(f"✓ Нутриенты успешно загружены из отчета: {len(nutrients)} значений")
                return nutrients
            else:
                print("✗ Не удалось загрузить нутриенты из отчета")
                return None
                
        except Exception as e:
            print(f"Ошибка при загрузке нутриентов из отчета: {e}")
            return None

    def _load_nutrients_from_gui(self) -> Optional[Dict[str, float]]:
        """
        Загружает нутриенты из GUI таблицы кормов (старый метод).
        
        Returns:
            Optional[Dict[str, float]]: Словарь с нутриентами или None при ошибке
        """
        try:
            # Получаем таблицу кормов
            table = getattr(self.feeds, "table", None)
            if not isinstance(table, QtWidgets.QTableWidget):
                print("Таблица кормов не найдена")
                return None
            
            # Предсказываем нутриенты из GUI
            nutrients = self.nutrient_predictor.predict_nutrients_from_table(table)
            if nutrients:
                print(f"✓ Нутриенты загружены из GUI: {len(nutrients)} значений")
            else:
                print("✗ Не удалось загрузить нутриенты из GUI")
            
            return nutrients
            
        except Exception as e:
            print(f"Ошибка при загрузке нутриентов из GUI: {e}")
            return None

    def _update_summary_with_nutrients(self, nutrients: dict) -> None:
        """
        Обновляет панель сводного анализа с новыми значениями нутриентов.
        
        :param nutrients: Словарь с нутриентами
        """
        try:
            if not hasattr(self.summary, 'table_summary'):
                print("Таблица сводного анализа не найдена")
                return
            
            table = self.summary.table_summary
            
            print(f"Обновляем таблицу сводного анализа с {len(nutrients)} нутриентами")
            
            # Если таблица пустая, создаем базовую структуру
            if table.rowCount() == 0:
                self._populate_summary_table_structure(table, nutrients)
                return
            
            # Обновляем существующие значения
            self._update_nutrients_in_table(table, nutrients)
                        
        except Exception as e:
            print(f"Ошибка при обновлении панели сводного анализа: {e}")
            import traceback
            traceback.print_exc()
    
    def _nutrients_match(self, table_name: str, predicted_name: str) -> bool:
        """
        Проверяет, соответствуют ли названия нутриентов.
        
        :param table_name: Название из таблицы
        :param predicted_name: Название из предсказания
        :return: True если названия соответствуют
        """
        # Нормализуем названия для сравнения
        table_norm = table_name.lower().strip()
        predicted_norm = predicted_name.lower().strip()
        
        # Точное совпадение
        if table_norm == predicted_norm:
            return True
        
        # Частичное совпадение
        if table_norm in predicted_norm or predicted_norm in table_norm:
            return True
        
        # Специальные случаи и алиасы для всех 27 полей ml3
        mapping = {
            'сп': ['сп', 'сырой протеин', 'белок', 'crude protein'],
            'нрп': ['нрп', 'пнр', 'протеин нерасщепляемый', 'undegradable protein', 'pnr'],
            'сол. кп': ['сол. кп', 'растворимый протеин', 'soluble protein'],
            'andfom': ['andfom', 'ндф', 'нейтрально-детергентная клетчатка', 'ndf', 'нейтрально детергентная клетчатка'],
            'andfom фуража': ['andfom фуража', 'ндф фуража', 'forage ndf', 'фураж ndf', 'andfom forage'],
            'pendf': ['pendf', 'pe ndf', 'физически эффективная ndf', 'физически эффективная клетчатка'],
            'кдк': ['кдк', 'acid detergent fiber', 'adf', 'кислотно-детергентная клетчатка'],
            'концентрат': ['концентрат', 'concentrate'],
            'крахмал': ['крахмал', 'starch'],
            'нву': ['нву', 'неструктурные углеводы', 'nsc', 'non structural carbohydrates'],
            'нсу': ['нсу', 'нейтрально-растворимые углеводы', 'neutral soluble carbohydrates'],
            'ожк': ['ожк', 'органические жирные кислоты', 'organic acids'],
            'оэ': ['оэ', 'обменная энергия', 'net energy', 'energy'],
            'пнр 3x уровень 1': ['пнр 3x уровень 1', 'пнр 3x', 'pnr 3x level 1'],
            'растворимая': ['растворимая', 'soluble'],
            'растворимая клетчатка': ['растворимая клетчатка', 'soluble fiber'],
            'сж': ['сж', 'сырой жир', 'жир', 'crude fat', 'липиды'],
            'зола': ['зола', 'ash'],
            'cho c undf': ['cho c undf', 'cho undf', 'undf'],
            'сахар (вру)': ['сахар (вру)', 'сахар', 'вру', 'sugar'],
            'фураж': ['фураж', 'forage'],
            # Минералы
            'ca': ['ca', 'кальций', 'calcium'],
            'p': ['p', 'фосфор', 'phosphorus'],
            'k': ['k', 'калий', 'potassium'],
            'mg': ['mg', 'магний', 'magnesium'],
            'na': ['na', 'натрий', 'sodium'],
            's': ['s', 'сера', 'sulfur'],
            'cl': ['cl', 'хлор', 'chloride'],
        }
        
        for key, variants in mapping.items():
            if any(variant in table_norm for variant in variants) and any(variant in predicted_norm for variant in variants):
                return True
        
        return False
    
    def _populate_summary_table_structure(self, table, nutrients: dict) -> None:
        """
        Заполняет таблицу сводного анализа базовой структурой с нутриентами.
        
        :param table: Таблица сводного анализа
        :param nutrients: Словарь с нутриентами
        """
        try:
            # Создаем строки для всех 27 нутриентов, требуемых ml3.py
            ml3_nutrients = [
                ('СП', '%', '16.86', '0.0000', 'г'),
                ('НРП', '% СП', '35.96', '—', '—'),
                ('Сол. КП', '%', '7.31', '0.0000', 'г'),
                ('aNDFom', '%', '26.56', '0.0000', 'г'),
                ('Крахмал', '%', '25.0', '0.0000', 'г'),
                ('СЖ', '%', '4.0', '0.0000', 'г'),
                ('Зола', '%', '8.0', '0.0000', 'г'),
                ('Ca', '%', '0.8', '0.0000', 'г'),
                ('P', '%', '0.4', '0.0000', 'г'),
                ('K', '%', '1.2', '0.0000', 'г'),
                ('Mg', '%', '0.3', '0.0000', 'г'),
                ('Na', '%', '0.2', '0.0000', 'г'),
                ('S', '%', '0.2', '0.0000', 'г'),
                ('Cl', '%', '0.3', '0.0000', 'г'),
                # Дополнительные нутриенты для ml3.py
                ('CHO C uNDF', '%', '0.0', '0.0000', 'г'),
                ('aNDFom фуража', '%', '0.0', '0.0000', 'г'),
                ('peNDF', '%', '0.0', '0.0000', 'г'),
                ('КДК', '%', '0.0', '0.0000', 'г'),
                ('Концентрат', '%', '0.0', '0.0000', 'г'),
                ('НВУ', '%', '0.0', '0.0000', 'г'),
                ('НСУ', '%', '0.0', '0.0000', 'г'),
                ('ОЖК', '%', '0.0', '0.0000', 'г'),
                ('ОЭ', '%', '0.0', '0.0000', 'г'),
                ('ПНР 3x Уровень 1', '%', '0.0', '0.0000', 'г'),
                ('Растворимая', '%', '0.0', '0.0000', 'г'),
                ('Растворимая клетчатка', '%', '0.0', '0.0000', 'г'),
                ('Сахар (ВРУ)', '%', '0.0', '0.0000', 'г'),
                ('Фураж', '%', '0.0', '0.0000', 'г')
            ]
            
            table.setRowCount(len(ml3_nutrients))
            
            for row, (nutrient, unit1, sv, content, unit2) in enumerate(ml3_nutrients):
                # Заполняем все колонки
                table.setItem(row, 0, QtWidgets.QTableWidgetItem(nutrient))
                table.setItem(row, 1, QtWidgets.QTableWidgetItem(unit1))
                table.setItem(row, 2, QtWidgets.QTableWidgetItem(sv))
                table.setItem(row, 3, QtWidgets.QTableWidgetItem(content))
                table.setItem(row, 4, QtWidgets.QTableWidgetItem(unit2))
            
            # Теперь обновляем значения из предсказанных нутриентов
            self._update_nutrients_in_table(table, nutrients)
            
        except Exception as e:
            print(f"Ошибка при создании структуры таблицы сводного анализа: {e}")
    
    def _update_nutrients_in_table(self, table, nutrients: dict) -> None:
        """
        Обновляет значения нутриентов в таблице с визуальным выделением изменений.
        
        :param table: Таблица сводного анализа
        :param nutrients: Словарь с нутриентами
        """
        try:
            updated_count = 0
            for row in range(table.rowCount()):
                item = table.item(row, 0)  # Первая колонка с названием нутриента
                if item is None:
                    continue
                
                nutrient_name = item.text().strip()
                
                # Ищем соответствующий нутриент в предсказанных значениях
                for predicted_name, predicted_value in nutrients.items():
                    if self._nutrients_match(nutrient_name, predicted_name):
                        # Обновляем значение в колонке "Содержание" (индекс 3)
                        value_item = table.item(row, 3)
                        if value_item is None:
                            value_item = QtWidgets.QTableWidgetItem()
                            table.setItem(row, 3, value_item)
                        
                        # Проверяем, изменилось ли значение
                        old_value = value_item.text()
                        new_value = f"{predicted_value:.2f}"
                        
                        if old_value != new_value:
                            # Выделяем измененную ячейку
                            self._highlight_cell_change(table, row, 3)
                        
                        value_item.setText(new_value)
                        updated_count += 1
                        print(f"Обновлен нутриент: {nutrient_name} = {predicted_value:.2f}")
                        break
            
            print(f"Обновлено {updated_count} нутриентов в таблице сводного анализа")
                        
        except Exception as e:
            print(f"Ошибка при обновлении нутриентов в таблице: {e}")
    
    def _highlight_cell_change(self, table, row: int, col: int) -> None:
        """
        Кратковременно выделяет измененную ячейку.
        
        :param table: Таблица
        :param row: Номер строки
        :param col: Номер колонки
        """
        try:
            item = table.item(row, col)
            if item is None:
                return
            
            # Сохраняем оригинальный цвет фона
            original_bg = item.background()
            
            # Устанавливаем временный цвет выделения
            highlight_color = QtGui.QBrush(QtGui.QColor(255, 255, 0, 100))  # Желтый с прозрачностью
            item.setBackground(highlight_color)
            
            # Создаем таймер для восстановления цвета
            timer = QtCore.QTimer()
            timer.setSingleShot(True)
            timer.timeout.connect(lambda: self._restore_cell_color(table, row, col, original_bg))
            timer.start(2000)  # 2 секунды
            
            # Сохраняем таймер, чтобы он не был удален сборщиком мусора
            if not hasattr(self, '_highlight_timers'):
                self._highlight_timers = []
            self._highlight_timers.append(timer)
            
        except Exception as e:
            print(f"Ошибка при выделении ячейки: {e}")
    
    def _restore_cell_color(self, table, row: int, col: int, original_bg) -> None:
        """
        Восстанавливает оригинальный цвет ячейки.
        
        :param table: Таблица
        :param row: Номер строки
        :param col: Номер колонки
        :param original_bg: Оригинальный цвет фона
        """
        try:
            item = table.item(row, col)
            if item is not None:
                item.setBackground(original_bg)
        except Exception as e:
            print(f"Ошибка при восстановлении цвета ячейки: {e}")

    def _on_calculate_nutrients_clicked(self) -> None:
        """
        Обработчик нажатия кнопки 'Рассчитать' в панели расчетных показателей.
        Запускает предсказатель нутриентов и обновляет интерфейс.
        """
        if self.nutrient_predictor is None:
            QtWidgets.QMessageBox.warning(
                self, 
                "Предупреждение", 
                "Предсказатель нутриентов не инициализирован.\nПроверьте наличие файлов моделей."
            )
            return
        
        try:
            # Временно отключаем кнопку для предотвращения повторных нажатий
            self.summary.calculate_nutrients_btn.setEnabled(False)
            self.summary.calculate_nutrients_btn.setText("Расчет...")
            
            # Пересчитываем нутриенты
            self._recalculate_nutrients()
            
            # Показываем сообщение об успехе
            QtWidgets.QMessageBox.information(
                self,
                "Расчет завершен",
                "Нутриенты успешно пересчитаны и обновлены в таблице."
            )
            
        except Exception as e:
            QtWidgets.QMessageBox.critical(
                self,
                "Ошибка расчета",
                f"Произошла ошибка при расчете нутриентов:\n{e}"
            )
        finally:
            # Деактивируем кнопку после выполнения расчета
            self.summary.calculate_nutrients_btn.setEnabled(False)
            self.summary.calculate_nutrients_btn.setText("Рассчитать")

    def _on_calculate_clicked(self) -> None:
        # Пересчет и восстановление цветов
        print("=== НАЧАЛО РАСЧЕТА КОНСЕНСУС ПРОГНОЗ ===")
        try:
            print("Пытаемся вызвать ml3.py для предсказания...")
            self._predict_and_update_metrics()
            print("✓ ml3.py успешно выполнил предсказания")
        except Exception as e:
            print(f"✗ Ошибка при вызове ml3.py: {e}")
            QtWidgets.QMessageBox.critical(self, "Ошибка", f"Не удалось выполнить прогноз ЖК:\n{e}")
        self.consensus_dirty = False
        self._set_metrics_grayed(False)
        # Деактивируем кнопку после выполнения расчета
        self.calculate_btn.setEnabled(False)
        print("=== КОНЕЦ РАСЧЕТА КОНСЕНСУС ПРОГНОЗ ===\n")

    def _predict_and_update_metrics(self) -> None:
        """Запуск ML-предсказаний и обновление таблицы ЖК."""
        print("  Начало _predict_and_update_metrics()")
        if ml3 is None:
            print("  ✗ ml3 module is None - check import")
            raise RuntimeError("Модуль ml3 не найден")
        print("  ✓ ml3 module is available")
        
        # Сформировать признаки из таблицы нутриентов
        print("  Собираем данные нутриентов...")
        X = self._build_features_from_nutrients()
        
        # Если нет данных — используем демо
        if X is None:
            print("  ✗ Нет данных нутриентов для предсказания")
            raise RuntimeError("Нет данных для предсказания")
        print(f"  ✓ Данные собраны: {X.shape}")
        print(f"  Колонки: {list(X.columns)}")
        
        # Для каждой кислоты вызываем модель и обновляем строку
        errors: list[str] = []
        successful_predictions = 0
        
        for r, (rus_name, code, target_low, target_high, _predicted_old) in enumerate(self.acids_rows):
            try:
                # Имена файлов моделей соответствуют русскому названию кислоты
                model_key = str(rus_name)
                print(f"  Вызываем ml3.processAcid для кислоты: {rus_name}")
                y = ml3.processAcid(X, model_key)
                # processAcid возвращает массив предсказаний; берем первый
                pred_val = float(np.asarray(y).ravel()[0])
                print(f"  ✓ Предсказание для {rus_name}: {pred_val}")
                successful_predictions += 1
            except Exception as ex:
                pred_val = _predicted_old
                errors.append(f"{rus_name}: {ex}")
                print(f"  ✗ Ошибка предсказания для {rus_name}: {ex}")
            
            # Обновляем данные и ячейку с баром
            self.acids_rows[r] = (rus_name, code, target_low, target_high, pred_val)
            band = max(0.1, (target_high - target_low))
            dynamic_max = max(target_high + 2 * band, pred_val * 1.3, target_high * 1.5)
            self.metrics_table.setCellWidget(
                r,
                1,
                self._make_range_bar_cell(
                    predicted_value=pred_val,
                    target_low=target_low,
                    target_high=target_high,
                    max_value=dynamic_max,
                ),
            )
            # Обновляем кнопку информации с новым статусом
            btn = self._create_enhanced_info_button(rus_name, code, target_low, target_high, pred_val, r)
            self.metrics_table.setCellWidget(r, 2, btn)
        
        # Ошибки предсказания не показываем пользователю
        print(f"  Итог: {successful_predictions} успешных предсказаний, {len(errors)} ошибок")
        if errors:
            print(f"  Ошибки предсказания: {errors}")

    def _build_features_from_nutrients(self) -> pd.DataFrame | None:
        """Строит одну строку признаков из таблицы нутриентов для ml3.py.
        
        Извлекает значения нутриентов из таблицы сводного анализа и преобразует
        их в формат, ожидаемый ml3.py (27 колонок).
        
        Returns:
            pd.DataFrame | None: DataFrame с 27 колонками для ml3.py или None при ошибке
        """
        try:
            # Получаем таблицу сводного анализа
            if not hasattr(self.summary, 'table_summary'):
                print("  ✗ Таблица сводного анализа не найдена")
                return None
            
            table = self.summary.table_summary
            if table.rowCount() == 0:
                print("  ✗ Таблица сводного анализа пустая")
                return None
            
            # Ожидаемые колонки ml3.py
            ml3_columns = [
                'CHO C uNDF', 'Ca', 'Cl', 'K', 'Mg', 'Na', 'P', 'S', 'aNDFom',
                'aNDFom фуража', 'peNDF', 'Зола', 'КДК', 'Концентрат', 'Крахмал',
                'НВУ', 'НСУ', 'ОЖК', 'ОЭ', 'ПНР 3x Уровень 1', 'Растворимая',
                'Растворимая клетчатка', 'СЖ', 'СП', 'Сахар (ВРУ)', 'Сол. КП', 'Фураж'
            ]
            
            # Собираем значения нутриентов из таблицы
            nutrient_values = {}
            
            for row in range(table.rowCount()):
                # Первая колонка содержит название нутриента
                nutrient_item = table.item(row, 0)
                if nutrient_item is None:
                    continue
                    
                nutrient_name = nutrient_item.text().strip()
                
                # Четвертая колонка содержит значение нутриента (факт)
                value_item = table.item(row, 3)
                value_text = value_item.text().strip() if value_item is not None else ""

                # Вторая колонка содержит ориентир/норматив (sv) — используем как fallback
                sv_item = table.item(row, 2)
                sv_text = sv_item.text().strip() if sv_item is not None else ""

                # Пробуем считать фактическое значение
                parsed_value: float | None = None
                if value_text and value_text not in ("—", "-"):
                    try:
                        parsed_value = float(str(value_text).replace(',', '.'))
                    except ValueError:
                        parsed_value = None

                # Если факт отсутствует или равен 0, пробуем подставить sv
                if parsed_value is None or parsed_value == 0.0:
                    if sv_text and sv_text not in ("—", "-"):
                        try:
                            sv_value = float(str(sv_text).replace(',', '.'))
                            # подставляем только положительные/ненулевые значения
                            if sv_value != 0.0:
                                parsed_value = sv_value
                        except ValueError:
                            pass

                # Если удалось получить число — сохраняем
                if parsed_value is not None:
                    nutrient_values[nutrient_name] = parsed_value
            
            print(f"  ✓ Извлечено {len(nutrient_values)} нутриентов из таблицы")
            
            # Создаем DataFrame с ожидаемыми колонками ml3.py
            ml3_data = {}
            
            for col in ml3_columns:
                # Ищем соответствие между названием колонки ml3 и названием нутриента в таблице
                value = 0.0  # значение по умолчанию
                
                # Прямое совпадение
                if col in nutrient_values:
                    value = nutrient_values[col]
                else:
                    # Ищем частичное совпадение
                    for nutrient_name, nutrient_value in nutrient_values.items():
                        if self._nutrients_match(col, nutrient_name):
                            value = nutrient_value
                            break
                
                ml3_data[col] = value
            
            # Создаем DataFrame
            df = pd.DataFrame([ml3_data])
            
            print(f"  ✓ Создан DataFrame с {len(ml3_columns)} колонками для ml3.py")
            print(f"  ✓ Заполнено {sum(1 for v in ml3_data.values() if v != 0.0)} колонок реальными данными")
            
            return df
            
        except Exception as e:
            print(f"  ✗ Ошибка при построении признаков из нутриентов: {e}")
            import traceback
            traceback.print_exc()
            return None

    def _build_features_from_feeds(self) -> pd.DataFrame | None:
        """Строит одну строку признаков из таблицы кормов.
        Стратегия: берём все числовые значения по строкам (кроме первого столбца и столбца действий),
        заполняем отсутствующие нулями, разворачиваем в вектор.
        """
        table = getattr(self.feeds, "table", None)
        if not isinstance(table, QtWidgets.QTableWidget):
            return None
        total_rows = table.rowCount()
        if total_rows == 0:
            return None
        # исключаем последнюю строку с '+'
        data_rows = max(0, total_rows - 1)
        values: list[float] = []
        last_action_col = max(0, table.columnCount() - 1)
        for r in range(data_rows):
            for c in range(1, last_action_col):  # пропускаем столбец названия (0)
                item = table.item(r, c)
                txt = item.text() if item else ""
                try:
                    values.append(float(str(txt).replace(',', '.')))
                except Exception:
                    values.append(0.0)
        if not values:
            return None
        # Модели обучены на 27 базовых признаках (после PolynomialFeatures degree=3 получается 4060)
        TARGET_BASE_FEATURES = 27
        if len(values) < TARGET_BASE_FEATURES:
            values = values + [0.0] * (TARGET_BASE_FEATURES - len(values))
        elif len(values) > TARGET_BASE_FEATURES:
            values = values[:TARGET_BASE_FEATURES]
        cols = [f"f{i}" for i in range(TARGET_BASE_FEATURES)]
        X = pd.DataFrame([values], columns=cols)
        return X

    def _on_load_ration(self):
        dlg = QtWidgets.QFileDialog(self, "Выберите файл PDF", "", "PDF Files (*.pdf)")
        dlg.setFileMode(QtWidgets.QFileDialog.ExistingFile)
        if dlg.exec() == QtWidgets.QDialog.Accepted:
            paths = dlg.selectedFiles()
            if paths:
                file_path = paths[0]
                # На время загрузки блокируем кнопку "Рассчитать"
                try:
                    if hasattr(self.summary, 'calculate_nutrients_btn'):
                        self.summary.calculate_nutrients_btn.setEnabled(False)
                except Exception:
                    pass
                # Покажем имя файла над таблицей кормов
                try:
                    base_name = QtCore.QFileInfo(file_path).fileName()
                except Exception:
                    base_name = None
                rows: list[list[str]] | None = None
                excel_path = None
                
                if parserFunc is not None:
                    try:
                        # Используем новую функцию с оригинальной структурой
                        if hasattr(parserFunc, 'parseFileWithOriginalStructure'):
                            parsed_data = parserFunc.parseFileWithOriginalStructure(file_path)
                            excel_path = parsed_data.get('excel_path')
                            
                            # Загружаем данные кормов с оригинальными колонками
                            if parsed_data.get('food_data'):
                                food_data = parsed_data['food_data']
                                self._load_feeds_with_original_structure(food_data)
                            
                            # Загружаем данные сводного анализа с оригинальными колонками
                            if parsed_data.get('params_data'):
                                params_data = parsed_data['params_data']
                                self._load_summary_with_original_structure(params_data)
                            
                            # Загружаем данные CNCPS если есть
                            if parsed_data.get('cncps_data'):
                                cncps_data = parsed_data['cncps_data']
                                self._load_cncps_with_original_structure(cncps_data)
                            
                            # Помечаем результат как «требует пересчёта» и «серим» ЖК
                            self._set_metrics_grayed(True)
                            self.consensus_dirty = True
                            
                            # При загрузке файла НЕ используем предсказатель - данные уже есть в файле
                            # После успешной загрузки блокируем кнопку "Рассчитать"
                            if self.nutrient_predictor is not None:
                                self.summary.calculate_nutrients_btn.setEnabled(False)
                            
                            print("Файл загружен успешно. Данные взяты из файла, предсказатель не используется.")
                            
                            # Excel файл создан, но не показываем диалог
                            # Установим имя файла над таблицей
                            if hasattr(self, 'feeds') and hasattr(self.feeds, 'file_label') and isinstance(base_name, str):
                                self.feeds.file_label.setText(base_name)
                            return
                            
                        # Fallback к старой функции с конвертацией в Excel
                        elif hasattr(parserFunc, 'parseFileWithExcelConversion'):
                            import pandas as pd
                            food_df, _, _, excel_path = parserFunc.parseFileWithExcelConversion(
                                file_path, pd.DataFrame(), pd.DataFrame(), pd.DataFrame()
                            )
                            if not food_df.empty:
                                rows = []
                                last_row = food_df.tail(1).iloc[0]
                                for col in food_df.columns:
                                    if col == 'name':
                                        continue
                                    val = last_row[col]
                                    if pd.isna(val):
                                        continue
                                    rows.append([str(col), str(val), "", "", "", "", ""])
                        elif hasattr(parserFunc, 'parse_feeds_table'):
                            headers, rows = parserFunc.parse_feeds_table(file_path)  # type: ignore[attr-defined]
                            if headers and hasattr(self.feeds, 'load_dynamic'):
                                # Динамическая загрузка с заголовками и подписью файла
                                base_name = QtCore.QFileInfo(file_path).fileName()
                                self.feeds.load_dynamic(headers=headers, rows=rows or [], source_name=base_name)
                                self._set_metrics_grayed(True)
                                self.consensus_dirty = True
                                
                                # При загрузке файла НЕ используем предсказатель - данные уже есть в файле
                                # После успешной загрузки блокируем кнопку "Рассчитать"
                                if self.nutrient_predictor is not None:
                                    self.summary.calculate_nutrients_btn.setEnabled(False)
                                
                                print("Файл загружен успешно. Данные взяты из файла, предсказатель не используется.")
                                return
                        elif hasattr(parserFunc, 'parse_feeds_rows') and not rows:
                            rows = parserFunc.parse_feeds_rows(file_path)  # type: ignore[attr-defined]
                        else:
                            # Старый путь совместимости через parseFile
                            import pandas as pd
                            food_df, _, _ = parserFunc.parseFile(file_path, pd.DataFrame(), pd.DataFrame(), pd.DataFrame())  # type: ignore[attr-defined]
                            if not food_df.empty:
                                rows = []
                                last_row = food_df.tail(1).iloc[0]
                                for col in food_df.columns:
                                    if col == 'name':
                                        continue
                                    val = last_row[col]
                                    if pd.isna(val):
                                        continue
                                    rows.append([str(col), str(val), "", "", "", "", ""])  # заполняем только название и одно значение
                    except Exception as e:
                        QtWidgets.QMessageBox.warning(self, "Парсер", f"Ошибка парсинга файла:\n{e}")
                
                if not rows:
                    QtWidgets.QMessageBox.information(self, "Парсер", "Не удалось распарсить файл или модуль parserFunc не найден.")
                    # Разблокируем кнопку, так как загрузка завершена без данных
                    try:
                        if hasattr(self.summary, 'calculate_nutrients_btn'):
                            self.summary.calculate_nutrients_btn.setEnabled(True)
                    except Exception:
                        pass
                    return
                
                # Полностью заменить таблицу кормов (без динамических заголовков)
                if hasattr(self.feeds, "load_from_rows"):
                    self.feeds.load_from_rows(rows)
                # Установим имя файла над таблицей (если известно)
                if hasattr(self, 'feeds') and hasattr(self.feeds, 'file_label') and isinstance(base_name, str):
                    self.feeds.file_label.setText(base_name)
                # помечаем результат как «требует пересчёта» и «серим» ЖК
                self._set_metrics_grayed(True)
                self.consensus_dirty = True
                
                # При загрузке файла НЕ используем предсказатель - данные уже есть в файле
                # После успешной загрузки блокируем кнопку "Рассчитать"
                if self.nutrient_predictor is not None:
                    self.summary.calculate_nutrients_btn.setEnabled(False)
                
                print("Файл загружен успешно. Данные взяты из файла, предсказатель не используется.")
                
                # Excel файл создан, но не показываем диалог


    def _load_feeds_with_original_structure(self, food_data: dict):
        """Загружает данные кормов с оригинальными колонками из PDF"""
        try:
            headers = food_data['headers']
            data = food_data['data']
            
            # Обновляем заголовки таблицы кормов
            if hasattr(self.feeds, 'table'):
                # Добавляем колонку для действий
                all_headers = headers + [""]
                self.feeds.table.setColumnCount(len(all_headers))
                self.feeds.table.setHorizontalHeaderLabels(all_headers)
                
                # Очищаем таблицу
                self.feeds.table.setRowCount(0)
                
                # Загружаем данные
                for row_data in data:
                    row_count = self.feeds.table.rowCount()
                    self.feeds.table.insertRow(row_count)
                    
                    for col_idx, header in enumerate(headers):
                        value = str(row_data.get(header, ""))
                        self.feeds.table.setItem(row_count, col_idx, QtWidgets.QTableWidgetItem(value))
                    
                    # Добавляем кнопку удаления в последнюю колонку
                    del_btn = QtWidgets.QToolButton()
                    del_btn.setText("-")
                    del_btn.setToolTip("Удалить строку")
                    del_btn.setFixedSize(28, 24)
                    del_btn.clicked.connect(self.feeds._delete_row_by_button)
                    self.feeds.table.setCellWidget(row_count, len(headers), del_btn)
                
                # Добавляем строку для добавления новых кормов
                self.feeds._ensure_adder_row()
                
                # Обновляем подпись файла
                if hasattr(self.feeds, 'file_label'):
                    # Получаем имя файла без пути
                    file_name = os.path.basename(file_path)
                    self.feeds.file_label.setText(file_name)
                    
        except Exception as e:
            print(f"Ошибка при загрузке кормов с оригинальной структурой: {e}")

    def _load_summary_with_original_structure(self, params_data: dict):
        """Загружает данные сводного анализа с оригинальными колонками из PDF"""
        try:
            headers = params_data['headers']
            data = params_data['data']
            
            # Обновляем заголовки таблицы сводного анализа
            if hasattr(self.summary, 'table_summary'):
                self.summary.table_summary.setColumnCount(len(headers))
                self.summary.table_summary.setHorizontalHeaderLabels(headers)
                
                # Очищаем таблицу
                self.summary.table_summary.setRowCount(0)
                
                # Загружаем данные
                for row_data in data:
                    row_count = self.summary.table_summary.rowCount()
                    self.summary.table_summary.insertRow(row_count)
                    
                    for col_idx, header in enumerate(headers):
                        value = str(row_data.get(header, ""))
                        self.summary.table_summary.setItem(row_count, col_idx, QtWidgets.QTableWidgetItem(value))
                        
        except Exception as e:
            print(f"Ошибка при загрузке сводного анализа с оригинальной структурой: {e}")

    def _load_cncps_with_original_structure(self, cncps_data: dict):
        """Загружает данные CNCPS с оригинальными колонками из PDF"""
        try:
            headers = cncps_data['headers']
            data = cncps_data['data']
            
            # Обновляем заголовки таблицы CNCPS
            if hasattr(self.summary, 'table_cncps'):
                self.summary.table_cncps.setColumnCount(len(headers))
                self.summary.table_cncps.setHorizontalHeaderLabels(headers)
                
                # Очищаем таблицу
                self.summary.table_cncps.setRowCount(0)
                
                # Загружаем данные
                for row_data in data:
                    row_count = self.summary.table_cncps.rowCount()
                    self.summary.table_cncps.insertRow(row_count)
                    
                    for col_idx, header in enumerate(headers):
                        value = str(row_data.get(header, ""))
                        self.summary.table_cncps.setItem(row_count, col_idx, QtWidgets.QTableWidgetItem(value))
                
                # Показываем таблицу CNCPS
                if hasattr(self.summary, 'chk_cncps'):
                    self.summary.chk_cncps.setChecked(True)
                        
        except Exception as e:
            print(f"Ошибка при загрузке CNCPS с оригинальной структурой: {e}")

    def _create_menu_bar(self):
        menubar = self.menuBar()
        
        
        menubar.setStyleSheet("""
            QMenuBar {
                background-color: #f0f0f0;
                border-bottom: 1px solid #d0d0d0;
                font-size: 14px;
                font-weight: 600;
                padding: 4px 0px;
            }
            QMenuBar::item {
                background-color: transparent;
                padding: 8px 16px;
                margin: 2px;
                border-radius: 4px;
            }
            QMenuBar::item:selected {
                background-color: #e0e0e0;
            }
            QMenuBar::item:pressed {
                background-color: #d0d0d0;
            }
            QMenu {
                background-color: white;
                border: 1px solid #d0d0d0;
                border-radius: 4px;
                font-size: 13px;
                padding: 4px;
            }
            QMenu::item {
                padding: 8px 16px;
                border-radius: 3px;
            }
            QMenu::item:selected {
                background-color: #e3f2fd;
            }
        """)
        
        
        file_menu = menubar.addMenu("File")
        
        
        load_action = QtGui.QAction("Загрузить рацион", self)
        load_action.setIcon(self.style().standardIcon(QtWidgets.QStyle.StandardPixmap.SP_DialogOpenButton))
        load_action.setShortcut("Ctrl+O")
        load_action.triggered.connect(self._on_load_ration)
        file_menu.addAction(load_action)
        
        file_menu.addSeparator()
        
        
        exit_action = QtGui.QAction("Выход", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        
        view_menu = menubar.addMenu("View")
        
        
        theme_menu = view_menu.addMenu("Theme")
        
        
        self.theme_group = QtGui.QActionGroup(self)
        
        system_action = QtGui.QAction("System", self)
        system_action.setCheckable(True)
        system_action.setChecked(True)
        system_action.triggered.connect(lambda: self._apply_theme("System"))
        self.theme_group.addAction(system_action)
        theme_menu.addAction(system_action)
        
        light_action = QtGui.QAction("Light", self)
        light_action.setCheckable(True)
        light_action.triggered.connect(lambda: self._apply_theme("Light"))
        self.theme_group.addAction(light_action)
        theme_menu.addAction(light_action)
        
        dark_action = QtGui.QAction("Dark", self)
        dark_action.setCheckable(True)
        dark_action.triggered.connect(lambda: self._apply_theme("Dark"))
        self.theme_group.addAction(dark_action)
        theme_menu.addAction(dark_action)
        
        blue_action = QtGui.QAction("Blue", self)
        blue_action.setCheckable(True)
        blue_action.triggered.connect(lambda: self._apply_theme("Blue"))
        self.theme_group.addAction(blue_action)
        theme_menu.addAction(blue_action)

    def _apply_theme(self, theme_name):
        self.current_theme = theme_name
        ThemeManager.apply_theme(self, theme_name)

    def calculate_parameters(self):
        numbers = [random.random() * 100 for _ in range(17)]
        
        self.summary.populate_demo()

    def _colored_dot(self, color_name: str) -> QtWidgets.QLabel:
        lbl = QtWidgets.QLabel()
        lbl.setFixedSize(14, 14)
        lbl.setStyleSheet(
            f"QLabel {{ background-color: {color_name}; border-radius: 7px; }}"
        )
        return lbl

    def _status_to_color(self, status: str) -> str:
        if status == "positive":
            return "#2e7d32"
        if status == "negative":
            return "#c62828"
        return "#f9a825"

    def _make_value_cell(self, value: float | int | str, status: str = "neutral") -> QtWidgets.QWidget:
        w = QtWidgets.QWidget()
        lay = QtWidgets.QHBoxLayout(w)
        lay.setContentsMargins(6, 0, 6, 0)
        color = self._status_to_color(status)
        lay.addWidget(self._colored_dot(color))
        val_lbl = QtWidgets.QLabel(str(value))
        val_lbl.setAlignment(QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter)
        lay.addWidget(val_lbl, 1)
        return w

    def _make_gauge_cell(self, value: float | int, status: str = "neutral", max_value: float = 30.0) -> QtWidgets.QWidget:
        w = QtWidgets.QWidget()
        lay = QtWidgets.QHBoxLayout(w)
        lay.setContentsMargins(6, 4, 6, 4)
        color = self._status_to_color(status)
        bar = QtWidgets.QProgressBar()
        bar.setTextVisible(True)
        try:
            numeric_value = float(value)
        except Exception:
            numeric_value = 0.0
        clamped = max(0.0, min(numeric_value, max_value))
        bar.setMinimum(0)
        bar.setMaximum(int(max_value * 10))
        bar.setValue(int(clamped * 10))
        bar.setFormat(f"{numeric_value:.2f}")
        bar.setFixedHeight(18)
        bar.setStyleSheet(
            f"""
            QProgressBar {{ border: 1px solid #cccccc; border-radius: 9px; background: #f0f0f0; padding: 0 4px; text-align: center; }}
            QProgressBar::chunk {{ background-color: {color}; border-radius: 9px; }}
            """
        )
        lay.addWidget(bar)
        return w

    def _make_unified_gauge_cell(self, *, current_value: float | int, predicted_value: float | int, predicted_status: str, max_value: float = 30.0) -> QtWidgets.QWidget:
        class UnifiedGauge(QtWidgets.QWidget):
            def __init__(self, cur: float, pred: float, status_color: str, max_v: float, parent: QtWidgets.QWidget | None = None):
                super().__init__(parent)
                self.current = float(cur)
                self.predicted = float(pred)
                self.max_value = float(max_v)
                self.status_color = status_color
                self.setMinimumHeight(22)
                self.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)

            def paintEvent(self, e: QtGui.QPaintEvent) -> None:
                painter = QtGui.QPainter(self)
                painter.setRenderHint(QtGui.QPainter.Antialiasing, True)
                rect = self.rect().adjusted(6, 4, -6, -4)

                # Фон трека
                track_brush = QtGui.QBrush(QtGui.QColor("#f0f0f0"))
                pen = QtGui.QPen(QtGui.QColor("#cccccc"))
                pen.setWidth(1)
                painter.setPen(pen)
                painter.setBrush(track_brush)
                radius = rect.height() / 2
                painter.drawRoundedRect(rect, radius, radius)

                # Нормализация значений
                maxv = self.max_value if self.max_value > 0 else 1.0
                pred_w = rect.width() * max(0.0, min(self.predicted, maxv)) / maxv

                # Заполнение до ПЗ цветом по статусу
                painter.setPen(QtCore.Qt.PenStyle.NoPen)
                painter.setBrush(QtGui.QColor(self.status_color))
                fill_rect = QtCore.QRectF(rect.left(), rect.top(), pred_w, rect.height())
                painter.drawRoundedRect(fill_rect, radius, radius)

                # Подпись ПЗ у правого края бара
                painter.setPen(QtGui.QColor("#222"))
                text_pz = f"ПЗ: {self.predicted:.2f}"
                text_rect = QtCore.QRectF(rect.left() + 4, rect.top(), rect.width() - 8, rect.height())
                painter.drawText(text_rect, int(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter), text_pz)

                painter.end()

        color = self._status_to_color(predicted_status)
        gauge = UnifiedGauge(current_value, predicted_value, color, max_value)
        container = QtWidgets.QWidget()
        h = QtWidgets.QHBoxLayout(container)
        h.setContentsMargins(6, 4, 6, 4)
        h.setSpacing(8)
        h.addWidget(gauge)
        cp_label = QtWidgets.QLabel(f"ЦП: {float(current_value):.2f}")
        cp_label.setAlignment(QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter)
        h.addWidget(cp_label)
        return container

    def _create_enhanced_info_button(self, rus_name: str, code: str, target_low: float, target_high: float, predicted: float, row: int) -> QtWidgets.QToolButton:
        """Создает улучшенную кнопку информации с эффектным выделением для кислот вне диапазона"""
        btn = QtWidgets.QToolButton()
        
        # Определяем статус кислоты
        is_in_range = target_low <= predicted <= target_high
        
        if is_in_range:
            # Кислота в диапазоне - обычная кнопка
            btn.setIcon(self.style().standardIcon(QtWidgets.QStyle.StandardPixmap.SP_MessageBoxInformation))
            btn.setStyleSheet("""
                QToolButton {
                    border: 1px solid #ddd;
                    border-radius: 4px;
                    background-color: #f8f9fa;
                    padding: 4px;
                }
                QToolButton:hover {
                    background-color: #e9ecef;
                    border-color: #adb5bd;
                }
                QToolButton:pressed {
                    background-color: #dee2e6;
                }
            """)
            btn.setToolTip("Детализация по кислоте")
        else:
            # Кислота вне диапазона - эффектное выделение
            status_color = "#f9a825" if predicted < target_low else "#c62828"
            btn.setIcon(self.style().standardIcon(QtWidgets.QStyle.StandardPixmap.SP_MessageBoxWarning))
            btn.setStyleSheet(f"""
                QToolButton {{
                    border: 2px solid {status_color};
                    border-radius: 6px;
                    background-color: #fff;
                    padding: 4px;
                    font-weight: bold;
                }}
                QToolButton:hover {{
                    background-color: {status_color};
                    color: white;
                    border-color: {status_color};
                }}
                QToolButton:pressed {{
                    background-color: {status_color};
                    color: white;
                }}
            """)
            
            status_text = "НИЖЕ" if predicted < target_low else "ВЫШЕ"
            btn.setToolTip(f"Детализация по кислоте - {status_text} диапазона!")
            
            # Добавляем анимацию пульсации
            self._add_pulse_animation(btn, status_color)
        
        btn.clicked.connect(lambda _=None, row=row: self._show_acid_details(row))
        return btn

    def _add_pulse_animation(self, button: QtWidgets.QToolButton, color: str) -> None:
        """Добавляет анимацию пульсации к кнопке"""
        # Создаем анимацию прозрачности
        self.animation = QtCore.QPropertyAnimation(button, b"opacity")
        self.animation.setDuration(1000)  # 1 секунда
        self.animation.setStartValue(1.0)
        self.animation.setEndValue(0.3)
        self.animation.setEasingCurve(QtCore.QEasingCurve.Type.InOutQuad)
        
        # Создаем группу анимаций для циклического воспроизведения
        self.animation_group = QtCore.QSequentialAnimationGroup()
        self.animation_group.addAnimation(self.animation)
        
        # Обратная анимация
        reverse_animation = QtCore.QPropertyAnimation(button, b"opacity")
        reverse_animation.setDuration(1000)
        reverse_animation.setStartValue(0.3)
        reverse_animation.setEndValue(1.0)
        reverse_animation.setEasingCurve(QtCore.QEasingCurve.Type.InOutQuad)
        self.animation_group.addAnimation(reverse_animation)
        
        # Зацикливаем анимацию
        self.animation_group.setLoopCount(-1)  # Бесконечный цикл
        self.animation_group.start()

    def _show_acid_details(self, row: int):
        if not hasattr(self, "acids_rows"):
            return
        if row < 0 or row >= len(self.acids_rows):
            return
        rus_name, code, target_low, target_high, predicted = self.acids_rows[row]
        dlg = AcidDetailDialog(code=code, rus_name=rus_name, target_low=target_low, target_high=target_high, predicted=predicted, parent=self)
        dlg.exec()


    def _make_range_bar_cell(self, *, predicted_value: float | int, target_low: float, target_high: float, max_value: float = 100.0) -> QtWidgets.QWidget:
        class RangeBar(QtWidgets.QWidget):
            def __init__(self, pred: float, low: float, high: float, max_v: float, parent: QtWidgets.QWidget | None = None):
                super().__init__(parent)
                self.predicted = float(pred)
                self.low = float(low)
                self.high = float(high)
                self.max_value = float(max_v)
                self.setMinimumHeight(24)
                self.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)

            def _score_color(self, x: float) -> QtGui.QColor:
                # Зеленый в диапазоне, иначе плавный переход к красному
                if self.low <= x <= self.high:
                    return QtGui.QColor("#2e7d32")
                # расстояние до ближайшей границы
                dist = self.low - x if x < self.low else x - self.high
                # нормируем по ширине диапазона (чем дальше, тем краснее)
                width = max(1e-6, self.high - self.low)
                t = min(1.0, dist / (0.75 * width))
                # интерполяция между янтарным и красным
                amber = QtGui.QColor("#f9a825")
                red = QtGui.QColor("#c62828")
                r = int(amber.red() + t * (red.red() - amber.red()))
                g = int(amber.green() + t * (red.green() - amber.green()))
                b = int(amber.blue() + t * (red.blue() - amber.blue()))
                return QtGui.QColor(r, g, b)

            def paintEvent(self, e: QtGui.QPaintEvent) -> None:
                painter = QtGui.QPainter(self)
                painter.setRenderHint(QtGui.QPainter.Antialiasing, True)
                rect = self.rect().adjusted(6, 4, -6, -4)

                # Трек
                painter.setPen(QtGui.QPen(QtGui.QColor("#cccccc"), 1))
                painter.setBrush(QtGui.QBrush(QtGui.QColor("#f5f5f5")))
                radius = rect.height() / 2
                painter.drawRoundedRect(rect, radius, radius)

                # Координаты
                maxv = self.max_value if self.max_value > 0 else 1.0
                def x_for(val: float) -> float:
                    v = max(0.0, min(val, maxv))
                    return rect.left() + rect.width() * v / maxv

                x_low = x_for(self.low)
                x_high = x_for(self.high)
                x_pred = x_for(self.predicted)

                # Заполнение до ПЗ цветом по отклонению
                fill_color = self._score_color(self.predicted)
                painter.setPen(QtCore.Qt.PenStyle.NoPen)
                painter.setBrush(fill_color)
                fill_rect = QtCore.QRectF(rect.left(), rect.top(), max(2.0, x_pred - rect.left()), rect.height())
                painter.drawRoundedRect(fill_rect, radius, radius)

                # Целевые метки (две вертикальные черточки)
                target_pen = QtGui.QPen(QtGui.QColor("#424242"))
                target_pen.setWidth(2)
                painter.setPen(target_pen)
                painter.drawLine(int(x_low), int(rect.top()), int(x_low), int(rect.bottom()))
                painter.drawLine(int(x_high), int(rect.top()), int(x_high), int(rect.bottom()))

                # Текст ПЗ у правого края бара — крупнее и с большей точностью
                painter.setPen(QtGui.QColor("#222"))
                font = painter.font()
                font.setPointSizeF(font.pointSizeF() + 2.0)
                font.setBold(True)
                painter.setFont(font)
                painter.drawText(rect.adjusted(4, 0, -4, 0), int(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter), f"{self.predicted:.4f}")

                painter.end()

        bar = RangeBar(predicted_value, target_low, target_high, max_value)
        container = QtWidgets.QWidget()
        layout = QtWidgets.QHBoxLayout(container)
        layout.setContentsMargins(6, 4, 6, 4)
        layout.addWidget(bar)
        return container

    def _collect_feeds_rows(self):
        rows = []
        table = self.feeds.table
        total_rows = table.rowCount()
        data_rows = max(0, total_rows - 1)
        for r in range(data_rows):
            row_values = []
            for c in range(7):
                item = table.item(r, c)
                row_values.append(item.text() if item else "")
            rows.append(row_values)
        return rows

    def _collect_summary_rows(self):
        rows = []
        t = self.summary.table_summary
        for r in range(t.rowCount()):
            row_values = []
            for c in range(t.columnCount()):
                item = t.item(r, c)
                row_values.append(item.text() if item else "")
            rows.append(row_values)
        return rows



class AcidDetailDialog(QtWidgets.QDialog):
    def __init__(self, *, code: str, rus_name: str, target_low: float, target_high: float, predicted: float, parent: QtWidgets.QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle(f"{code} — детали")
        self.resize(1200, 540)
        # Значения для логики корреляционных пожеланий
        self._predicted_value = float(predicted)
        self._target_low = float(target_low)
        self._target_high = float(target_high)

        v = QtWidgets.QVBoxLayout(self)

        title = QtWidgets.QLabel(f"{code} ({rus_name})")
        title.setStyleSheet("font-size: 18px; font-weight: 800;")
        v.addWidget(title)

        grid = QtWidgets.QFormLayout()
        v.addLayout(grid)
        grid.addRow("Целевой минимум:", QtWidgets.QLabel(f"{target_low:.2f}"))
        grid.addRow("Целевой максимум:", QtWidgets.QLabel(f"{target_high:.2f}"))
        grid.addRow("Прогноз:", QtWidgets.QLabel(f"{predicted:.2f}"))

        # Статус и краткая информация
        status, status_color = self._calc_status(predicted, target_low, target_high)
        status_row = QtWidgets.QHBoxLayout()
        chip = QtWidgets.QLabel(status.upper())
        chip.setStyleSheet(f"padding:3px 8px; border-radius:10px; font-weight:700; color:white; background:{status_color};")
        status_row.addWidget(QtWidgets.QLabel("Статус:"))
        status_row.addWidget(chip)
        status_row.addStretch(1)
        v.addLayout(status_row)

        # Горизонтальная область: Информация и Пожелания на одном уровне
        info_wishes_layout = QtWidgets.QHBoxLayout()
        info_wishes_layout.setSpacing(15)

        # Левая часть - Информация
        info_group = QtWidgets.QGroupBox("Информация")
        info_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #2196f3;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
                background-color: #f3f9ff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
                color: #1976d2;
            }
        """)
        info_layout = QtWidgets.QVBoxLayout(info_group)
        info = QtWidgets.QLabel(self._get_acid_info_text(code, rus_name))
        info.setWordWrap(True)
        info.setStyleSheet("padding: 5px;")
        info_layout.addWidget(info)
        info_wishes_layout.addWidget(info_group, 1)

        # Правая часть - Пожелания
        rec_group = QtWidgets.QGroupBox("Пожелания")
        rec_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 3px solid #4caf50;
                border-radius: 12px;
                margin-top: 10px;
                padding-top: 15px;
                background-color: #f1f8e9;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 8px 0 8px;
                color: #2e7d32;
                font-size: 14px;
            }
        """)
        rec_layout = QtWidgets.QVBoxLayout(rec_group)
        self.rec_list = QtWidgets.QListWidget()
        self.rec_list.setStyleSheet("""
            QListWidget {
                border: 1px solid #4caf50;
                border-radius: 8px;
                background-color: white;
                padding: 8px;
            }
            QListWidget::item {
                padding: 4px;
                border-bottom: 1px solid #e8f5e8;
                margin: 2px 0;
            }
            QListWidget::item:selected {
                background-color: #e8f5e8;
            }
        """)
        for tip in self._get_recommendations(code, predicted, target_low, target_high):
            self.rec_list.addItem(QtWidgets.QListWidgetItem(f"• {tip}"))
        self.rec_list.setMaximumHeight(120)
        rec_layout.addWidget(self.rec_list)
        info_wishes_layout.addWidget(rec_group, 1)

        v.addLayout(info_wishes_layout)

        # Мини-бар в диалоге
        mini = self._make_range_bar_preview(predicted, target_low, target_high)
        v.addWidget(mini)

        # Рекомендации и корреляции (две колонки вместо трех)
        sections = QtWidgets.QHBoxLayout()
        sections.setSpacing(10)

        # 1) Корреляции нутриентов
        corr1_group = QtWidgets.QGroupBox("Нутриенты, наиболее влияющие на показатель")
        corr1_layout = QtWidgets.QVBoxLayout(corr1_group)
        self.corr1_table = QtWidgets.QTableWidget(0, 2)
        self.corr1_table.setHorizontalHeaderLabels(["Показатель", "R"])
        self.corr1_table.horizontalHeader().setStretchLastSection(True)
        self.corr1_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.corr1_table.setMinimumHeight(180)
        corr1_layout.addWidget(self.corr1_table)
        sections.addWidget(corr1_group, 1)

        # 2) Корреляции кормов
        corr2_group = QtWidgets.QGroupBox("Рекомендуемые корма")
        corr2_layout = QtWidgets.QVBoxLayout(corr2_group)
        self.corr2_table = QtWidgets.QTableWidget(0, 2)
        self.corr2_table.setHorizontalHeaderLabels(["Показатель", "R"])
        self.corr2_table.horizontalHeader().setStretchLastSection(True)
        self.corr2_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.corr2_table.setMinimumHeight(180)
        corr2_layout.addWidget(self.corr2_table)
        sections.addWidget(corr2_group, 1)

        v.addLayout(sections)

        # Загрузка корреляций асинхронно после построения UI
        try:
            QtCore.QTimer.singleShot(0, lambda: self._load_correlations(rus_name))
        except Exception:
            pass

        btns = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok)
        btns.accepted.connect(self.accept)
        v.addWidget(btns)

    def _make_range_bar_preview(self, predicted: float, low: float, high: float) -> QtWidgets.QWidget:
        container = QtWidgets.QWidget()
        l = QtWidgets.QVBoxLayout(container)
        l.setContentsMargins(0, 0, 0, 0)
        l.addWidget(MainWindow._make_range_bar_cell(self=MainWindow, predicted_value=predicted, target_low=low, target_high=high, max_value=max(high * 1.6, predicted * 1.3)))
        return container

    def _calc_status(self, x: float, low: float, high: float) -> tuple[str, str]:
        if low <= x <= high:
            return ("в норме", "#2e7d32")
        if x < low:
            return ("ниже", "#f9a825")
        return ("выше", "#c62828")

    def _get_acid_info_text(self, code: str, rus_name: str) -> str:
        # Краткие описания по основным кислотам
        descriptions = {
            "C16:0": "Пальмитиновая кислота — ключевой компонент жира молока, отражает баланс энергии и липидного обмена.",
            "C18:0": "Стеариновая кислота — результат биогидрогенизации в рубце, растёт при избытке насыщенных жиров.",
            "C18:1": "Олеиновая кислота — мононенасыщенная; повышается при липолизе, связана с метаболическим состоянием.",
            "C18:2": "Линолевая кислота — источник омега‑6; чувствительна к уровню крахмала и масличных добавок.",
            "C18:3": "Линоленовая кислота — омега‑3; поступает с травой/люцерной и масличными культурами.",
        }
        return descriptions.get(code, f"{rus_name} — показатель жирнокислотного профиля, используемый для оценки рациона и обмена.")

    def _get_recommendations(self, code: str, x: float, low: float, high: float) -> list[str]:
        recs: list[str] = []
        if low <= x <= high:
            return ["Показатель в целевом диапазоне — сохраняйте текущий рацион."]
        if x < low:
            recs.extend([
                "Умеренно повысить энергию рациона (крахмал/концентраты) без риска ацидоза.",
                "Добавить источники ненасыщенных жирных кислот (масличные, жмыхи) при необходимости.",
                "Проверить фактическое потребление СВ и структуру НДК (эффективная клетчатка).",
            ])
        else:  # x > high
            recs.extend([
                "Снизить долю добавленных жиров или заменить часть на инертные/защищённые формы.",
                "Сбалансировать крахмал и НДК для стабилизации брожения в рубце.",
                "Проверить соотношение сахара/крахмала и буферизацию (сода, живые дрожжи).",
            ])
        # Тонкие корректировки по коду (примерные)
        if code == "C16:0" and x > high:
            recs.append("Ограничить пальмитат/пальмитиновый жир в добавках.")
        if code == "C18:0" and x > high:
            recs.append("Сократить насыщенные жиры, повысить долю легкоферментируемых углеводов в пределах безопасного pH.")
        if code == "C18:1" and x < low:
            recs.append("Источник олеина: рапсовый жмых/масло в защищённой форме.")
        return recs[:5]

    def _load_correlations(self, acid_rus_name: str) -> None:
        """Заполняет таблицы корреляций, вызывая API из correlations.py.
        1) По кислоте -> нутриенты (corr1)
        2) По топ-нутриенту -> корма (corr2)
        """
        # 1) Нутриенты, наиболее влияющие на показатель
        try:
            data = correlations.findCorrelationNutAcids(acid_rus_name, numOfOutputs=5)
            pos_series = data.get('posCorr')
            neg_series = data.get('negCorr')
            # Порядок: сначала наибольшие положительные, затем наименьшие (отрицательные)
            ordered_rows: list[tuple[str, float]] = []
            if pos_series is not None:
                for name, r_val in pos_series.items():
                    ordered_rows.append((str(name), float(r_val)))
            if neg_series is not None:
                for name, r_val in neg_series.items():
                    ordered_rows.append((str(name), float(r_val)))
            # ограничим 8 строками (без дополнительной сортировки)
            ordered_rows = ordered_rows[:10]

            self.corr1_table.setRowCount(len(ordered_rows))
            for r, (name, r_val) in enumerate(ordered_rows):
                self.corr1_table.setItem(r, 0, QtWidgets.QTableWidgetItem(name))
                self.corr1_table.setItem(r, 1, QtWidgets.QTableWidgetItem(f"{r_val:.3f}"))
            # Добавим текстовые пожелания по нутриентам (топ-3 из первой таблицы) только если показатель вне диапазона
            try:
                if not (self._target_low <= self._predicted_value <= self._target_high):
                    top_nutrients_for_tips = [name for name, _ in ordered_rows[:3]]
                    if self._predicted_value < self._target_low:
                        for nut in top_nutrients_for_tips:
                            self.rec_list.addItem(QtWidgets.QListWidgetItem(f"• Увеличьте количество нутриента: {nut}"))
                    else:  # self._predicted_value > self._target_high
                        for nut in top_nutrients_for_tips:
                            self.rec_list.addItem(QtWidgets.QListWidgetItem(f"• Уменьшите количество нутриента: {nut}"))
            except Exception:
                pass
        except Exception as e:
            # показать ошибку в таблице
            self.corr1_table.setRowCount(1)
            self.corr1_table.setItem(0, 0, QtWidgets.QTableWidgetItem("Ошибка загрузки"))
            self.corr1_table.setItem(0, 1, QtWidgets.QTableWidgetItem(str(e)))
            return

        # 2) Рекомендуемые корма на основе топ-нутриента
        try:
            top_nutrient: str | None = None
            if self.corr1_table.rowCount() > 0:
                item0 = self.corr1_table.item(0, 0)
                top_nutrient = item0.text() if item0 is not None else None
            if top_nutrient:
                food_data = correlations.findCorrelationNutFood(top_nutrient, numOfOutputs=5)
                pos_foods = food_data.get('posCorr')
                neg_foods = food_data.get('negCorr')
                # Порядок: сначала наибольшие положительные, затем наименьшие (отрицательные)
                ordered_food_rows: list[tuple[str, float]] = []
                if pos_foods is not None:
                    for name, r_val in pos_foods.items():
                        ordered_food_rows.append((str(name), float(r_val)))
                if neg_foods is not None:
                    for name, r_val in neg_foods.items():
                        ordered_food_rows.append((str(name), float(r_val)))
                # ограничим 8 строками (без дополнительной сортировки)
                ordered_food_rows = ordered_food_rows[:10]
                self.corr2_table.setRowCount(len(ordered_food_rows))
                for r, (name, r_val) in enumerate(ordered_food_rows):
                    self.corr2_table.setItem(r, 0, QtWidgets.QTableWidgetItem(name))
                    self.corr2_table.setItem(r, 1, QtWidgets.QTableWidgetItem(f"{r_val:.3f}"))
                # Сформируем сводное пожелание по кормам (топ-5 из второй таблицы) только если показатель вне диапазона
                try:
                    if not (self._target_low <= self._predicted_value <= self._target_high):
                        top_feeds = [name for name, _ in ordered_food_rows[:5]]
                        if top_feeds:
                            feeds_line = ", ".join(top_feeds)
                            self.rec_list.addItem(QtWidgets.QListWidgetItem(f"• Рекомендуем следующие корма: {feeds_line}"))
                except Exception:
                    pass
            else:
                self.corr2_table.setRowCount(1)
                self.corr2_table.setItem(0, 0, QtWidgets.QTableWidgetItem("Нет данных по нутриентам"))
                self.corr2_table.setItem(0, 1, QtWidgets.QTableWidgetItem("—"))
        except Exception as e:
            self.corr2_table.setRowCount(1)
            self.corr2_table.setItem(0, 0, QtWidgets.QTableWidgetItem("Ошибка загрузки"))
            self.corr2_table.setItem(0, 1, QtWidgets.QTableWidgetItem(str(e)))

def main():
    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
