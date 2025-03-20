import xml.etree.ElementTree as ET
import xml.dom.minidom
from datetime import datetime

templateXML = '''
<?xml version="1.0" encoding="utf-8"?>
<Assay xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema">
<AssaySchemaVersion>1</AssaySchemaVersion>
<Classification>Iuo</Classification>
<CreatedDate>2020-12-09T15:48:19.4086565Z</CreatedDate>
<DetectionMaxTime>1800</DetectionMaxTime>
<DetectionMinTime>600</DetectionMinTime>
<DetectionSamplePeriod>10000</DetectionSamplePeriod>
<DetectionDeltaTemperatureStart>1</DetectionDeltaTemperatureStart>
<DetectionTemperature>75</DetectionTemperature>
<EarlyCallExtensionReadings>300</EarlyCallExtensionReadings>
<EarlyCallEvaluationPeriodMinutes>1</EarlyCallEvaluationPeriodMinutes>
<InitialReadingsDiscard>75</InitialReadingsDiscard>
<IsEarlyCall>true</IsEarlyCall>
<EndRunOnEarlyCall>true</EndRunOnEarlyCall>
<KitBarcode>NBSC2</KitBarcode>
<LysisDeltaTemperatureStart>2</LysisDeltaTemperatureStart>
<LysisTemperatureA>98</LysisTemperatureA>
<LysisTemperatureB>0</LysisTemperatureB>
<LysisTimeA>300</LysisTimeA>
<LysisTimeB>0</LysisTimeB>
<Name>SARS-CoV-2</Name>
<ReleaseDate xsi:nil="true" />
<RateThreshold>0.3</RateThreshold>
<WidthLb>15</WidthLb>
<AvgRateLb>0.84</AvgRateLb>
<Type>Qualitative</Type>
<OverallResultRules>
</OverallResultRules>
<Targets>
<Target>
<Name>Positive Control</Name>
<Well>1</Well>
<Type>PositiveControl</Type>
<PositiveThreshold>40</PositiveThreshold>
<ReplicateGroup xsi:nil="true" />
<Reportable>false</Reportable>
</Target>
<Target>
<Name>GeneN_1</Name>
<Well>2</Well>
<Type>Target</Type>
<PositiveThreshold>40</PositiveThreshold>
<ReplicateGroup>1</ReplicateGroup>
<Reportable>true</Reportable>
</Target>
<Target>
<Name>GeneN_2</Name>
<Well>3</Well>
<Type>Target</Type>
<PositiveThreshold>40</PositiveThreshold>
<ReplicateGroup>1</ReplicateGroup>
<Reportable>true</Reportable>
</Target>
<Target>
<Name>GeneM_1</Name>
<Well>4</Well>
<Type>Target</Type>
<PositiveThreshold>60</PositiveThreshold>
<ReplicateGroup>2</ReplicateGroup>
<Reportable>true</Reportable>
</Target>
<Target>
<Name>GeneM_2</Name>
<Well>5</Well>
<Type>Target</Type>
<PositiveThreshold>60</PositiveThreshold>
<ReplicateGroup>2</ReplicateGroup>
<Reportable>true</Reportable>
</Target>
</Targets>
<Version>0.0.1</Version>
</Assay>
'''

def setGenADFpro(assay):
    editableItems = {'Name' : 'Name of new ADF(no space): ', 'KitBarcode' : 'Barcode prefix: ', 'LysisTemperatureA' : 'Lysis temperature (C): ', \
                 'LysisTimeA' : 'Lysis duration (s): ','DetectionTemperature' : 'Detection temperature (C): ', \
                 'DetectionMaxTime' : 'Detection duration (s): ', 'IsEarlyCall' : 'Enable early call for this access (true/false): ', \
                 'RateThreshold' : 'RateThreshold (0.15-1)', 'WidthLb' : 'WidthLb (10-40): ', \
                 'AvgRateLb' : 'AvgRateLb (0.5-5): ' }

    for item in editableItems:
        _item = assay.find(item)
        newValue = input(editableItems[item])
        if item == 'Name':
            adfName = newValue
        elif item == 'KitBarcode':
            kitBarcode = newValue
        _item.text = newValue
    return adfName, kitBarcode

