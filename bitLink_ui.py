# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'bitLink.ui'
##
## Created by: Qt User Interface Compiler version 5.15.2
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide2.QtCore import *
from PySide2.QtGui import *
from PySide2.QtWidgets import *


class Ui_BitLink(object):
    def setupUi(self, BitLink):
        if not BitLink.objectName():
            BitLink.setObjectName(u"BitLink")
        BitLink.resize(382, 275)
        self.verticalLayout_4 = QVBoxLayout(BitLink)
        self.verticalLayout_4.setObjectName(u"verticalLayout_4")
        self.verticalLayout_3 = QVBoxLayout()
        self.verticalLayout_3.setObjectName(u"verticalLayout_3")
        self.verticalLayout = QVBoxLayout()
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.horizontalLayout_2 = QHBoxLayout()
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.label_2 = QLabel(BitLink)
        self.label_2.setObjectName(u"label_2")
        font = QFont()
        font.setPointSize(10)
        self.label_2.setFont(font)

        self.horizontalLayout_2.addWidget(self.label_2)

        self.emailInput = QLineEdit(BitLink)
        self.emailInput.setObjectName(u"emailInput")
        self.emailInput.setFont(font)

        self.horizontalLayout_2.addWidget(self.emailInput)


        self.verticalLayout.addLayout(self.horizontalLayout_2)

        self.horizontalLayout_3 = QHBoxLayout()
        self.horizontalLayout_3.setObjectName(u"horizontalLayout_3")
        self.label_3 = QLabel(BitLink)
        self.label_3.setObjectName(u"label_3")
        self.label_3.setFont(font)

        self.horizontalLayout_3.addWidget(self.label_3)

        self.passwordInput = QLineEdit(BitLink)
        self.passwordInput.setObjectName(u"passwordInput")
        self.passwordInput.setFont(font)
        self.passwordInput.setEchoMode(QLineEdit.Password)

        self.horizontalLayout_3.addWidget(self.passwordInput)

        self.signInButton = QPushButton(BitLink)
        self.signInButton.setObjectName(u"signInButton")
        self.signInButton.setFont(font)

        self.horizontalLayout_3.addWidget(self.signInButton)


        self.verticalLayout.addLayout(self.horizontalLayout_3)


        self.verticalLayout_3.addLayout(self.verticalLayout)

        self.verticalLayout_2 = QVBoxLayout()
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.connectDeviceButton = QPushButton(BitLink)
        self.connectDeviceButton.setObjectName(u"connectDeviceButton")
        self.connectDeviceButton.setEnabled(False)
        self.connectDeviceButton.setFont(font)

        self.verticalLayout_2.addWidget(self.connectDeviceButton)

        self.gridLayout = QGridLayout()
        self.gridLayout.setObjectName(u"gridLayout")
        self.loadTemplateButton = QPushButton(BitLink)
        self.loadTemplateButton.setObjectName(u"loadTemplateButton")
        self.loadTemplateButton.setFont(font)

        self.gridLayout.addWidget(self.loadTemplateButton, 2, 0, 1, 1)

        self.downloadLogsButton = QPushButton(BitLink)
        self.downloadLogsButton.setObjectName(u"downloadLogsButton")
        self.downloadLogsButton.setFont(font)

        self.gridLayout.addWidget(self.downloadLogsButton, 2, 1, 1, 1)

        self.backupButton = QPushButton(BitLink)
        self.backupButton.setObjectName(u"backupButton")
        self.backupButton.setFont(font)

        self.gridLayout.addWidget(self.backupButton, 1, 0, 1, 1)

        self.updateSoftwareButton = QPushButton(BitLink)
        self.updateSoftwareButton.setObjectName(u"updateSoftwareButton")
        self.updateSoftwareButton.setFont(font)

        self.gridLayout.addWidget(self.updateSoftwareButton, 1, 1, 1, 1)


        self.verticalLayout_2.addLayout(self.gridLayout)


        self.verticalLayout_3.addLayout(self.verticalLayout_2)


        self.verticalLayout_4.addLayout(self.verticalLayout_3)

        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.horizontalLayout.setSizeConstraint(QLayout.SetFixedSize)
        self.label = QLabel(BitLink)
        self.label.setObjectName(u"label")
        sizePolicy = QSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.label.sizePolicy().hasHeightForWidth())
        self.label.setSizePolicy(sizePolicy)
        font1 = QFont()
        font1.setPointSize(15)
        font1.setBold(True)
        font1.setWeight(75)
        self.label.setFont(font1)
        self.label.setFrameShape(QFrame.NoFrame)
        self.label.setAlignment(Qt.AlignCenter)

        self.horizontalLayout.addWidget(self.label)


        self.verticalLayout_4.addLayout(self.horizontalLayout)

        self.verticalLayout_4.setStretch(0, 2)

        self.retranslateUi(BitLink)

        QMetaObject.connectSlotsByName(BitLink)
    # setupUi

    def retranslateUi(self, BitLink):
        BitLink.setWindowTitle(QCoreApplication.translate("BitLink", u"BitLink-Uplod runs to the cloud", None))
        self.label_2.setText(QCoreApplication.translate("BitLink", u"Email:", None))
        self.emailInput.setText("")
        self.label_3.setText(QCoreApplication.translate("BitLink", u"Password: ", None))
        self.passwordInput.setText("")
        self.signInButton.setText(QCoreApplication.translate("BitLink", u"Sign In", None))
        self.connectDeviceButton.setText(QCoreApplication.translate("BitLink", u"Connect to Device", None))
        self.loadTemplateButton.setText(QCoreApplication.translate("BitLink", u"Upload template", None))
        self.downloadLogsButton.setText(QCoreApplication.translate("BitLink", u"Download logs", None))
        self.backupButton.setText(QCoreApplication.translate("BitLink", u"Backup runs to cloud", None))
        self.updateSoftwareButton.setText(QCoreApplication.translate("BitLink", u"Update UI software", None))
        self.label.setText(QCoreApplication.translate("BitLink", u"IDLE", None))
    # retranslateUi

