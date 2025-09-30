from PySide6 import QtWidgets  # Импорт модуля QtWidgets из библиотеки PySide6
from PySide6 import QtCore
import sys  # Импорт модуля sys для работы с системными параметрами и выходом из программы
from params import *
import random

def DrawOutputParamsTable(table: QtWidgets.QTableWidget, params: Main_Output_Params):
    table.clear()
    table.setColumnCount(6)
    table.setRowCount(len(params.returnArray()))

    table.setHorizontalHeaderLabels(["Кислота", "Значение", "Ед. измерения", "Допустимый минимум, %", "Допустимый максимум, %", "Находится в пределах нормы"])

    c = 0
    for i in params.returnArrayHuman():
        #table.insertTopLevelItem(c, i.toQTreeWidgetItem())
        row = i.toQTableRow()

        for j in range(len(row)):
            table.setItem(c, j, row[j])

        c += 1
    #tree.show()
    table.resizeColumnsToContents()

def CalculateTestParameters(tableOutput: QtWidgets.QTableWidget):
    a = [random.random() * 100 for i in range(17)]
    output = Main_Output_Params(a)
    DrawOutputParamsTable(tableOutput, output)