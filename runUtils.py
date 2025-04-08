import os, json
from pathlib import Path
import pandas as pd
import logging
import time

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import (MultipleLocator, AutoMinorLocator)

from detectMethods import BITdetectMethods
from airtableUtils import AirtableObj, testlogProcess

airtableObj = AirtableObj()


USER_CANCELLED = 0
POS = 1
NEG = 2
UNDEFINED = 3
INVALID = 4

RESULT_DICT = {POS: 'POS', NEG: 'NEG', UNDEFINED: 'UNDEFINED', INVALID: 'INVALID'}

class BIT_Runs:
    def __init__(self, dfDict, deviceID_lookup):
        self.dfDict = dfDict
        self.runsInfo = None
        self.getIdList(dfDict)
        self.CHANNELNUM = 5
        self.deviceID_lookup = deviceID_lookup
    
    def getIdList(self, dfDict):
        runsTb = dfDict['Runs']
        assayTb = dfDict['AssayDefinitions']
        self.runsInfo = runsTb.join(assayTb[['Id', 'Name', 'Version']].set_index('Id'), on='AssayDefinitionId', lsuffix='_r', rsuffix='_a')
        self.runsInfo.reset_index()
        for index, row in self.runsInfo.iterrows():
            if row['Result'] == USER_CANCELLED:
                self.runsInfo.drop(index, inplace=True)
        
        self.fullIdList = self.runsInfo['Id'].values

    def get_device_id(self, device_sn):
        """Look up device ID based on device serial number"""
        if self.deviceID_lookup is None:
            return device_sn
            
        try:
            device_id = self.deviceID_lookup.loc[
                self.deviceID_lookup['Device S/N'] == device_sn, 
                'Device ID'
            ].values[0]
            return device_id
        except (KeyError, IndexError):
            return device_sn
    
    def exportRuns(self, runIdList = None, exportPath = None, axis_range = None):
        if runIdList is None:
            runIdList = self.fullIdList
        if exportPath is None:
            exportPath = os.getcwd()
        if axis_range is None:
            axis_range = {'x_max': 30, 'y_max': 500}
            
        for runId in runIdList:
            run = self.getRun(runId)
            plt, plotTitle = self.plotter(run, axis_range)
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

    def jsonBuilder(self, runIdList = None, exportPath = None):
        if runIdList is None:
            runIdList = self.fullIdList
        if exportPath is None:
            exportPath = Path.cwd()
        else:
            exportPath = Path(exportPath)
        
        if len(runIdList) == 0:
            logging.warning("runIdList is empty. No JSON file will be created.")
            return
        
        jsonList = []
        for runId in runIdList:
            try:
                jsonDict = self.dumpRun2Json(runId)
                if jsonDict:
                    jsonList.append(jsonDict)
            except Exception as e:
                logging.error(f"Failed to dump JSON for run ID {runId}: {e}")
                continue

        savePath = exportPath / 'json'
        savePath.mkdir(parents=True, exist_ok=True)

        jsonFile = None
        
        # DeviceSN_SoftwareVersion_#ofRuns.json
        if jsonList:
            numOfRuns = len(jsonList)
            
            # Get deviceSN and softwareVersion from the first run
            deviceSN = jsonList[0]["deviceSN"]
            softwareVersion = jsonList[0]["softwareVersion"]
            
            # Use timestamp for legacy databases
            if deviceSN == "LEGACY" or softwareVersion == "NA":
                timestamp = int(time.time())
                jsonFileName = f'LEGACY_DB_{timestamp}_{numOfRuns} run records.json'
            else:
                jsonFileName = f'{deviceSN}_{softwareVersion}_{numOfRuns} run records.json'
                
            jsonFile = savePath / jsonFileName
            try:
                with open(jsonFile, 'w') as file:
                    json.dump(jsonList, file)
                logging.info(f"JSON file created successfully: {jsonFile}")
            except Exception as e:
                logging.error(f"Failed to write JSON file: {e}")
                jsonFile = None
        else:
            logging.warning("No valid JSON data to write to file.")
        
        return jsonFile
    
    def plotter(self, run, axis_range=None):
        plt.style.use('seaborn-v0_8-bright')

        plt.rc('axes', linewidth=2)
        font = {'weight' : 'bold',
        'size'   : 21}
        plt.rc('font', **font)
        testInfo, lysisReads, detectReads = run
        bitMath = BITdetectMethods()
        
        time = detectReads['Time']
        signalList = detectReads['Signals']

        if axis_range is None:
            x_max, y_max = 30, 500
        else:
            x_max = axis_range.get('x_max', 30)
            y_max = axis_range.get('y_max', 500)
        
        x = time / 60000 - 5
        yMin = 0

        deviceSN, barcode, sampleId, assayVersion, ChLabel, OverallResult = testInfo['DeviceSN'], testInfo['Barcode'], testInfo['SampleId'], testInfo['Assay.Version'], detectReads['Target'], testInfo['OverallResult']
        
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
        
        deviceId = self.get_device_id(deviceSN)
        if assayName != 'Dev_Mode':
            title = f'{deviceId}-{barcode}-{sampleId}-{assayVersion}'
        else:
            title = f'{deviceId}-{barcode}-{sampleId}-{assayName}'
        plt.title(title, fontsize = 20, fontweight = 'bold')
        box = ax.get_position()
        ax.set_position([box.x0*0.35, box.y0, box.width * 1.2, box.height])
        ax.grid(linestyle = '-.')
        ax.legend(loc='upper right',  ncol=1)
        
        # Print diffs data in plot
        diffs_text = f'Diffs(mvs) = Ch1:{featList[0][0]}, Ch2:{featList[1][0]}, Ch3:{featList[2][0]}, Ch4:{featList[3][0]}, Ch5:{featList[4][0]}'
        Tqs_text = f'Tqs(mins) = Ch1:{featList[0][1]}, Ch2:{featList[1][1]}, Ch3:{featList[2][1]}, Ch4:{featList[3][1]}, Ch5:{featList[4][1]}'
        avgRate_text = f'avgRate(C/10sec) = Ch1:{featList[0][3]}, Ch2:{featList[1][3]}, Ch3:{featList[2][3]}, Ch4:{featList[3][3]}, Ch5:{featList[4][3]}'
        
        text_location = int(0.9 * y_max)
        lineSpace = int((y_max - yMin)* 0.1)
        plt.text(-4, text_location, diffs_text)
        plt.text(-4, text_location - lineSpace, Tqs_text)
        plt.text(-4, text_location - 2 * lineSpace, avgRate_text)

        plt.axis([-5, x_max, yMin, y_max])
        ax.xaxis.set_major_locator(MultipleLocator(x_max/6))
        ax.xaxis.set_major_formatter('{x:.0f}')
        ax.xaxis.set_minor_locator(MultipleLocator(x_max/12))

        major_locator = (y_max - yMin) / 10
        ax.yaxis.set_major_locator(MultipleLocator(major_locator))
        ax.yaxis.set_major_formatter('{x:.0f}')
        ax.yaxis.set_minor_locator(MultipleLocator(major_locator / 2))

        testlogProcess(title, airtableObj)

        return plt, title
                    
    def getRun(self, runId):
        # runId type is INT
        run = self.runQuery(int(runId))
        return run
    
    def _handleNarray(self, arr):
        if isinstance(arr, np.ndarray):
            return arr.tolist()
        else:
            if isinstance(arr[0], np.ndarray):
                arr = [i.tolist() for i in arr]
            return arr

    def dumpRun2Json(self, runId):
        run = self.getRun(runId)
        testInfo, _, detectReads = run
        sampleId = testInfo['SampleId']
        barcode = testInfo['Barcode']
        assayName = testInfo['Assay.Name']
        overallResult = testInfo['OverallResult']
        createdDate = testInfo['CreatedDate']

        assayTargets = self._handleNarray(detectReads['Target'])
        chResult = self._handleNarray(detectReads['ChResult'])
        detectReadings = self._handleNarray(detectReads['Signals'])

        timeSeies = detectReads['Time']
        if len(timeSeies) < 10:
            return None

        # calculate detection period
        detectionPeriod = round(np.diff(timeSeies).mean()/1000)
        
        id = testInfo['RunId']
        operatorId = testInfo['UserId']
        deviceSN = testInfo['DeviceSN']
        softwareVersion = testInfo['SoftwareVersion']
        
        # For older databases without DeviceSN, use a common identifier
        if deviceSN == "NA":
            deviceSN = "LEGACY"
            ruid = f'{deviceSN}-{id}'
        else:
            ruid = f'{deviceSN}-{id}'

        jsonDict = {'ruid': ruid, 'sampleId': sampleId, 'barcode': barcode, 'assayName': assayName, 'overallResult': overallResult, 'createdDate': createdDate, \
                    'detectionPeriod': detectionPeriod, 'operatorId': operatorId, 'deviceSN': deviceSN, 'softwareVersion': softwareVersion,\
                    'assayTarget_1': assayTargets[0], 'assayTarget_2': assayTargets[1], 'assayTarget_3': assayTargets[2], 'assayTarget_4': assayTargets[3], 'assayTarget_5': assayTargets[4], \
                    'chResult_1': chResult[0], 'chResult_2': chResult[1], 'chResult_3': chResult[2], 'chResult_4': chResult[3], 'chResult_5': chResult[4], \
                    'detectReading_1': detectReadings[0], 'detectReading_2': detectReadings[1], 'detectReading_3': detectReadings[2], 'detectReading_4': detectReadings[3], 'detectReading_5': detectReadings[4]} 
                        
        return jsonDict
    
    def runQuery(self, runId):
        runsTb, targetTb, readsTb = self.dfDict['Runs'], self.dfDict['TargetResults'], self.dfDict['Readings']
        lysisTb, assayTb = self.dfDict['LysisReadings'], self.dfDict['AssayDefinitions']
        
        targetRow = runsTb.loc[runsTb['Id'] == runId]
        
        # Check if DeviceSN and SoftwareVersion columns exist
        columns_to_get = ['SampleId', 'Barcode', 'CreatedDate', 'Comments', 'AssayDefinitionId', 'Result', 'UserId']
        has_device_sn = 'DeviceSN' in runsTb.columns
        has_software_version = 'SoftwareVersion' in runsTb.columns
        
        if has_device_sn:
            columns_to_get.append('DeviceSN')
        if has_software_version:
            columns_to_get.append('SoftwareVersion')
            
        # Log for debugging
        if not has_device_sn or not has_software_version:
            logging.info(f"Legacy database detected - DeviceSN exists: {has_device_sn}, SoftwareVersion exists: {has_software_version}")
            
        # Get values from the row
        values = targetRow[columns_to_get].values[0]
        
        # Assign values to variables
        if len(columns_to_get) == 7:  # No DeviceSN and SoftwareVersion
            sampleId, barcode, createdDate, comments, assayId, OverallResult, userId = values
            deviceSN = "NA"  # Default value
            softwareVersion = "NA"  # Default value
            logging.info(f"Using default values for runId {runId}: DeviceSN={deviceSN}, SoftwareVersion={softwareVersion}")
        elif len(columns_to_get) == 8:  # Only DeviceSN exists
            sampleId, barcode, createdDate, comments, assayId, OverallResult, userId, deviceSN = values
            softwareVersion = "NA"  # Default value
            logging.info(f"Using default value for runId {runId}: SoftwareVersion={softwareVersion}")
        else:  # Both DeviceSN and SoftwareVersion exist
            sampleId, barcode, createdDate, comments, assayId, OverallResult, userId, deviceSN, softwareVersion = values
        
        overallResultStr = None

        overallResultStr = RESULT_DICT[OverallResult]
        
        assayName = assayTb.loc[assayTb['Id'] == assayId]['Name'].values[0]
        assayVersion = assayTb.loc[assayTb['Id'] == assayId]['Version'].values[0]
        
        lysisTime = lysisTb.loc[lysisTb['RunId'] == runId]['TimeOffsetMs'].values
        lysisTemp = lysisTb.loc[lysisTb['RunId'] == runId]['Temperature'].values
        
        # dectect reads
        # target and reuslt
        Wells = targetTb.loc[targetTb['RunId'] == runId]['Well'].values
        ChLabel = targetTb.loc[targetTb['RunId'] == runId]['Name'].values
        ChResult = targetTb.loc[targetTb['RunId'] == runId]['Result'].values
        # convert chResult to str
        ChResult = [RESULT_DICT[i] for i in ChResult]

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
            overallResultStr, 'Assay.Name': assayName, 'Assay.Version': assayVersion, 'Comments': comments, 'RunId': runId, 'UserId':userId, 'DeviceSN': deviceSN, 'SoftwareVersion': softwareVersion}
        lysisReads = [lysisTime, lysisTemp]
        detectReads ={'Time': detectTime, 'CartTemp': cartTemp, 'AdcTemp': adcTemp, 'Signals': pdReads, 'Well': Wells, 'Target': ChLabel, 'ChResult': ChResult, 'ChVolDiff': ChVolDiff}
        
        return [testInfo, lysisReads, detectReads]