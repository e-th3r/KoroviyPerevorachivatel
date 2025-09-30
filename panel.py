from PySide6 import QtWidgets  # Импорт модуля QtWidgets из библиотеки PySide6
from PySide6 import QtCore
from PySide6 import QtGui
import sys  # Импорт модуля sys для работы с системными параметрами и выходом из программы
from params import *
import random
import backNew
import inputView

@QtCore.Slot()
def on_my_action_triggered():
    print("My action was triggered!")



class UIPanel():
    def __init__(self):
        self.panel = QtWidgets.QMenuBar()
        self.panelMenu = self.panel.addMenu("Меню")
        self.panelView = self.panel.addMenu("Вид")
        self.panelHelp = self.panel.addMenu("Помощь")

        '''Действия'''
        self.my_action = QtGui.QAction("My Action")
        #my_action.setShortcut("Ctrl+M")
        self.my_action.setStatusTip("Переключает вид с потабличного просмотра на двухтабличный")

        # Connect the action's triggered signal to a slot
        

        self.my_action.triggered.connect(on_my_action_triggered)
        self.panelView.addAction(self.my_action)
    