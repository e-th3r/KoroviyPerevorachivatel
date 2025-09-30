# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'foodWidget.ui'
##
## Created by: Qt User Interface Compiler version 6.9.2
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QComboBox, QDoubleSpinBox, QHBoxLayout,
    QPushButton, QSizePolicy, QWidget)

class Ui_FoodWidget(object):
    def setupUi(self, FoodWidget):
        if not FoodWidget.objectName():
            FoodWidget.setObjectName(u"FoodWidget")
        FoodWidget.resize(440, 60)
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(FoodWidget.sizePolicy().hasHeightForWidth())
        FoodWidget.setSizePolicy(sizePolicy)
        FoodWidget.setMinimumSize(QSize(0, 60))
        FoodWidget.setMaximumSize(QSize(16777215, 60))
        FoodWidget.setBaseSize(QSize(0, 0))
        self.horizontalLayout = QHBoxLayout(FoodWidget)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.horizontalLayout_2 = QHBoxLayout()
        self.horizontalLayout_2.setSpacing(8)
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.pushButton = QPushButton(FoodWidget)
        self.pushButton.setObjectName(u"pushButton")
        self.pushButton.setMinimumSize(QSize(40, 40))
        self.pushButton.setMaximumSize(QSize(40, 40))
        self.pushButton.setBaseSize(QSize(60, 60))
        icon = QIcon(QIcon.fromTheme(QIcon.ThemeIcon.ListAdd))
        self.pushButton.setIcon(icon)

        self.horizontalLayout_2.addWidget(self.pushButton)

        self.comboBox = QComboBox(FoodWidget)
        self.comboBox.setObjectName(u"comboBox")
        self.comboBox.setMaximumSize(QSize(16777215, 40))

        self.horizontalLayout_2.addWidget(self.comboBox)

        self.doubleSpinBox = QDoubleSpinBox(FoodWidget)
        self.doubleSpinBox.setObjectName(u"doubleSpinBox")
        self.doubleSpinBox.setMaximumSize(QSize(16777215, 40))

        self.horizontalLayout_2.addWidget(self.doubleSpinBox)

        self.pushButton_2 = QPushButton(FoodWidget)
        self.pushButton_2.setObjectName(u"pushButton_2")
        self.pushButton_2.setMinimumSize(QSize(40, 40))
        self.pushButton_2.setMaximumSize(QSize(40, 40))
        icon1 = QIcon(QIcon.fromTheme(QIcon.ThemeIcon.ListRemove))
        self.pushButton_2.setIcon(icon1)

        self.horizontalLayout_2.addWidget(self.pushButton_2)


        self.horizontalLayout.addLayout(self.horizontalLayout_2)


        self.retranslateUi(FoodWidget)

        QMetaObject.connectSlotsByName(FoodWidget)
    # setupUi

    def retranslateUi(self, FoodWidget):
        FoodWidget.setWindowTitle(QCoreApplication.translate("FoodWidget", u"Form", None))
#if QT_CONFIG(tooltip)
        self.pushButton.setToolTip(QCoreApplication.translate("FoodWidget", u"<html><head/><body><p>\u0414\u043e\u0431\u0430\u0432\u0438\u0442\u044c \u043a\u043e\u0440\u043c \u0441\u043d\u0438\u0437\u0443</p><p><br/></p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.pushButton.setText("")
#if QT_CONFIG(tooltip)
        self.comboBox.setToolTip(QCoreApplication.translate("FoodWidget", u"<html><head/><body><p>\u0412\u044b\u0431\u043e\u0440 \u043a\u043e\u0440\u043c\u0430</p><p><br/></p></body></html>", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.doubleSpinBox.setToolTip(QCoreApplication.translate("FoodWidget", u"<html><head/><body><p>\u041c\u0430\u0441\u0441\u0430 \u0441\u0443\u0445\u043e\u0433\u043e \u0432\u0435\u0449\u0435\u0441\u0442\u0432\u0430 \u043a\u043e\u0440\u043c\u0430</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.pushButton_2.setToolTip(QCoreApplication.translate("FoodWidget", u"<html><head/><body><p>\u0423\u0434\u0430\u043b\u0438\u0442\u044c \u043a\u043e\u0440\u043c</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.pushButton_2.setText("")
    # retranslateUi

