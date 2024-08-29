import os, sqlite3
import paramiko, sqlalchemy
import pandas as pd

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import (MultipleLocator, AutoMinorLocator)
     
from PySide2.QtCore import *
from PySide2.QtGui import *
from PySide2.QtWidgets import *

from detectMethods import BITdetectMethods



def sql2Dataframes():
    db_name = "cxl.db"
    table_name = ['Runs', 'TargetResults', 'Readings', 'LysisReadings','AssayDefinitions']
    dfDict = {}

    engine = sqlalchemy.create_engine("sqlite:///%s" % db_name, execution_options={"sqlite_raw_colnames": True})
    for table in table_name:
        df = pd.read_sql_table(table, engine)
        dfDict[table] = df
    return dfDict

USER_CANCELLED = 0
POS = 1
NEG = 2
UNDEFINED = 3
INVALID = 4

class BIT_Runs:
    def __init__(self, dfDict):
        self.dfDict = dfDict
        self.runsInfo = None
        self.getIdList(dfDict)
        self.CHANNELNUM = 5
        print(self.gs)
    
    def getIdList(self, dfDict):
        runsTb = dfDict['Runs']
        assayTb = dfDict['AssayDefinitions']
        self.runsInfo = runsTb.join(assayTb[['Id', 'Name', 'Version']].set_index('Id'), on='AssayDefinitionId', lsuffix='_r', rsuffix='_a')
        self.runsInfo.reset_index()
        for index, row in self.runsInfo.iterrows():
            if row['Result'] == 0:
                self.runsInfo.drop(index, inplace=True)
        
        self.fullIdList = self.runsInfo['Id'].values
    
    def exportRuns(self, runIdList = None , exportPath = None):
        if runIdList is None:
            runIdList = self.fullIdList
        if exportPath is None:
            exportPath = os.getcwd()
            
        for runId in runIdList:
            
            run = self.getRun(runId)
            
            plt, plotTitle = self.plotter(run)
            self.csvBuilder(run, exportPath, plotTitle)
            
            savePath = os.path.join(exportPath, 'plots')
            if not os.path.isdir(savePath):
                os.mkdir(savePath)
            plt.savefig(os.path.join(savePath, f'{plotTitle}.png'))
            
    def csvBuilder(self, run, exportPath, title):
        testInfo, lysisReads, detectReads = run
        
        savePath = os.path.join(exportPath, 'csvs')
        if not os.path.isdir(savePath):
            os.mkdir(savePath)
        
        csvFileName = f'{title}.csv'
        csvFile = os.path.join(savePath, csvFileName)
        
        with open(csvFile,'w', newline = '') as file:
            header = ''
            data = ''
            
            for key, value in testInfo.items():
                header += f'{key},'
                data += f'{value},'
            header = header[:-1] + '\n'
            data = data[:-1] + '\n'
            file.write(header)
            file.write(data)
            file.write('\n')
            
            file.write('LysisType,LysisReadings\n')
            file.write('Time,'+','.join(map(str, lysisReads[0]))+'\n')
            file.write('Temp,'+','.join(map(str, lysisReads[1]))+'\n')
            file.write('\n')
            file.write('Well,Type,TargetName,Result,VoltageDifference,Readings\n')
            file.write(',Time,,,,'+','.join(map(str, detectReads['Time']))+'\n')
            file.write(',CartTemp,,,,'+','.join(map(str, detectReads['CartTemp']))+'\n')
            file.write(',AdcTemp,,,,'+','.join(map(str, detectReads['AdcTemp']))+'\n')
            for i in range(self.CHANNELNUM):
                well = detectReads['Well'][i]
                targetName = detectReads['Target'][i]
                result = 'Amplified' if detectReads['ChResult'][i] == 1 else 'NotAmplified'
                voltageDifference = detectReads['ChVolDiff'][i]
                signal = detectReads['Signals'][i]
                file.write(f'{well},Target,{targetName},{result},{voltageDifference},'+','.join(map(str, signal))+'\n')
    
    def plotter(self, run):
        plt.style.use('seaborn-v0_8-bright')

        plt.rc('axes', linewidth=2)
        font = {'weight' : 'bold',
        'size'   : 21}
        plt.rc('font', **font)
        testInfo, lysisReads, detectReads = run
        bitMath = BITdetectMethods()
        
        time = detectReads['Time']
        signalList = detectReads['Signals']

        x = time / 60000 - 5
        yMin, yMax = 0, 500

        sampleId, barcode, ChLabel, OverallResult = testInfo['SampleId'], testInfo['Barcode'], detectReads['Target'], testInfo['OverallResult']
        
        assayName = testInfo['Assay.Name']

        featList = np.zeros((5,4))

        if len(signalList) != 0:

            for i in range(self.CHANNELNUM):
                _, diff, cp, stepWidth, avgRate = bitMath.labelSteps(signalList[i])
                    
                if diff == 0 and len(signalList[i]) >= 50:
                    diff = round(bitMath.consecutiveSum(np.diff(signalList[i]), 50), 1)
                featList[i] = [diff, cp, stepWidth, avgRate]

        plt.figure(num=None, figsize=(24, 6), dpi=60)
        ax = plt.subplot(111)
        penList = ['r', '#35ff35', '#3535ff', '#35ffff', '#ff35ff']
        for i in range(self.CHANNELNUM):
            ax.plot(x, signalList[i], color = penList[i], linewidth=2, label=ChLabel[i])

        plt.xlabel('Time (mins)', fontsize = 19, fontweight = 'bold')
        plt.ylabel('Signal (mvs)', fontsize = 19, fontweight = 'bold')
        
        if assayName != 'Dev_Mode':
            title = f'{sampleId}-{barcode}-{OverallResult}'
        else:
            title = f'{sampleId}-{barcode}-{assayName}'
        plt.title(title, fontsize = 20, fontweight = 'bold')
        box = ax.get_position()
        ax.set_position([box.x0*0.35, box.y0, box.width * 1.2, box.height])
        ax.grid(linestyle = '-.')
        ax.legend(loc='upper right',  ncol=1)
        
        # Print diffs data in plot
        diffs_text = f'Diffs(mvs) = Ch1:{featList[0][0]}, Ch2:{featList[1][0]}, Ch3:{featList[2][0]}, Ch4:{featList[3][0]}, Ch5:{featList[4][0]}'
        Tqs_text = f'Tqs(mins) = Ch1:{featList[0][1]}, Ch2:{featList[1][1]}, Ch3:{featList[2][1]}, Ch4:{featList[3][1]}, Ch5:{featList[4][1]}'
        avgRate_text = f'avgRate(C/10sec) = Ch1:{featList[0][3]}, Ch2:{featList[1][3]}, Ch3:{featList[2][3]}, Ch4:{featList[3][3]}, Ch5:{featList[4][3]}'
        
        text_location = int(0.9 * yMax)
        lineSpace = int((yMax - yMin)* 0.1)
        plt.text(-4, text_location, diffs_text)
        plt.text(-4, text_location - lineSpace, Tqs_text)
        plt.text(-4, text_location - 2 * lineSpace, avgRate_text)

        plt.axis([-5,30, yMin, yMax])
        ax.xaxis.set_major_locator(MultipleLocator(5))
        ax.xaxis.set_major_formatter('{x:.0f}')
        ax.xaxis.set_minor_locator(MultipleLocator(2.5))

        major_locator = (yMax - yMin) / 10
        ax.yaxis.set_major_locator(MultipleLocator(major_locator))
        ax.yaxis.set_major_formatter('{x:.0f}')
        ax.yaxis.set_minor_locator(MultipleLocator(major_locator / 2))

        return plt, title
                    
    def getRun(self, runId):
        # runId type is INT
        run = self.runQuery(int(runId))
        return run
    
    def runQuery(self, runId):
        runsTb, targetTb, readsTb = self.dfDict['Runs'], self.dfDict['TargetResults'], self.dfDict['Readings']
        lysisTb, assayTb = self.dfDict['LysisReadings'], self.dfDict['AssayDefinitions']
        
        targetRow = runsTb.loc[runsTb['Id'] == runId]
        
        sampleId, barcode, createdDate, comments, assayId, OverallResult = targetRow[['SampleId', 'Barcode', 'CreatedDate', 'Comments', 'AssayDefinitionId', 'Result']].values[0]
        
        overallResultStr = None
        
        if OverallResult == POS:
            overallResultStr = 'POS'
        elif OverallResult == NEG:
            overallResultStr = 'NEG'
        elif OverallResult == UNDEFINED:
            overallResultStr = 'UNDEFINED'
        elif OverallResult == INVALID:
            overallResultStr = 'INVALID'
        
        assayName = assayTb.loc[assayTb['Id'] == assayId]['Name'].values[0]
        assayVersion = assayTb.loc[assayTb['Id'] == assayId]['Version'].values[0]
        
        lysisTime = lysisTb.loc[lysisTb['RunId'] == runId]['TimeOffsetMs'].values
        lysisTemp = lysisTb.loc[lysisTb['RunId'] == runId]['Temperature'].values
        
        # dectect reads
        # target and reuslt
        Wells = targetTb.loc[targetTb['RunId'] == runId]['Well'].values
        ChLabel = targetTb.loc[targetTb['RunId'] == runId]['Name'].values
        ChResult = targetTb.loc[targetTb['RunId'] == runId]['Result'].values
        ChVolDiff = targetTb.loc[targetTb['RunId'] == runId]['VoltageDifference'].values
        
        # temperature
        cartTemp = readsTb.loc[readsTb['RunId'] == runId]['CartTemp'].values
        adcTemp = readsTb.loc[readsTb['RunId'] == runId]['AdcTemp'].values
        
        # PD reads
        detectTime = readsTb.loc[readsTb['RunId'] == runId]['TimeOffsetMs'].values
        chList = ['PD1', 'PD2', 'PD3', 'PD4', 'PD5']
        pdReads = []
        for ch in chList:
            signal = readsTb.loc[readsTb['RunId'] == runId][ch].values
            pdReads.append(signal)


        testInfo = {'SampleId': sampleId, 'Barcode': barcode, 'CreatedDate': createdDate, 'OverallResult': \
            overallResultStr, 'Assay.Name': assayName, 'Assay.Version': assayVersion, 'Comments': comments, 'RunId': runId}
        lysisReads = [lysisTime, lysisTemp]
        detectReads ={'Time': detectTime, 'CartTemp': cartTemp, 'AdcTemp': adcTemp, 'Signals': pdReads, 'Well': Wells, 'Target': ChLabel, 'ChResult': ChResult, 'ChVolDiff': ChVolDiff}
        
        return [testInfo, lysisReads, detectReads]