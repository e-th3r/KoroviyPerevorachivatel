from PySide6 import QtWidgets  # Импорт модуля QtWidgets из библиотеки PySide6
from PySide6 import QtCore
from PySide6 import QtGui
import sys  # Импорт модуля sys для работы с системными параметрами и выходом из программы
from params import *
import random
import backNew
import panel
import inputView

# Создание экземпляра QApplication, который управляет основным циклом событий и инициализацией приложения
app = QtWidgets.QApplication(sys.argv)

# Создание главного окна приложения
window = QtWidgets.QWidget()
window.setWindowTitle("Предикт молока")
window.resize(960, 540)

tableOutput = QtWidgets.QTableWidget()
tableOutput.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.ResizeToContents)
tableOutput.horizontalHeader().setStretchLastSection(True)
#tableInput = QtWidgets.QTableWidget()




main = QtWidgets.QVBoxLayout()
screen1 = QtWidgets.QHBoxLayout()




iv = inputView.InputView()
up = panel.UIPanel()


'''Пространства управления'''
outputBox = QtWidgets.QVBoxLayout()
controlBox = QtWidgets.QVBoxLayout()



'''Управление приложением'''







labelControl = QtWidgets.QLabel()
labelControl.setText("Управление приложением")

controlButtonBox = QtWidgets.QGridLayout()
btn0 = QtWidgets.QPushButton()
btn1 = QtWidgets.QPushButton()
btn2 = QtWidgets.QPushButton()
btn3 = QtWidgets.QPushButton()

btn0.setText("Импортировать настройки корма")
btn1.setText("Экспортировать результаты предсказаний")
btn2.setText("Показать инфографику")
btn3.setText("База данных кормов")

controlButtonBox.addWidget(btn0, 0, 0)
controlButtonBox.addWidget(btn1, 0, 1)
controlButtonBox.addWidget(btn2, 0, 2)
controlButtonBox.addWidget(btn3, 0, 3)

controlBox.addWidget(labelControl)
controlBox.addLayout(controlButtonBox)

'''Экран 1'''
screen1.addLayout(iv.inputBox)
iv.SwitchToAllTables()
screen1.addLayout(outputBox)
screen1.setStretch(0, 3)
screen1.setStretch(1, 2)







'''Поле для значений'''
labelOutput = QtWidgets.QLabel()
labelOutput.setText("Результаты предсказания")

btnPredict = QtWidgets.QPushButton()
btnPredict.setText("Оптимизировать результаты")

btnPredict.clicked.connect(lambda: backNew.CalculateTestParameters(tableOutput) )

pbPredict = QtWidgets.QProgressBar()

outputBox.addWidget(labelOutput)
outputBox.addWidget(tableOutput)
outputBox.addWidget(pbPredict)
outputBox.addWidget(btnPredict)

'''Основа'''
#main.addWidget(panel)
main.addWidget(up.panel)
main.addLayout(screen1)
main.addLayout(controlBox)


window.setLayout(main)
window.show()







sys.exit(app.exec())
