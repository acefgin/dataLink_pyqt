# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'usbctl.ui'
##
## Created by: Qt User Interface Compiler version 5.15.2
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide2.QtCore import *
from PySide2.QtGui import *
from PySide2.QtWidgets import *


class Ui_UsbCtl(object):
    def setupUi(self, UsbCtl):
        if not UsbCtl.objectName():
            UsbCtl.setObjectName(u"UsbCtl")
        UsbCtl.resize(382, 275)
        self.verticalLayout = QVBoxLayout(UsbCtl)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.label = QLabel(UsbCtl)
        self.label.setObjectName(u"label")
        font = QFont()
        font.setPointSize(15)
        font.setBold(True)
        font.setWeight(75)
        self.label.setFont(font)
        self.label.setAlignment(Qt.AlignCenter)

        self.horizontalLayout.addWidget(self.label)


        self.verticalLayout.addLayout(self.horizontalLayout)

        self.gridLayout = QGridLayout()
        self.gridLayout.setObjectName(u"gridLayout")
        self.pushButton = QPushButton(UsbCtl)
        self.pushButton.setObjectName(u"pushButton")
        font1 = QFont()
        font1.setPointSize(10)
        self.pushButton.setFont(font1)

        self.gridLayout.addWidget(self.pushButton, 0, 0, 1, 1)

        self.pushButton_2 = QPushButton(UsbCtl)
        self.pushButton_2.setObjectName(u"pushButton_2")
        self.pushButton_2.setFont(font1)

        self.gridLayout.addWidget(self.pushButton_2, 0, 1, 1, 1)

        self.pushButton_3 = QPushButton(UsbCtl)
        self.pushButton_3.setObjectName(u"pushButton_3")
        self.pushButton_3.setFont(font1)

        self.gridLayout.addWidget(self.pushButton_3, 1, 0, 1, 1)

        self.pushButton_4 = QPushButton(UsbCtl)
        self.pushButton_4.setObjectName(u"pushButton_4")
        self.pushButton_4.setFont(font1)

        self.gridLayout.addWidget(self.pushButton_4, 1, 1, 1, 1)


        self.verticalLayout.addLayout(self.gridLayout)

        self.pushButton_5 = QPushButton(UsbCtl)
        self.pushButton_5.setObjectName(u"pushButton_5")
        self.pushButton_5.setFont(font1)

        self.verticalLayout.addWidget(self.pushButton_5)


        self.retranslateUi(UsbCtl)

        QMetaObject.connectSlotsByName(UsbCtl)
    # setupUi

    def retranslateUi(self, UsbCtl):
        UsbCtl.setWindowTitle(QCoreApplication.translate("UsbCtl", u"ViaUSBCtl", None))
        self.label.setText(QCoreApplication.translate("UsbCtl", u"IDLE", None))
        self.pushButton.setText(QCoreApplication.translate("UsbCtl", u"Run Figma", None))
        self.pushButton_2.setText(QCoreApplication.translate("UsbCtl", u"Run BITos", None))
        self.pushButton_3.setText(QCoreApplication.translate("UsbCtl", u"Upload template", None))
        self.pushButton_4.setText(QCoreApplication.translate("UsbCtl", u"Download logs", None))
        self.pushButton_5.setText(QCoreApplication.translate("UsbCtl", u"Reset demo", None))
    # retranslateUi

