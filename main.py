"""
Main application file for Предикт молока.
This is the entry point of the application.
"""

from __future__ import annotations
from PySide6 import QtWidgets, QtCore, QtGui
import sys
import random
import parserFunc

from params import *
import numpy as np  # for feature vector
import pandas as pd  # for ml input
try:
    import ml3  # model inference
except Exception:
    ml3 = None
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
        self.setWindowTitle("Предикт молока")
        self.resize(1280, 800)
        
        # Create menu bar
        self._create_menu_bar()
        
        # Initialize theme
        self.current_theme = "System"

        central = QtWidgets.QWidget()
        self.setCentralWidget(central)

        main_layout = QtWidgets.QVBoxLayout(central)

        # Top bar with load and optimization controls and highlighted captions
        top_bar = QtWidgets.QHBoxLayout()
        self.load_ration_btn = QtWidgets.QPushButton("Загрузить рацион")
        self.load_ration_btn.setIcon(self.style().standardIcon(QtWidgets.QStyle.StandardPixmap.SP_DialogOpenButton))
        # Make the load button larger and more prominent
        self.load_ration_btn.setMinimumHeight(44)
        self.load_ration_btn.setIconSize(QtCore.QSize(22, 22))
        self.load_ration_btn.setStyleSheet(
            """
            QPushButton { padding: 8px 16px; font-size: 14px; font-weight: 600; }
            """
        )
        top_bar.addWidget(self.load_ration_btn)
        self.load_ration_btn.clicked.connect(self._on_load_ration)

        # Emphasized caption: Current values
        self.current_values_btn = QtWidgets.QPushButton("Текущие значения")
        self.current_values_btn.setMinimumHeight(44)
        self.current_values_btn.setStyleSheet(
            """
            QPushButton { background-color: #eeeeee; border: 1px solid #cccccc; padding: 6px 12px; font-weight: 600; }
            QPushButton:hover { background-color: #e6e6e6; }
            """
        )
        top_bar.addSpacing(8)
        top_bar.addWidget(self.current_values_btn)
        top_bar.addStretch(1)
        # Оптимизация перенесена в нижний правый футер панели справа
        main_layout.addLayout(top_bar)

        splitter = QtWidgets.QSplitter()
        splitter.setOrientation(QtCore.Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter)

        # Left side
        left_panel = QtWidgets.QWidget()
        left_layout = QtWidgets.QVBoxLayout(left_panel)
        self.feeds = FeedsGroup()
        # Make feeds group expand
        self.feeds.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Expanding)
        left_layout.addWidget(self.feeds)
        # Подписываемся на изменения кормов
        self._metrics_grayed = False
        self.consensus_dirty = False
        self._suppress_feed_change = False
        self._feeds_prev_values: dict[tuple[int, int], str] = {}
        self._connect_feeds_signals()
        # Summary block under feeds
        self.summary = SummaryPanel()
        self.summary.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Preferred)
        left_layout.addWidget(self.summary)
        # Stretch factors so both reach the bottom area elegantly
        left_layout.setStretch(0, 5)
        left_layout.setStretch(1, 3)

        # Right side as tabs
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
            """
        )
        header_row.addWidget(self.calculate_btn)
        right_layout.addLayout(header_row)

        self.right_tabs = QtWidgets.QTabWidget()
        right_layout.addWidget(self.right_tabs, 1)

        # Tab 1: ЖК таблица + детализация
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
            ("Каприловая", "C8:0", 0.1, 1.0, 0.6),
            ("Каприновая", "C10:0", 0.2, 1.5, 0.9),
            ("Деценовая", "C10:1", 0.1, 1.2, 0.7),
            ("Лауриновая", "C12:0", 0.2, 1.8, 1.1),
            ("Миристиновая", "C14:0", 6.0, 12.0, 9.0),
            ("Миристолеиновая", "C14:1", 0.5, 2.0, 1.1),
            ("Пальмитиновая", "C16:0", 20.0, 35.0, 28.0),
            ("Пальмитолеиновая", "C16:1", 1.0, 4.0, 2.5),
            ("Стеариновая", "C18:0", 5.0, 15.0, 9.0),
            ("Олеиновая", "C18:1", 15.0, 35.0, 24.0),
            ("Линолевая", "C18:2", 0.5, 3.0, 1.8),
            ("Линоленовая", "C18:3", 0.2, 1.5, 0.7),
            ("Арахиновая", "C20:0", 0.1, 1.0, 0.4),
            ("Бегеновая", "C22:0", 0.1, 0.8, 0.3),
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
            btn = QtWidgets.QToolButton()
            btn.setIcon(info_icon)
            btn.setToolTip("Детализация по кислоте")
            btn.clicked.connect(lambda _=None, row=r: self._show_acid_details(row))
            self.metrics_table.setCellWidget(r, 2, btn)

        tab_table_layout.addWidget(self.metrics_table)

        # Убрали встроенный блок детализации — детали открываются отдельным диалогом по кнопке i

        self.right_tabs.addTab(tab_table, "ЖК")

        # Tab 2: Консенсус-прогноз (цветовая матрица влияния)
        tab_consensus = QtWidgets.QWidget()
        cons_layout = QtWidgets.QVBoxLayout(tab_consensus)
        cons_layout.addWidget(QtWidgets.QLabel("Влияние на кислоты"))
        grid = QtWidgets.QGridLayout()
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(8)
        cons_layout.addLayout(grid, 1)
        headers = ["", "C16:0", "C18:0", "C18:1"]
        for c, h in enumerate(headers):
            lbl = QtWidgets.QLabel(h)
            font = lbl.font(); font.setBold(True); lbl.setFont(font)
            if c == 0:
                lbl.setAlignment(QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter)
            else:
                lbl.setAlignment(QtCore.Qt.AlignHCenter | QtCore.Qt.AlignVCenter)
            grid.addWidget(lbl, 0, c)
        rows = [
            ("Кукуруза", ["negative", "neutral", "positive"]),
            ("Люцерна", ["positive", "positive", "neutral"]),
            ("Жир", ["negative", "neutral", "positive"]),
        ]
        for r, (name, effects) in enumerate(rows, start=1):
            row_label = QtWidgets.QLabel(name)
            row_label.setAlignment(QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter)
            grid.addWidget(row_label, r, 0)
            for c, eff in enumerate(effects, start=1):
                dot_w = self._make_effect_widget(eff)
                grid.addWidget(dot_w, r, c)
                grid.setAlignment(dot_w, QtCore.Qt.AlignHCenter | QtCore.Qt.AlignVCenter)
        # Равномерные пропорции колонок и минимальные ширины для стабильности верстки
        for c in range(len(headers)):
            grid.setColumnStretch(c, 1 if c > 0 else 2)
        for c in range(1, len(headers)):
            grid.setColumnMinimumWidth(c, 64)
        grid.setColumnMinimumWidth(0, 140)
        # Легенда
        legend = QtWidgets.QHBoxLayout()
        legend.addWidget(self._make_legend_item("Положительное", "positive"))
        legend.addWidget(self._make_legend_item("Нейтральное", "neutral"))
        legend.addWidget(self._make_legend_item("Отрицательное", "negative"))
        legend.addStretch(1)
        cons_layout.addLayout(legend)

        self.right_tabs.addTab(tab_consensus, "Консенсус-прогноз")

        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([800, 480])
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)

        # Нижний футер правой панели: блок «Оптимизировать по»
        optimize_footer = QtWidgets.QHBoxLayout()
        optimize_footer.addStretch(1)
        caption_opt = QtWidgets.QLabel("Оптимизировать по")
        caption_opt.setStyleSheet("font-weight: 600;")
        optimize_footer.addWidget(caption_opt)
        self.optimize_combo = QtWidgets.QComboBox()
        self.optimize_combo.addItems(["ЧЭЛ (NEL)", "Белку", "Энергии", "Прибыли"])
        self.optimize_combo.setMinimumWidth(180)
        optimize_footer.addWidget(self.optimize_combo)
        self.optimize_btn = QtWidgets.QPushButton("Оптимизировать")
        self.optimize_btn.setMinimumHeight(40)
        self.optimize_btn.setStyleSheet(
            """
            QPushButton { background-color: #2e7d32; color: white; border: 0px; padding: 8px 16px; border-radius: 8px; font-weight: 700; }
            QPushButton:hover { background-color: #1b5e20; }
            QPushButton:pressed { background-color: #145a17; }
            """
        )
        optimize_footer.addWidget(self.optimize_btn)
        right_layout.addLayout(optimize_footer)

        # Technical output table hidden (demo)
        self.output_table = QtWidgets.QTableWidget()
        self.output_table.setVisible(False)
        main_layout.addWidget(self.output_table)
        self.calculate_btn.clicked.connect(self._on_calculate_clicked)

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
                self._set_metrics_grayed(True)
                self.consensus_dirty = True
            # После обработки убираем сохранённое значение
            try:
                del self._feeds_prev_values[prev_key]
            except Exception:
                pass

    def _on_calculate_clicked(self) -> None:
        # Пересчет и восстановление цветов
        try:
            self._predict_and_update_metrics()
        except Exception:
            # fallback к демо-поведенческому методу
            self.calculate_parameters()
        self.consensus_dirty = False
        self._set_metrics_grayed(False)

    def _predict_and_update_metrics(self) -> None:
        """Запуск ML-предсказаний и обновление таблицы ЖК."""
        if ml3 is None:
            raise RuntimeError("Модуль ml3 не найден")
        # Сформировать признаки из таблицы кормов
        X = self._build_features_from_feeds()
        # Если нет данных — используем демо
        if X is None:
            raise RuntimeError("Нет данных для предсказания")
        # Для каждой кислоты вызываем модель и обновляем строку
        errors: list[str] = []
        for r, (rus_name, code, target_low, target_high, _predicted_old) in enumerate(self.acids_rows):
            try:
                # Имена файлов моделей соответствуют русскому названию кислоты
                model_key = str(rus_name)
                y = ml3.processAcid(X, model_key)
                # processAcid возвращает массив предсказаний; берем первый
                pred_val = float(np.asarray(y).ravel()[0])
            except Exception as ex:
                pred_val = _predicted_old
                errors.append(f"{rus_name}: {ex}")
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
        if errors:
            try:
                QtWidgets.QMessageBox.information(
                    self,
                    "Предсказание недоступно",
                    "\n".join([
                        "Не удалось получить предсказание для некоторых кислот:",
                        *errors,
                        "\nПроверьте наличие соответствующих файлов .model в папке modelsNew (имя = русское название кислоты).",
                    ])
                )
            except Exception:
                pass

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
                rows: list[list[str]] | None = None
                if parserFunc is not None:
                    try:
                        if hasattr(parserFunc, 'parse_feeds_table'):
                            headers, rows = parserFunc.parse_feeds_table(file_path)  # type: ignore[attr-defined]
                            if headers and hasattr(self.feeds, 'load_dynamic'):
                                # Динамическая загрузка с заголовками и подписью файла
                                base_name = QtCore.QFileInfo(file_path).fileName()
                                self.feeds.load_dynamic(headers=headers, rows=rows or [], source_name=base_name)
                                self._set_metrics_grayed(True)
                                self.consensus_dirty = True
                                return
                        if hasattr(parserFunc, 'parse_feeds_rows') and not rows:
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
                    return
                # Полностью заменить таблицу кормов (без динамических заголовков)
                if hasattr(self.feeds, "load_from_rows"):
                    self.feeds.load_from_rows(rows)
                # помечаем результат как «требует пересчёта» и «серим» ЖК
                self._set_metrics_grayed(True)
                self.consensus_dirty = True

    def _create_menu_bar(self):
        """Create the menu bar with View menu for theme selection"""
        menubar = self.menuBar()
        
        # View menu
        view_menu = menubar.addMenu("View")
        
        # Theme submenu
        theme_menu = view_menu.addMenu("Theme")
        
        # Theme actions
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
        """Apply the selected theme to the application"""
        self.current_theme = theme_name
        ThemeManager.apply_theme(self, theme_name)

    def calculate_parameters(self):
        numbers = [random.random() * 100 for _ in range(17)]
        # Update placeholders for new sections
        self.summary.populate_demo()
        # Переключаем на вкладку «Консенсус-прогноз»
        if hasattr(self, 'right_tabs'):
            idx = self.right_tabs.indexOf(self.right_tabs.findChild(QtWidgets.QWidget, None))
            self.right_tabs.setCurrentIndex(1)

    def _colored_dot(self, color_name: str) -> QtWidgets.QLabel:
        lbl = QtWidgets.QLabel()
        lbl.setFixedSize(14, 14)
        lbl.setStyleSheet(
            f"QLabel {{ background-color: {color_name}; border-radius: 7px; }}"
        )
        return lbl

    def _status_to_color(self, status: str) -> str:
        if status == "positive":
            return "#2e7d32"  # green
        if status == "negative":
            return "#c62828"  # red
        return "#f9a825"      # amber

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
        bar.setFormat(f"{numeric_value:.1f}")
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
                text_pz = f"ПЗ: {self.predicted:.1f}"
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
        cp_label = QtWidgets.QLabel(f"ЦП: {float(current_value):.1f}")
        cp_label.setAlignment(QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter)
        h.addWidget(cp_label)
        return container

    def _show_acid_details(self, row: int):
        if not hasattr(self, "acids_rows"):
            return
        if row < 0 or row >= len(self.acids_rows):
            return
        rus_name, code, target_low, target_high, predicted = self.acids_rows[row]
        dlg = AcidDetailDialog(code=code, rus_name=rus_name, target_low=target_low, target_high=target_high, predicted=predicted, parent=self)
        dlg.exec()

    def _make_effect_dot(self, effect: str) -> QtWidgets.QLabel:
        return self._colored_dot(self._status_to_color(effect))

    def _make_legend_item(self, text: str, status: str) -> QtWidgets.QWidget:
        w = QtWidgets.QWidget()
        h = QtWidgets.QHBoxLayout(w)
        h.setContentsMargins(0, 0, 0, 0)
        h.addWidget(self._colored_dot(self._status_to_color(status)))
        h.addWidget(QtWidgets.QLabel(text))
        return w

    def _make_effect_widget(self, effect: str) -> QtWidgets.QWidget:
        w = QtWidgets.QWidget()
        l = QtWidgets.QHBoxLayout(w)
        l.setContentsMargins(0, 0, 0, 0)
        l.setSpacing(0)
        dot = self._make_effect_dot(effect)
        dot.setFixedSize(14, 14)
        l.addStretch(1)
        l.addWidget(dot)
        l.addStretch(1)
        return w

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

                # Текст ПЗ у правого края бара
                painter.setPen(QtGui.QColor("#222"))
                painter.drawText(rect.adjusted(4, 0, -4, 0), int(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter), f"{self.predicted:.1f}")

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
        data_rows = max(0, total_rows - 1)  # exclude adder row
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

class ConsensusDialog(QtWidgets.QDialog):
    def __init__(self, parent: QtWidgets.QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle("Консенсус-прогноз")
        self.resize(900, 600)

        root = QtWidgets.QVBoxLayout(self)

        # Хлебные крошки
        breadcrumbs = QtWidgets.QLabel("Главная / Анализ рациона")
        breadcrumbs.setStyleSheet("font-weight: 700; color: #666;")
        root.addWidget(breadcrumbs)

        # Заголовок и вводный текст
        title = QtWidgets.QLabel("Анализ жирнокислотного состава молока")
        title.setStyleSheet("font-size: 18px; font-weight: 800;")
        root.addWidget(title)

        subtitle = QtWidgets.QLabel(
            "На основе загруженного рациона прогнозируется следующий состав…"
        )
        subtitle.setWordWrap(True)
        root.addWidget(subtitle)

        # Два блока: диаграмма и детализация
        blocks = QtWidgets.QHBoxLayout()
        root.addLayout(blocks, stretch=1)

        # Блок 1 — диаграмма (упрощённая разметка с индикаторами)
        gb_chart = QtWidgets.QGroupBox("Диаграмма")
        chart_l = QtWidgets.QFormLayout(gb_chart)
        for name, val in [("C16:0", 65), ("C18:0", 30), ("C18:1", 45)]:
            bar = QtWidgets.QProgressBar()
            bar.setRange(0, 100)
            bar.setValue(val)
            bar.setFormat("%p%")
            chart_l.addRow(QtWidgets.QLabel(name + ":"), bar)
        blocks.addWidget(gb_chart, 1)

        # Блок 2 — детализация и рекомендации
        gb_details = QtWidgets.QGroupBox("Детализация и рекомендации")
        det_v = QtWidgets.QVBoxLayout(gb_details)
        summary = QtWidgets.QLabel(
            "3 из 5 ключевых кислот не в целевом диапазоне"
        )
        summary.setStyleSheet("font-weight: 600;")
        det_v.addWidget(summary)

        warn = QtWidgets.QLabel("Требует корректировки: C16:0")
        warn.setStyleSheet("color: #b71c1c; font-weight: 700;")
        det_v.addWidget(warn)

        rec = QtWidgets.QLabel("Рекомендации: 1) … 2) … 3) …")
        rec.setWordWrap(True)
        det_v.addWidget(rec)

        adjust_btn = QtWidgets.QPushButton("Скорректировать эти параметры")
        adjust_btn.setStyleSheet(
            "QPushButton { background:#1976d2; color:white; padding:8px 14px; border:0; border-radius:6px; font-weight:700; }"
        )
        det_v.addWidget(adjust_btn, alignment=QtCore.Qt.AlignLeft)

        det_v.addStretch(1)
        blocks.addWidget(gb_details, 1)

        # Нижние кнопки
        footer = QtWidgets.QHBoxLayout()
        root.addLayout(footer)
        print_btn = QtWidgets.QPushButton("Распечатать отчет")
        new_btn = QtWidgets.QPushButton("Новый анализ")
        footer.addStretch(1)
        footer.addWidget(print_btn)
        footer.addWidget(new_btn)


class AcidDetailDialog(QtWidgets.QDialog):
    def __init__(self, *, code: str, rus_name: str, target_low: float, target_high: float, predicted: float, parent: QtWidgets.QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle(f"{code} — детали")
        self.resize(520, 300)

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

        info_title = QtWidgets.QLabel("Информация")
        info_title.setStyleSheet("font-weight:700; margin-top:6px;")
        v.addWidget(info_title)
        info = QtWidgets.QLabel(self._get_acid_info_text(code, rus_name))
        info.setWordWrap(True)
        v.addWidget(info)

        # Мини-бар в диалоге
        mini = self._make_range_bar_preview(predicted, target_low, target_high)
        v.addWidget(mini)

        # Рекомендации
        rec_title = QtWidgets.QLabel("Пожелания")
        rec_title.setStyleSheet("font-weight:700; margin-top:6px;")
        v.addWidget(rec_title)
        rec_list = QtWidgets.QListWidget()
        rec_list.setStyleSheet("QListWidget{border:1px solid #ddd; border-radius:6px;}")
        for tip in self._get_recommendations(code, predicted, target_low, target_high):
            item = QtWidgets.QListWidgetItem(f"• {tip}")
            rec_list.addItem(item)
        rec_list.setMaximumHeight(120)
        v.addWidget(rec_list)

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

def main():
    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
