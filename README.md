# BitLink

<p align="center">
  <img src="CXL-logo-55x55.png" alt="CXL Logo" width="80"/>
</p>

<p align="center">
  <strong>Desktop Management Tool for CXL DNA BIT Devices</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-0.4.0-blue.svg" alt="Version"/>
  <img src="https://img.shields.io/badge/python-3.8+-green.svg" alt="Python"/>
  <img src="https://img.shields.io/badge/platform-Windows-lightgrey.svg" alt="Platform"/>
  <img src="https://img.shields.io/badge/framework-PySide2-orange.svg" alt="Framework"/>
</p>

---

## Overview

**BitLink** is a comprehensive desktop application designed to streamline the management and operation of CXL DNA BIT molecular diagnostic devices. It provides a user-friendly interface for device connectivity, data management, software updates, and assay configuration.

## Features

### 🔗 Device Connectivity
- Automatic device detection via USB/Ethernet
- Secure SSH connection to Torizon-based devices
- Real-time connection status monitoring

### 📊 Data Management
- Download and export run data from devices
- Generate JSON exports for cloud backup
- Create CSV files with detailed run information
- Generate signal plots with customizable axis ranges
- Selective run export capabilities

### ☁️ Cloud Integration
- User authentication via BitHub API
- Upload run records to cloud storage
- Airtable integration for test logging

### 🔄 Device Maintenance
- Update BitOS software with automatic rollback support
- Upload assay templates and ADF (Assay Definition Files)
- Factory reset functionality
- Download device logs for troubleshooting

### 👨‍💻 Developer Mode
- Load external database files for analysis
- Extended export options
- Detailed log access

## Installation

### Prerequisites

- Python 3.8 or higher
- Windows 10/11

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-org/thylacine-bitLink.git
   cd thylacine-bitLink
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   
   Create a `.env` file in the project root:
   ```env
   AIRTABLE_BASE_KEY=your_airtable_base_key
   AIRTABLE_ACCESS_TOKEN=your_airtable_access_token
   ```

## Usage

### Running the Application

```bash
python bitLink.py
```

### Building Standalone Executables

The project includes build scripts to create standalone executables:

```bash
# Build BitLink GUI application
python build_bitLink.py

# Build ADF Generator CLI tool
python build_ADFgen.py

# Build XML Editor CLI tool
python build_xmlEdit.py
```

## Application Components

### BitLink (Main GUI Application)

The primary desktop application providing:
- Device connection management
- Run data export with signal visualization
- Cloud backup functionality
- BitOS update management
- Template/ADF file uploads

### ADFgen (CLI Tool)

A command-line utility for creating Assay Definition Files (ADF):

```bash
python ADFgen.py
```

Interactive prompts guide you through:
- General ADF properties (name, barcode, temperatures, timing)
- Target channel configuration
- Overall result rules definition

### xmlEdit (CLI Tool)

A command-line utility for editing ADF files on connected devices:

```bash
python xmlEdit.py
```

Features:
- Lists available ADF files on the device
- Downloads selected file for local editing
- Uploads modified file back to the device

## Project Structure

```
thylacine-bitLink/
├── bitLink.py           # Main GUI application
├── bitLink.ui           # Qt Designer UI file
├── bitLink_ui.py        # Generated UI Python module
├── bitLink_rc.py        # Qt resource file
├── bitLink.ico          # Application icon
│
├── ADFgen.py            # ADF generator CLI tool
├── xmlEdit.py           # XML editor CLI tool
│
├── linkUtils.py         # SSH/SFTP and API utilities
├── runUtils.py          # Run data processing and export
├── detectMethods.py     # Signal detection algorithms
├── airtableUtils.py     # Airtable integration
│
├── build_bitLink.py     # PyInstaller build script (GUI)
├── build_ADFgen.py      # PyInstaller build script (ADFgen)
├── build_xmlEdit.py     # PyInstaller build script (xmlEdit)
│
├── requirements.txt     # Python dependencies
├── deviceID_lookup.csv  # Device ID mapping table
│
├── DBs/                 # Sample database files
├── json/                # Exported JSON files
└── tests/               # Unit tests
    ├── test_linkUtils.py
    ├── test_runUtils.py
    └── test_jsons/
```

## Configuration

### Device Connection

Default device connection parameters:
- **Host**: `169.254.21.151`
- **Username**: `torizon`
- **Port**: `22` (SSH)

### API Endpoints

BitHub API base URL: `https://bithub-api-v7htgv2i4q-uc.a.run.app/`

## Data Export Formats

### JSON Export

Run records are exported in JSON format containing:
- Run unique identifier (RUID)
- Sample and barcode information
- Assay details and results
- Detection readings for all 5 channels
- Device and software version metadata

**Naming convention**: `{DeviceSN}_{SoftwareVersion}_{RunCount} run records.json`

### CSV Export

Detailed CSV files include:
- Test metadata (sample ID, barcode, assay info)
- Lysis temperature readings
- Detection readings per channel
- Channel results and voltage differences

### Signal Plots

PNG plots featuring:
- 5-channel signal visualization
- Configurable axis ranges
- Signal difference (Diffs) annotations
- Time to quantification (Tq) values
- Average rate calculations

## Testing

Run the test suite:

```bash
pytest tests/
```

## Dependencies

Key dependencies include:
- **PySide2** - Qt-based GUI framework
- **Paramiko** - SSH/SFTP connectivity
- **Pandas** - Data manipulation
- **Matplotlib** - Signal visualization
- **SQLAlchemy** - Database operations
- **Requests** - HTTP API communication
- **PyAirtable** - Airtable integration
- **PyInstaller** - Executable packaging

See `requirements.txt` for the complete list.

## Version History

| Version | Description |
|---------|-------------|
| 0.4.0   | Current release with cloud integration |
| 0.3.x   | Added developer mode and log export |
| 0.2.x   | BitOS update functionality |
| 0.1.x   | Initial release |

