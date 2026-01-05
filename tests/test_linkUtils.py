import pytest
import json
import os
from unittest.mock import patch, MagicMock
from io import StringIO
from pathlib import Path

import paramiko
import pandas as pd
import sqlalchemy

from linkUtils import (SshClient, MySFTPClient, copyDir2Remote, downloadDirFromRemote,
                       downloadFileFromRemote, userLogin, downloadDB, sql2Dataframes,
                       createJson, uploadRuns, fatchRuns, extractJsonSubset)

@pytest.fixture
def mock_ssh_client():
    with patch('paramiko.SSHClient') as mock_ssh:
        yield mock_ssh.return_value

@pytest.fixture
def mock_sftp_client():
    with patch('linkUtils.MySFTPClient') as mock_sftp:
        yield mock_sftp.return_value

def test_ssh_client_init(mock_ssh_client):
    client = SshClient('localhost', 22, 'user', 'pass')
    mock_ssh_client.connect.assert_called_once_with('localhost', 22, username='user', password='pass', pkey=None, timeout=4)

def test_ssh_client_execute(mock_ssh_client):
    client = SshClient('localhost', 22, 'user', 'pass')
    mock_ssh_client.exec_command.return_value = (MagicMock(), MagicMock(), MagicMock())
    result = client.execute('ls')
    mock_ssh_client.exec_command.assert_called_once_with('ls')
    assert 'out' in result
    assert 'err' in result
    assert 'retval' in result

@pytest.mark.parametrize("sudo,expected_command", [
    (False, "ls"),
    (True, "sudo -S -p '' ls"),
])
def test_ssh_client_execute_sudo(mock_ssh_client, sudo, expected_command):
    client = SshClient('localhost', 22, 'user', 'pass')
    mock_ssh_client.exec_command.return_value = (MagicMock(), MagicMock(), MagicMock())
    client.execute('ls', sudo=sudo)
    mock_ssh_client.exec_command.assert_called_once_with(expected_command)

@patch('requests.post')
def test_user_login(mock_post):
    mock_response = MagicMock()
    mock_response.status_code = 202
    mock_response.json.return_value = {'idToken': 'token', 'uuid': 'uuid', 'username': 'user'}
    mock_post.return_value = mock_response

    session, uuid, username = userLogin('test@example.com', 'password')
    assert session == 'token'
    assert uuid == 'uuid'
    assert username == 'user'

@patch('linkUtils.SshClient')
@patch('linkUtils.MySFTPClient')
def test_download_db(mock_sftp, mock_ssh):
    mock_ssh_instance = MagicMock()
    mock_ssh.return_value = mock_ssh_instance
    mock_ssh_instance.client.exec_command.return_value = (None, MagicMock(channel=MagicMock(recv_exit_status=MagicMock(return_value=0))), None)

    downloadDB()

    mock_ssh.assert_called_once_with('169.254.21.151', 22, 'torizon', 'torizon1')
    mock_sftp.from_transport.assert_called_once()
    mock_sftp.from_transport.return_value.get.assert_called_once()

@patch('sqlalchemy.create_engine')
@patch('pandas.read_sql_table')
def test_sql2dataframes(mock_read_sql, mock_create_engine):
    mock_engine = MagicMock()
    mock_create_engine.return_value = mock_engine
    mock_read_sql.return_value = pd.DataFrame()

    result = sql2Dataframes('test.db')

    assert isinstance(result, dict)
    assert len(result) == 5  # Number of tables
    mock_create_engine.assert_called_once_with("sqlite:///test.db", execution_options={"sqlite_raw_colnames": True})

@patch('linkUtils.sql2Dataframes')
@patch('linkUtils.BIT_Runs')
def test_create_json(mock_bit_runs, mock_sql2dataframes):
    mock_sql2dataframes.return_value = {'Runs': pd.DataFrame()}
    mock_bit_runs_instance = MagicMock()
    mock_bit_runs.return_value = mock_bit_runs_instance
    mock_bit_runs_instance.jsonBuilder.return_value = 'test.json'

    json_path, bit_runs_obj = createJson('test.db')

    assert json_path == 'test.json'
    assert bit_runs_obj == mock_bit_runs_instance

# @patch('requests.post')
# def test_upload_runs(mock_post):
#     mock_response = MagicMock()
#     mock_response.json.return_value = {'success': True}
#     mock_post.return_value = mock_response

#     # 修改这里
#     mock_file = MagicMock()
#     mock_file.read.return_value = '{"key": "value"}'  # 模拟文件内容
    
#     with patch('builtins.open', return_value=mock_file):
#         result = uploadRuns('token', 'uuid', 'test.json')

#     assert result == {'success': True}

@patch('requests.get')
def test_fatch_runs(mock_get):
    mock_response = MagicMock()
    mock_response.json.return_value = {'runs': []}
    mock_get.return_value = mock_response

    result = fatchRuns('token', 'uuid')

    assert result == {'runs': []}

def test_extract_json_subset(tmp_path):
    input_data = [
        {'ruid': 1, 'data': 'test1'},
        {'ruid': 2, 'data': 'test2'},
        {'ruid': 3, 'data': 'test3'},
    ]
    input_file = tmp_path / "input.json"
    output_file = tmp_path / "output.json"

    with open(input_file, 'w') as f:
        json.dump(input_data, f)

    extractJsonSubset(str(input_file), str(output_file), [1, 3])

    with open(output_file, 'r') as f:
        result = json.load(f)

    assert len(result) == 2
    assert result[0]['ruid'] == 1
    assert result[1]['ruid'] == 3

if __name__ == '__main__':
    pytest.main()