def setAssayTargets(assay):
    typeList = ['PositiveControl', 'Target']
    trueOrFalse = ['true', 'false']
    targets = assay.find('Targets')
    for target in targets.findall('Target'):
        name = target.find('Name')
        wellNum = target.find('Well')
        type = target.find('Type')
        positiveThreshold = target.find('PositiveThreshold')
        reportable = target.find('Reportable')
        print(f'Defining taget for well {wellNum.text}: ')
        name.text = input('Target name: ')
        typeSlt = input('Target type (input 1 or 2, 1. Positive Control; 2. Target): ')
        if typeSlt == '1':
            type.text = typeList[0]
        elif typeSlt == '2':
            type.text = typeList[1]
        positiveThreshold.text = input('Detecion threshold(mvs): ')
        reportableSlt = input('Reportable (input 1 or 2, 1. true; 2. false): ')
        if reportableSlt == '1':
            reportable.text = trueOrFalse[0]
        elif reportableSlt == '2':
            reportable.text = trueOrFalse[1]

def setOverallResultRules(assay):
    RulesParent = assay.find('OverallResultRules')
    print('*****Create <Invalid> reuslt rule*****')
    rule = ruleCreater('Invalid')
    addRule(RulesParent, rule)
    print('*****Create <Negative> reuslt rule*****')
    rule = ruleCreater('Negative')
    addRule(RulesParent, rule)

    print('*****Create <Positive> reuslt rule*****')

    while True:
        rule = ruleCreater()
        addRule(RulesParent, rule)

        addMoreSlt = input('Add another <Positive> reuslt rule? (Y/N):')
        if addMoreSlt == 'Y' or addMoreSlt == 'y':
            continue
        elif addMoreSlt == 'N' or addMoreSlt == 'n':
            break

def ruleCreater(overallResult = 'Positive', allowMultiple = 'false'):
    ruleAttrib = {}
    wellResultList = ['Amplified', 'NotAmplified']

    for i in range(5):
        key = f'Well{i+1}Result'
        reusltSlt = input(f'Set result for Well {i+1} (1. Amplified; 2. NotAmplified; enter x to end current rule):')
        if reusltSlt == '1':
            value = wellResultList[0]
        elif reusltSlt =='2':
            value = wellResultList[1]
        elif reusltSlt == 'x':
            break
        ruleAttrib[key] = value
    ruleAttrib['OverallResult'] = overallResult
    ruleAttrib['AllowMultiple'] = allowMultiple

    return ruleAttrib

def addRule(parent, rule):
    ET.SubElement(parent, 'OverallResultRule', rule)


if __name__ == '__main__':

    tree = ET.ElementTree()
    root = ET.fromstring(templateXML.replace('\n', ''))
    tree._setroot(root)

    print('#######################################')
    print('        General ADF properties         ')
    print('#######################################')

    adfName, kitBarcode = setGenADFpro(root)

    print('#######################################')
    print('       Assay targets properties        ')
    print('#######################################')

    setAssayTargets(root)

    print('#######################################')
    print('       Assay OverallResult Rules       ')
    print('#######################################')

    setOverallResultRules(root)

    createDate = datetime.now().strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    root.find('CreatedDate').text = createDate

    xmlStr = xml.dom.minidom.parseString(ET.tostring(root)).toprettyxml(indent='  ', newl='\n', encoding="utf-8")
    root = ET.fromstring(xmlStr)
    tree._setroot(root)

    # tree.write(f'test.xml', encoding="utf-8")
    # replace space to '-'
    adfName = adfName.replace(' ', '-')
    tree.write(f'{adfName}-{kitBarcode}.xml', encoding="utf-8")
