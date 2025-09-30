from PySide6 import QtWidgets
'''Класс-обёртка для хранения значений параметров жирных кислот, полученных после вычислений. Имена параметров соответствуют именам кислот (т.е С4:0 - C4_0 и т.д.)
Господь прости меня за хардкод'''
class Main_Output_Params:

    '''Инициализация через массив параметров'''
    def __init__(self, C4_0, C6_0, C8_0, C10_0, C10_1, C12_0, C14_0, C14_1, C16_0, C16_1, C18_0, C18_1, C18_2, C18_3, C20_0, C22_0, etc):
        self.C4_0 = C4_0
        self.C6_0 = C6_0
        self.C8_0 = C8_0
        self.C10_0 = C10_0
        self.C10_1 = C10_1
        self.C12_0 = C12_0
        self.C14_0 = C14_0
        self.C14_1 = C14_1
        self.C16_0 = C16_0
        self.C16_1 = C16_1
        self.C18_0 = C18_0
        self.C18_1 = C18_1
        self.C18_2 = C18_2
        self.C18_3 = C18_3
        self.C20_0 = C20_0
        self.C22_0 = C22_0
        self.etc = etc

    '''Инициализация через массив параметров'''
    def __init__(self, paramsArray):
        self.C4_0 = paramsArray[0]
        self.C6_0 = paramsArray[1]
        self.C8_0 = paramsArray[2]
        self.C10_0 = paramsArray[3]
        self.C10_1 = paramsArray[4]
        self.C12_0 = paramsArray[5]
        self.C14_0 = paramsArray[6]
        self.C14_1 = paramsArray[7]
        self.C16_0 = paramsArray[8]
        self.C16_1 = paramsArray[9]
        self.C18_0 = paramsArray[10]
        self.C18_1 = paramsArray[11]
        self.C18_2 = paramsArray[12]
        self.C18_3 = paramsArray[13]
        self.C20_0 = paramsArray[14]
        self.C22_0 = paramsArray[15]
        self.etc = paramsArray[16]

    '''Возвращает массив из чисел'''
    def returnArray(self):
        return [self.C4_0,
        self.C6_0, 
        self.C8_0, 
        self.C10_0, 
        self.C10_1, 
        self.C12_0, 
        self.C14_0, 
        self.C14_1, 
        self.C16_0, 
        self.C16_1, 
        self.C18_0, 
        self.C18_1,
        self.C18_2, 
        self.C18_3,
        self.C20_0, 
        self.C22_0]
    
    '''Выводит параметры в "читаемом человеком" виде (а именно наименование параметров, их имя и значение)'''
    def returnArrayHuman(self):
        return [
        MinMaxHumanReadableParameter("Масляная", self.C4_0, "%", 2.4, 4.2),
        MinMaxHumanReadableParameter("Капроновая", self.C6_0, "%", 1.5, 3.0),
        MinMaxHumanReadableParameter("Каприловая", self.C8_0, "%", 1.0, 2.0),
        MinMaxHumanReadableParameter("Каприновая", self.C10_0, "%", 2.0, 3.8),
        MinMaxHumanReadableParameter("Деценовая", self.C10_1, "%", 0.2, 0.4), 
        MinMaxHumanReadableParameter("Лауриновая", self.C12_0, "%", 2.0, 4.4),
        MinMaxHumanReadableParameter("Миристиновая", self.C14_0, "%", 8.0, 13.0),
        MinMaxHumanReadableParameter("Миристолеиновая", self.C14_1, "%", 0.6, 1.5),
        MinMaxHumanReadableParameter("Пальмитиновая", self.C16_0, "%", 21.0, 32.0),
        MinMaxHumanReadableParameter("Пальмитолеиновая", self.C16_1, "%", 1.3, 2.4),
        MinMaxHumanReadableParameter("Стеариновая", self.C18_0, "%", 8.0, 13.5),
        MinMaxHumanReadableParameter("Олеиновая", self.C18_1, "%", 20.0, 28.0),
        MinMaxHumanReadableParameter("Линолевая", self.C18_2, "%", 2.2, 5.0),
        MinMaxHumanReadableParameter("Линоленовая", self.C18_3, "%", 0.0, 1.5),
        MinMaxHumanReadableParameter("Арахиновая", self.C20_0, "%", 0.0, 0.3),
        MinMaxHumanReadableParameter("Бегеновая", self.C22_0, "%", 0.0, 0.1),
        MinMaxHumanReadableParameter("Прочие", self.etc, "%", 2.5, 6.5) ]

    
'''Класс "читаемого человеком" параметра'''
class HumanReadableParameter:
    def __init__(self, name:str, value, measUnit:str):
        self.name = name
        self.value = value
        self.measUnit = measUnit
    
    def toQTreeWidgetItem(self):
        return QtWidgets.QTreeWidgetItem([self.name, str(self.value), self.measUnit])
    

class MinMaxHumanReadableParameter(HumanReadableParameter): 
    def __init__(self, name:str, value, measUnit:str, minValue, maxValue):
        super().__init__(name, value, measUnit)
        self.minValue = minValue
        self.maxValue = maxValue

        self.isInRange = (value < maxValue and value > minValue)

    def toQTreeWidgetItem(self):
        return QtWidgets.QTreeWidgetItem([self.name, str(self.value), self.measUnit, str(self.minValue), str(self.maxValue), str(self.isInRange)])
    
    def toQTableRow(self):
        return [QtWidgets.QTableWidgetItem(str(self.name)),
                QtWidgets.QTableWidgetItem(str(self.value)),
                QtWidgets.QTableWidgetItem(str(self.measUnit)),
                QtWidgets.QTableWidgetItem(str(self.minValue)),
                QtWidgets.QTableWidgetItem(str(self.maxValue)),
                QtWidgets.QTableWidgetItem(str(self.isInRange))] 
    
    