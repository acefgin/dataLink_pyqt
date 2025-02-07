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
        BitLink.resize(595, 331)
        self.horizontalLayout_8 = QHBoxLayout(BitLink)
        self.horizontalLayout_8.setObjectName(u"horizontalLayout_8")
        self.verticalLayout_7 = QVBoxLayout()
        self.verticalLayout_7.setObjectName(u"verticalLayout_7")
        self.displayNameLabel = QLabel(BitLink)
        self.displayNameLabel.setObjectName(u"displayNameLabel")
        sizePolicy = QSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.displayNameLabel.sizePolicy().hasHeightForWidth())
        self.displayNameLabel.setSizePolicy(sizePolicy)
        font = QFont()
        font.setPointSize(11)
        self.displayNameLabel.setFont(font)

        self.verticalLayout_7.addWidget(self.displayNameLabel)

        self.loginFrame = QFrame(BitLink)
        self.loginFrame.setObjectName(u"loginFrame")
        self.verticalLayout_4 = QVBoxLayout(self.loginFrame)
        self.verticalLayout_4.setObjectName(u"verticalLayout_4")
        self.verticalLayout_4.setContentsMargins(-1, 4, -1, 4)
        self.verticalLayout_3 = QVBoxLayout()
        self.verticalLayout_3.setObjectName(u"verticalLayout_3")
        self.verticalLayout = QVBoxLayout()
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.horizontalLayout_2 = QHBoxLayout()
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.label_2 = QLabel(self.loginFrame)
        self.label_2.setObjectName(u"label_2")
        font1 = QFont()
        font1.setPointSize(10)
        self.label_2.setFont(font1)

        self.horizontalLayout_2.addWidget(self.label_2)

        self.emailInput = QLineEdit(self.loginFrame)
        self.emailInput.setObjectName(u"emailInput")
        self.emailInput.setFont(font1)

        self.horizontalLayout_2.addWidget(self.emailInput)


        self.verticalLayout.addLayout(self.horizontalLayout_2)

        self.horizontalLayout_3 = QHBoxLayout()
        self.horizontalLayout_3.setObjectName(u"horizontalLayout_3")
        self.label_3 = QLabel(self.loginFrame)
        self.label_3.setObjectName(u"label_3")
        self.label_3.setFont(font1)

        self.horizontalLayout_3.addWidget(self.label_3)

        self.passwordInput = QLineEdit(self.loginFrame)
        self.passwordInput.setObjectName(u"passwordInput")
        self.passwordInput.setFont(font1)
        self.passwordInput.setEchoMode(QLineEdit.Password)

        self.horizontalLayout_3.addWidget(self.passwordInput)

        self.signInButton = QPushButton(self.loginFrame)
        self.signInButton.setObjectName(u"signInButton")
        self.signInButton.setFont(font1)

        self.horizontalLayout_3.addWidget(self.signInButton)


        self.verticalLayout.addLayout(self.horizontalLayout_3)


        self.verticalLayout_3.addLayout(self.verticalLayout)

        self.label_4 = QLabel(self.loginFrame)
        self.label_4.setObjectName(u"label_4")
        self.label_4.setAlignment(Qt.AlignRight|Qt.AlignTrailing|Qt.AlignVCenter)
        self.label_4.setOpenExternalLinks(True)

        self.verticalLayout_3.addWidget(self.label_4)


        self.verticalLayout_4.addLayout(self.verticalLayout_3)


        self.verticalLayout_7.addWidget(self.loginFrame)

        self.verticalLayout_6 = QVBoxLayout()
        self.verticalLayout_6.setObjectName(u"verticalLayout_6")
        self.connectDeviceButton = QPushButton(BitLink)
        self.connectDeviceButton.setObjectName(u"connectDeviceButton")
        self.connectDeviceButton.setEnabled(False)
        self.connectDeviceButton.setFont(font1)

        self.verticalLayout_6.addWidget(self.connectDeviceButton)

        self.horizontalLayout_5 = QHBoxLayout()
        self.horizontalLayout_5.setObjectName(u"horizontalLayout_5")
        self.verticalLayout_5 = QVBoxLayout()
        self.verticalLayout_5.setObjectName(u"verticalLayout_5")
        self.exportRunsButton = QPushButton(BitLink)
        self.exportRunsButton.setObjectName(u"exportRunsButton")
        self.exportRunsButton.setEnabled(False)
        self.exportRunsButton.setFont(font1)

        self.verticalLayout_5.addWidget(self.exportRunsButton)

        self.updateBitOsButton = QPushButton(BitLink)
        self.updateBitOsButton.setObjectName(u"updateBitOsButton")
        self.updateBitOsButton.setEnabled(False)
        self.updateBitOsButton.setFont(font1)

        self.verticalLayout_5.addWidget(self.updateBitOsButton)

        self.uploadTemplateButton = QPushButton(BitLink)
        self.uploadTemplateButton.setObjectName(u"uploadTemplateButton")
        self.uploadTemplateButton.setEnabled(False)
        self.uploadTemplateButton.setFont(font1)

        self.verticalLayout_5.addWidget(self.uploadTemplateButton)


        self.horizontalLayout_5.addLayout(self.verticalLayout_5)

        self.verticalLayout_2 = QVBoxLayout()
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.uploadRunsButton = QPushButton(BitLink)
        self.uploadRunsButton.setObjectName(u"uploadRunsButton")
        self.uploadRunsButton.setEnabled(False)
        self.uploadRunsButton.setFont(font1)

        self.verticalLayout_2.addWidget(self.uploadRunsButton)

        self.summaryButton = QPushButton(BitLink)
        self.summaryButton.setObjectName(u"summaryButton")
        self.summaryButton.setEnabled(False)
        self.summaryButton.setFont(font1)

        self.verticalLayout_2.addWidget(self.summaryButton)

        self.horizontalLayout_4 = QHBoxLayout()
        self.horizontalLayout_4.setObjectName(u"horizontalLayout_4")
        self.resetDbButton = QToolButton(BitLink)
        self.resetDbButton.setObjectName(u"resetDbButton")

        self.horizontalLayout_4.addWidget(self.resetDbButton)

        self.verLabel = QLabel(BitLink)
        self.verLabel.setObjectName(u"verLabel")
        self.verLabel.setAlignment(Qt.AlignRight|Qt.AlignTrailing|Qt.AlignVCenter)

        self.horizontalLayout_4.addWidget(self.verLabel)

        self.devButton = QToolButton(BitLink)
        self.devButton.setObjectName(u"devButton")

        self.horizontalLayout_4.addWidget(self.devButton)


        self.verticalLayout_2.addLayout(self.horizontalLayout_4)


        self.horizontalLayout_5.addLayout(self.verticalLayout_2)


        self.verticalLayout_6.addLayout(self.horizontalLayout_5)


        self.verticalLayout_7.addLayout(self.verticalLayout_6)

        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.logo = QLabel(BitLink)
        self.logo.setObjectName(u"logo")
        self.logo.setPixmap(QPixmap(u"CXL-logo-55x55.png"))

        self.horizontalLayout.addWidget(self.logo)

        self.statusLabel = QLabel(BitLink)
        self.statusLabel.setObjectName(u"statusLabel")
        sizePolicy1 = QSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.statusLabel.sizePolicy().hasHeightForWidth())
        self.statusLabel.setSizePolicy(sizePolicy1)
        font2 = QFont()
        font2.setPointSize(12)
        font2.setBold(True)
        font2.setWeight(75)
        self.statusLabel.setFont(font2)
        self.statusLabel.setFrameShape(QFrame.NoFrame)
        self.statusLabel.setAlignment(Qt.AlignCenter)

        self.horizontalLayout.addWidget(self.statusLabel)

        self.horizontalLayout.setStretch(1, 2)

        self.verticalLayout_7.addLayout(self.horizontalLayout)


        self.horizontalLayout_8.addLayout(self.verticalLayout_7)

        self.verticalLayout_9 = QVBoxLayout()
        self.verticalLayout_9.setObjectName(u"verticalLayout_9")
        self.axisRangeFrame = QFrame(BitLink)
        self.axisRangeFrame.setObjectName(u"axisRangeFrame")
        self.axisRangeFrame.setFrameShape(QFrame.StyledPanel)
        self.axisRangeFrame.setFrameShadow(QFrame.Raised)
        self.verticalLayout_8 = QVBoxLayout(self.axisRangeFrame)
        self.verticalLayout_8.setSpacing(4)
        self.verticalLayout_8.setObjectName(u"verticalLayout_8")
        self.verticalLayout_8.setContentsMargins(4, 0, 4, 0)
        self.horizontalLayout_7 = QHBoxLayout()
        self.horizontalLayout_7.setObjectName(u"horizontalLayout_7")
        self.xMax = QLabel(self.axisRangeFrame)
        self.xMax.setObjectName(u"xMax")
        self.xMax.setFont(font1)

        self.horizontalLayout_7.addWidget(self.xMax)

        self.xMaxInput = QLineEdit(self.axisRangeFrame)
        self.xMaxInput.setObjectName(u"xMaxInput")
        self.xMaxInput.setFont(font1)

        self.horizontalLayout_7.addWidget(self.xMaxInput)

        self.yMax = QLabel(self.axisRangeFrame)
        self.yMax.setObjectName(u"yMax")
        self.yMax.setFont(font1)

        self.horizontalLayout_7.addWidget(self.yMax)

        self.yMaxInput = QLineEdit(self.axisRangeFrame)
        self.yMaxInput.setObjectName(u"yMaxInput")
        self.yMaxInput.setFont(font1)

        self.horizontalLayout_7.addWidget(self.yMaxInput)


        self.verticalLayout_8.addLayout(self.horizontalLayout_7)


        self.verticalLayout_9.addWidget(self.axisRangeFrame)

        self.listWidget = QListWidget(BitLink)
        self.listWidget.setObjectName(u"listWidget")
        self.listWidget.setEnabled(True)
        self.listWidget.setSelectionMode(QAbstractItemView.MultiSelection)

        self.verticalLayout_9.addWidget(self.listWidget)

        self.horizontalLayout_6 = QHBoxLayout()
        self.horizontalLayout_6.setObjectName(u"horizontalLayout_6")
        self.loadDbButton = QPushButton(BitLink)
        self.loadDbButton.setObjectName(u"loadDbButton")

        self.horizontalLayout_6.addWidget(self.loadDbButton)

        self.exportLogButton = QPushButton(BitLink)
        self.exportLogButton.setObjectName(u"exportLogButton")

        self.horizontalLayout_6.addWidget(self.exportLogButton)


        self.verticalLayout_9.addLayout(self.horizontalLayout_6)


        self.horizontalLayout_8.addLayout(self.verticalLayout_9)


        self.retranslateUi(BitLink)

        self.connectDeviceButton.setDefault(False)


        QMetaObject.connectSlotsByName(BitLink)
    # setupUi

    def retranslateUi(self, BitLink):
        BitLink.setWindowTitle(QCoreApplication.translate("BitLink", u"BitLink-NABIT data portal", None))
        self.displayNameLabel.setText(QCoreApplication.translate("BitLink", u"Hello User!", None))
        self.label_2.setText(QCoreApplication.translate("BitLink", u"Email:", None))
        self.emailInput.setText("")
        self.label_3.setText(QCoreApplication.translate("BitLink", u"Password: ", None))
        self.passwordInput.setText("")
        self.signInButton.setText(QCoreApplication.translate("BitLink", u"Sign In", None))
        self.label_4.setText(QCoreApplication.translate("BitLink", u"<a href=\"https://cxlnabit.web.app/\">Don't have an account? Sign Up</a>", None))
        self.connectDeviceButton.setText(QCoreApplication.translate("BitLink", u"Connect to Device", None))
        self.exportRunsButton.setText(QCoreApplication.translate("BitLink", u"Export Runs", None))
        self.updateBitOsButton.setText(QCoreApplication.translate("BitLink", u"Update BitOS", None))
        self.uploadTemplateButton.setText(QCoreApplication.translate("BitLink", u"Upload Template", None))
        self.uploadRunsButton.setText(QCoreApplication.translate("BitLink", u"Upload Runs to Cloud", None))
        self.summaryButton.setText(QCoreApplication.translate("BitLink", u"Account Summary", None))
        self.resetDbButton.setText(QCoreApplication.translate("BitLink", u"*#", None))
        self.verLabel.setText(QCoreApplication.translate("BitLink", u"BitLink-Ver 0.1.0", None))
        self.devButton.setText(QCoreApplication.translate("BitLink", u"...", None))
        self.logo.setText("")
        self.statusLabel.setText(QCoreApplication.translate("BitLink", u"Welcome", None))
        self.xMax.setText(QCoreApplication.translate("BitLink", u"X_max:", None))
        self.xMaxInput.setText("")
        self.yMax.setText(QCoreApplication.translate("BitLink", u"Y_max:", None))
        self.yMaxInput.setText("")
        self.loadDbButton.setText(QCoreApplication.translate("BitLink", u"Load .db File", None))
        self.exportLogButton.setText(QCoreApplication.translate("BitLink", u"Export Logs", None))
    # retranslateUi

