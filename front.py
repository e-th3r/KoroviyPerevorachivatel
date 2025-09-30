from PySide6 import QtWidgets  # Импорт модуля QtWidgets из библиотеки PySide6
from PySide6 import QtCore
import sys  # Импорт модуля sys для работы с системными параметрами и выходом из программы
from params import *
import random
# Создание экземпляра QApplication, который управляет основным циклом событий и инициализацией приложения
app = QtWidgets.QApplication(sys.argv)

# Создание главного окна приложения
window = QtWidgets.QWidget()

# Установка заголовка главного окна
window.setWindowTitle("Предикт молока")

# Установка размеров главного окна
window.resize(640, 480)

# Создание метки (надписи) с текстом "Hello World!"
#lbl = QtWidgets.QLabel("Управление")
#lbl2 = QtWidgets.QLabel("Плейсхолдер для ввода корма")
#lbl3 = QtWidgets.QLabel("Плейсхолдер для ввода параметров")
#lbl4 = QtWidgets.QLabel("Плейсхолдер для вывода значений")
#lbl4.setAlignment(QtCore.Qt.AlignmentFlag.AlignHCenter)

# Создание кнопки с надписью "Close"
btn = QtWidgets.QPushButton("Рассчитать параметры")

btnAddFood = QtWidgets.QPushButton("Добавить корм")
btnRemoveFood = QtWidgets.QPushButton("Удалить последний корм")
btnClearFood = QtWidgets.QPushButton("Очистить весь корм")

# Создание вертикального блока для размещения метки и кнопки
# Вертикальный блок из себя представляет контейнер в который мы помещаем элементы

'''Создание разделов'''
boxInfo = QtWidgets.QVBoxLayout()
boxInfoControl = QtWidgets.QGridLayout()

boxInputFood = QtWidgets.QVBoxLayout()
boxInputParameters = QtWidgets.QVBoxLayout()
boxOutput = QtWidgets.QVBoxLayout()

boxMainLayout = QtWidgets.QGridLayout()
#boxOutput.addWidget(lbl4)

#box.addWidget(btn)

#treeInput = QtWidgets.QTreeWidget()

tableOutput = QtWidgets.QTableWidget()
tableInputFood = QtWidgets.QTableWidget()
tableInputParams = QtWidgets.QTableWidget()


panel = QtWidgets.QMenuBar()


def CreateFoodLayout():
#    boxInputFood.addWidget(lbl2)
    boxInputFood.addWidget(tableInputFood)
    boxInputFood.addWidget(btnAddFood)
    boxInputFood.addWidget(btnRemoveFood)
    boxInputFood.addWidget(btnClearFood)

    tableInputFood.setColumnCount(2)
    tableInputFood.horizontalHeader().setStretchLastSection(1)

    def addRow():
        tableInputFood.setRowCount(tableInputFood.rowCount() + 1)

    def clear():
        tableInputFood.clear()

    def removeOne():
        tableInputFood.removeRow(tableInputFood.rowCount() - 1)

    btnAddFood.clicked.connect(addRow)
    btnRemoveFood.clicked.connect(removeOne)
    btnClearFood.clicked.connect(clear)

def CreateStatusLayout():
  #  boxInputParameters.addWidget(lbl3)
    boxInputParameters.addWidget(tableInputParams)
    
def CreateInfoLayout():
  #  boxInfo.addWidget(lbl)
    boxInfo.addLayout(boxInfoControl)

def CreateOutputLayout():
 #   boxOutput.addWidget(lbl4)
    boxOutput.addWidget(tableOutput)
    boxOutput.addWidget(btn)
    

def CreateMainLayout():
    
    CreateFoodLayout()
    CreateInfoLayout()
    CreateOutputLayout()
    #CreateStatusLayout()

    
    boxMainLayout.addLayout(boxInputFood, 0, 0)
  #  boxMainLayout.addLayout(boxInputParameters, 0, 1)
    boxMainLayout.addLayout(boxInfo, 1, 1)
    boxMainLayout.addLayout(boxOutput, 0, 1)
    boxMainLayout.columnStretch(1)
    

def DrawOutputParamsTree(tree: QtWidgets.QTreeWidget, params: Main_Output_Params):
    tree.clear()
    tree.setColumnCount(6)
    tree.setHeaderLabels(["Кислота", "Значение", "Ед. измерения", "Допустимый минимум, %", "Допустимый максимум, %", "Находится в пределах нормы"])

    c = 0
    for i in params.returnArrayHuman():
        tree.insertTopLevelItem(c, i.toQTreeWidgetItem())
        c += 1

    #tree.show()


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


def CalculateParameters():
    a = [random.random() * 100 for i in range(17)]
    output = Main_Output_Params(a)
    DrawOutputParamsTable(tableOutput, output)

window.setLayout(boxMainLayout)

# Подключение обработчика события "clicked" кнопки к методу app.quit, вызывающему завершение приложения
btn.clicked.connect(CalculateParameters)

CreateMainLayout()
# Отображение главного окна
window.show()

# Запуск основного цикла обработки событий приложения
sys.exit(app.exec())  # После завершения цикла приложение выходит из программы





#Нутриент
#СП
#Крахмал
#aNDFom
#ОЭ
#НРП
#ПНР 3x Уровень 1
#Сол. КП
#peNDF
#aNDFom фуража
#ЧЭЛ 3x NRC
#CHO C uNDF
#Сахар (ВРУ)
#Растворимая клетчатка
#СК
#НВУ
#СЖ
#ОЖК
#Зола
#Ca
#P
#Mg
#K
#НСУ


