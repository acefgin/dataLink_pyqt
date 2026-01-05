import pytest
import pandas as pd
import numpy as np
import os
from unittest.mock import patch, MagicMock
from runUtils import BIT_Runs, POS, NEG, UNDEFINED, INVALID

@pytest.fixture
def mock_df_dict():
    return {
        'Runs': pd.DataFrame({
            'Id': [1, 2],
            'AssayDefinitionId': [100, 101],
            'Result': [POS, NEG],
            'SampleId': ['S1', 'S2'],
            'Barcode': ['B1', 'B2'],
            'CreatedDate': ['2023-01-01', '2023-01-02'],
            'UserId': ['U1', 'U2'],
            'DeviceSN': ['D1', 'D2'],
            'SoftwareVersion': ['V1', 'V2'],
            'Comments': ['', '']
        }),
        'AssayDefinitions': pd.DataFrame({
            'Id': [100, 101],
            'Name': ['Assay1', 'Assay2'],
            'Version': ['1.0', '2.0']
        }),
        'TargetResults': pd.DataFrame({
            'RunId': [1, 1, 1, 1, 1, 2, 2, 2, 2, 2],
            'Well': ['W1', 'W2', 'W3', 'W4', 'W5', 'W1', 'W2', 'W3', 'W4', 'W5'],
            'Name': ['T1', 'T2', 'T3', 'T4', 'T5', 'T1', 'T2', 'T3', 'T4', 'T5'],
            'Result': [POS, NEG, UNDEFINED, INVALID, POS, NEG, UNDEFINED, INVALID, POS, NEG],
            'VoltageDifference': [1.1, 2.2, 3.3, 4.4, 5.5, 1.2, 2.3, 3.4, 4.5, 5.6]
        }),
        'Readings': pd.DataFrame({
            'RunId': [1] * 15 + [2] * 15,
            'TimeOffsetMs': list(range(100, 1600, 100)) * 2,
            'CartTemp': [37.0 + i * 0.1 for i in range(15)] * 2,
            'AdcTemp': [36.0 + i * 0.1 for i in range(15)] * 2,
            'PD1': [1.0 + i * 0.1 for i in range(15)] * 2,
            'PD2': [2.0 + i * 0.1 for i in range(15)] * 2,
            'PD3': [3.0 + i * 0.1 for i in range(15)] * 2,
            'PD4': [4.0 + i * 0.1 for i in range(15)] * 2,
            'PD5': [5.0 + i * 0.1 for i in range(15)] * 2
        }),
        'LysisReadings': pd.DataFrame({
            'RunId': [1] * 15 + [2] * 15,
            'TimeOffsetMs': list(range(50, 800, 50)) * 2,
            'Temperature': [60.0 + i * 0.2 for i in range(15)] * 2
        })
    }

@pytest.fixture
def bit_runs(mock_df_dict):
    return BIT_Runs(mock_df_dict)

def test_init(bit_runs):
    assert bit_runs.CHANNELNUM == 5
    assert bit_runs.runsInfo is not None
    assert bit_runs.fullIdList is not None

def test_getIdList(bit_runs):
    assert len(bit_runs.fullIdList) == 2
    assert 1 in bit_runs.fullIdList
    assert 2 in bit_runs.fullIdList

@patch('runUtils.BIT_Runs.plotter')
@patch('runUtils.BIT_Runs.csvBuilder')
@patch('os.path.isdir')
@patch('os.mkdir')
def test_exportRuns(mock_mkdir, mock_isdir, mock_csvBuilder, mock_plotter, bit_runs):
    mock_isdir.return_value = False
    mock_plotter.return_value = (MagicMock(), 'TestPlot')
    
    bit_runs.exportRuns([1])
    mock_plotter.assert_called_once()
    mock_csvBuilder.assert_called_once()
    mock_mkdir.assert_called()

