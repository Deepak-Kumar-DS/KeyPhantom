# 👻 KeyPhantom

### Forgotten Doesn't Mean Lost.

KeyPhantom is a local-first password analysis and authorized file recovery application built with Python.

It provides a desktop workspace for password strength analysis, hash format identification, wordlist management, ZIP archive recovery, and system monitoring.

---

## Features

### 1. Overview Dashboard
- Application overview
- Module information
- System status

### 2. ZIP File Recovery
- Local ZIP archive analysis
- Wordlist-based password recovery
- Live recovery progress
- Attempts counter
- Current candidate display
- Recovery cancellation

**Note:** ZIP recovery supports traditional ZipCrypto archives. AES-encrypted ZIP archives are not supported by the current recovery engine.

### 3. Hash Analysis
- Hash format inspection
- Likely algorithm identification
- Hash structure analysis

### 4. Password Analyzer
- Password strength evaluation
- Security suggestions
- Password analysis details

### 5. Wordlist Manager
- Load local wordlists
- Remove duplicate entries
- View wordlist statistics
- Export wordlists
- Clear loaded wordlists

### 6. Task Manager
- CPU monitoring
- Memory monitoring
- Disk usage monitoring
- Running process information

### 7. Hardware Information
- CPU information
- GPU information
- RAM information
- System hardware details

### 8. Plugin Center
- Plugin management interface
- Extension architecture placeholder

### 9. Settings
- Application information
- Version information
- Security information

---

## Technology Stack

- Python
- PySide6
- psutil
- ZIP File Processing
- Object-Oriented Programming
- Pytest

---

## Project Structure

```text
KeyPhantom/
│
├── main.py
├── config.py
├── requirements.txt
│
├── ai/
├── core/
├── database/
├── engines/
│   ├── hash_analyzer.py
│   └── wordlist_manager.py
│
├── hardware/
│   ├── hardware_info.py
│   └── system_monitor.py
│
├── interface/
│   ├── gui/
│   └── cli/
│
├── plugins/
├── recovery/
│   └── zip_recovery.py
│
├── security/
│   └── password_analyzer.py
│
├── tests/
├── test_data/
├── wordlists/
├── results/
└── docs/
```

---

## Installation

### Requirements

- Windows, Linux, or macOS
- Python 3.12 recommended
- pip package manager

### Step 1: Clone Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### Step 2: Open Project Folder

```bash
cd KeyPhantom
```

### Step 3: Create Virtual Environment

```bash
python -m venv .venv
```

### Step 4: Activate Virtual Environment

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Running KeyPhantom

Run the following command from the project root directory:

```bash
python main.py
```

---

## Running Tests

To run the complete test suite:

```bash
python -m pytest -v
```

To run tests with a short summary:

```bash
python -m pytest -q
```

---

## ZIP Recovery Usage

1. Launch KeyPhantom.
2. Open the File Recovery section.
3. Select an encrypted ZIP archive.
4. Select a local password wordlist.
5. Click Start Recovery.
6. Monitor the live progress.
7. Cancel the operation if necessary.

The recovery engine checks candidate passwords from the supplied wordlist.

Recovery success depends on the archive encryption format and whether the correct password is present in the wordlist.

---

## Security and Privacy

KeyPhantom is designed for local password analysis and authorized file recovery.

- Use recovery features only on files you own or are authorized to access.
- Password analysis is performed locally.
- Do not use the application to attack third-party accounts or systems.
- Strong encryption cannot necessarily be recovered without the correct password or sufficient recovery material.

---

## Current Development Status

KeyPhantom is under active development.

Some sections, including the Plugin Center, are currently interface placeholders. Additional functionality may be introduced in future releases.

---

## Developer

**Deepak Kumar Sharma**

Project: KeyPhantom

Tagline: Forgotten Doesn't Mean Lost.

---

## License

Choose and add an appropriate open-source license before distributing this project publicly.
## KeyPhantom � Security Toolkit

KeyPhantom is a local-first Python security toolkit designed for password analysis, hash identification, wordlist management, and authorized ZIP archive recovery.

### Core Capabilities
- Password strength and security analysis
- Hash identification and analysis
- Authorized ZIP file password recovery
- Wordlist management
- Task and hardware monitoring
- Extensible plugin architecture
- Local-first operation

### Security Scope
KeyPhantom is intended for educational, defensive, and authorized security testing. File recovery should only be performed on files you own or have permission to access.
