from PySide6 import QtWidgets  # Импорт модуля QtWidgets из библиотеки PySide6
from PySide6 import QtCore
from PySide6 import QtGui
from params import *

from foodWidget_ui import Ui_FoodWidget
from params_ui import Ui_Params


class FoodWidget(QtWidgets.QWidget):
    def __init__(self):
        super(FoodWidget, self).__init__()
        self.ui = Ui_FoodWidget()
        self.ui.setupUi(self)

class ParamsWidget(QtWidgets.QWidget):
    def __init__(self):
        super(ParamsWidget, self).__init__()
        self.ui = Ui_FoodWidget()
        self.ui.setupUi(self)

class InputView():
    def __init__(self):

        self.currentTable=0

        self.inputBox = QtWidgets.QVBoxLayout()
        self.inputBox.setStretch(0, 1)
        self.inputBox.setStretch(1, 1)

        '''Управление кормом'''
        self.btnBoxFood = QtWidgets.QHBoxLayout()

        self.btnAddFood = QtWidgets.QPushButton()
        self.btnAddFood.setText("Добавить корм")

        self.btnClearFood = QtWidgets.QPushButton()
        self.btnClearFood.setText("Очистить корм")

        self.btnBoxFood.addWidget(self.btnAddFood)
        self.btnBoxFood.addWidget(self.btnClearFood)



        '''Управление параметрами'''
        self.btnBoxParams = QtWidgets.QHBoxLayout()

        self.btnAddParams = QtWidgets.QPushButton()
        self.btnAddParams.setText("Добавить параметр")

        self.btnClearParams = QtWidgets.QPushButton()
        self.btnClearParams.setText("Очистить параметры")

        self.btnBoxParams.addWidget(self.btnAddParams)
        self.btnBoxParams.addWidget(self.btnClearParams)


        '''Управление экраном'''
        self.btnChangeScreen = QtWidgets.QPushButton()
        self.btnChangeScreen.setText("Изменить вид таблицы")

        

        '''Поля для параметров'''
        self.foodBox = QtWidgets.QVBoxLayout()
        self.foodInputBox = QtWidgets.QVBoxLayout()
        self.foodInputBoxWidget = QtWidgets.QWidget() 
        self.foodBoxWidget = QtWidgets.QWidget() 
        self.foodBoxWidget.setLayout(self.foodBox)
        self.foodInputBoxWidget.setLayout(self.foodInputBox)
        
        self.paramsBox = QtWidgets.QVBoxLayout()
        self.paramsInputBox = QtWidgets.QVBoxLayout()
        self.paramsInputBoxWidget = QtWidgets.QWidget() 
        self.paramsBoxWidget = QtWidgets.QWidget() 
        self.paramsBoxWidget.setLayout(self.paramsBox)
        self.paramsInputBoxWidget.setLayout(self.paramsInputBox)

        '''Заголовки'''
        self.foodLable = QtWidgets.QLabel("Рацион")
        self.paramsLable = QtWidgets.QLabel("Параметры окружения")
            
        '''Скролл'''
        self.foodScrollArea = QtWidgets.QScrollArea()
        self.foodScrollArea.setWidget(self.foodInputBoxWidget)
        self.foodScrollArea.setWidgetResizable(True)

        self.paramsScrollArea = QtWidgets.QScrollArea()
        self.paramsScrollArea.setWidget(self.paramsInputBoxWidget)
        self.paramsScrollArea.setWidgetResizable(True)

        '''Настройка поля корма'''
        self.foodBox.addWidget(self.foodLable)
        self.foodBox.addLayout(self.btnBoxFood)
        self.foodBox.addWidget(self.foodScrollArea)

        '''Настройка поля параметров'''
        self.paramsBox.addWidget(self.paramsLable)
        self.paramsBox.addLayout(self.btnBoxParams)
        self.paramsBox.addWidget(self.paramsScrollArea)

        for i in range(0, 100):
            #self.inputBoxTable1.addWidget(GenerateFoodWidget())
            a = FoodWidget()
            self.foodInputBox.addWidget(a)

        for i in range(0, 30):
            a = ParamsWidget()
            self.paramsInputBox.addWidget(a)


        self.inputBox.addWidget(self.foodBoxWidget)
        self.inputBox.addWidget(self.paramsBoxWidget)
        self.inputBox.addWidget(self.btnChangeScreen)
        self.btnChangeScreen.clicked.connect(self.CycleTableView)

    def SwitchToTable1(self):
        self.foodBoxWidget.show()
        self.paramsBoxWidget.hide()

    def SwitchToTable2(self):
        self.foodBoxWidget.hide()
        self.paramsBoxWidget.show()

    def SwitchToAllTables(self):
        self.foodBoxWidget.show()
        self.paramsBoxWidget.show()

    def CycleTableView(self):
        if(self.currentTable == 0):
            self.SwitchToAllTables()
            self.currentTable = 1
        elif(self.currentTable == 1):
            self.SwitchToTable1()
            self.currentTable = 2
        else:
            self.SwitchToTable2()
            self.currentTable = 0
    