@patch('builtins.open', new_callable=MagicMock)
def test_csvBuilder(mock_open, bit_runs):
    run_id = 1
    run = bit_runs.runQuery(run_id)
    bit_runs.csvBuilder(run, '.', 'TestRun')
    expected_path = os.path.join('.', 'csvs', 'TestRun.csv')
    mock_open.assert_called_with(expected_path, 'w', newline='')

@patch('json.dump')
@patch('builtins.open', new_callable=MagicMock)
@patch('runUtils.BIT_Runs.dumpRun2Json')
def test_jsonBuilder(mock_dumpRun2Json, mock_open, mock_json_dump, bit_runs):
    mock_dumpRun2Json.return_value = {'deviceSN': 'D1', 'softwareVersion': 'V1'}
    result = bit_runs.jsonBuilder([1, 2])
    assert result is not None
    mock_json_dump.assert_called_once()

@patch('matplotlib.pyplot.figure')
@patch('matplotlib.pyplot.savefig')
def test_plotter(mock_savefig, mock_figure, bit_runs):
    run_id = 1
    run = bit_runs.runQuery(run_id)
    plt, title = bit_runs.plotter(run)
    assert plt is not None
    assert title is not None
    assert mock_figure.called  
    assert mock_figure.call_count > 0  
    assert hasattr(plt, 'gcf')  
    assert hasattr(plt, 'gca')  
    assert isinstance(title, str)
    assert '-' in title 

def test_getRun(bit_runs):
    run = bit_runs.getRun(1)
    assert run is not None
    assert len(run) == 3
    assert 'SampleId' in run[0]
    assert isinstance(run[1], list)
    assert 'Time' in run[2]

def test_dumpRun2Json(bit_runs):
    run_id = 1
    try:
        json_data = bit_runs.dumpRun2Json(run_id)
        print(f"JSON data for run {run_id}: {json_data}")
    except Exception as e:
        print(f"Exception occurred: {str(e)}")
        raise
    
    if json_data is not None:
        assert 'ruid' in json_data
        assert 'sampleId' in json_data
        assert 'barcode' in json_data
        assert 'assayName' in json_data
        assert 'overallResult' in json_data
    else:
        pytest.fail(f"dumpRun2Json returned None for run_id {run_id}")

def test_runQuery(bit_runs):
    run_id = 1
    result = bit_runs.runQuery(run_id)
    
    assert isinstance(result, list)
    assert len(result) == 3
    
    test_info, lysis_reads, detect_reads = result
    
    # 测试 testInfo
    assert isinstance(test_info, dict)
    assert 'SampleId' in test_info
    assert 'Barcode' in test_info
    assert 'CreatedDate' in test_info
    assert 'OverallResult' in test_info
    assert 'Assay.Name' in test_info
    assert 'Assay.Version' in test_info
    assert 'Comments' in test_info
    assert 'RunId' in test_info
    assert 'UserId' in test_info
    assert 'DeviceSN' in test_info
    assert 'SoftwareVersion' in test_info
    
    # 测试 lysisReads
    assert isinstance(lysis_reads, list)
    assert len(lysis_reads) == 2
    assert all(isinstance(item, np.ndarray) for item in lysis_reads)
    
    # 测试 detectReads
    assert isinstance(detect_reads, dict)
    assert 'Time' in detect_reads
    assert 'CartTemp' in detect_reads
    assert 'AdcTemp' in detect_reads
    assert 'Signals' in detect_reads
    assert 'Well' in detect_reads
    assert 'Target' in detect_reads
    assert 'ChResult' in detect_reads
    assert 'ChVolDiff' in detect_reads
    
    assert all(isinstance(detect_reads[key], np.ndarray) for key in ['Time', 'CartTemp', 'AdcTemp', 'Target', 'ChVolDiff'])
    assert isinstance(detect_reads['Signals'], list)
    assert len(detect_reads['Signals']) == 5
    assert all(isinstance(signal, np.ndarray) for signal in detect_reads['Signals'])
