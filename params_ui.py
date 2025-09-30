# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'params.ui'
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

class Ui_Params(object):
    def setupUi(self, Params):
        if not Params.objectName():
            Params.setObjectName(u"Params")
        Params.resize(440, 80)
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(Params.sizePolicy().hasHeightForWidth())
        Params.setSizePolicy(sizePolicy)
        self.horizontalLayoutWidget = QWidget(Params)
        self.horizontalLayoutWidget.setObjectName(u"horizontalLayoutWidget")
        self.horizontalLayoutWidget.setGeometry(QRect(0, 0, 431, 71))
        self.horizontalLayout = QHBoxLayout(self.horizontalLayoutWidget)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.horizontalLayout.setContentsMargins(0, 0, 0, 0)
        self.pushButton = QPushButton(self.horizontalLayoutWidget)
        self.pushButton.setObjectName(u"pushButton")
        self.pushButton.setMinimumSize(QSize(40, 40))
        self.pushButton.setMaximumSize(QSize(40, 40))
        icon = QIcon(QIcon.fromTheme(QIcon.ThemeIcon.ListAdd))
        self.pushButton.setIcon(icon)

        self.horizontalLayout.addWidget(self.pushButton)

        self.comboBox = QComboBox(self.horizontalLayoutWidget)
        self.comboBox.setObjectName(u"comboBox")
        self.comboBox.setMinimumSize(QSize(0, 40))
        self.comboBox.setMaximumSize(QSize(16777215, 40))

        self.horizontalLayout.addWidget(self.comboBox)

        self.doubleSpinBox = QDoubleSpinBox(self.horizontalLayoutWidget)
        self.doubleSpinBox.setObjectName(u"doubleSpinBox")
        self.doubleSpinBox.setMinimumSize(QSize(0, 40))
        self.doubleSpinBox.setMaximumSize(QSize(16777215, 40))

        self.horizontalLayout.addWidget(self.doubleSpinBox)

        self.pushButton_2 = QPushButton(self.horizontalLayoutWidget)
        self.pushButton_2.setObjectName(u"pushButton_2")
        self.pushButton_2.setMinimumSize(QSize(40, 40))
        self.pushButton_2.setMaximumSize(QSize(40, 40))
        self.pushButton_2.setIcon(icon)

        self.horizontalLayout.addWidget(self.pushButton_2)


        self.retranslateUi(Params)

        QMetaObject.connectSlotsByName(Params)
    # setupUi

    def retranslateUi(self, Params):
        Params.setWindowTitle(QCoreApplication.translate("Params", u"Form", None))
        self.pushButton.setText("")
        self.pushButton_2.setText("")
    # retranslateUi

