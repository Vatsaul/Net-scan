# NetScan

NetScan is a lightweight multithreaded network scanner built in Python that discovers active hosts in a subnet using ICMP ping requests.

---

## Features

- Auto-detects local subnet
- Supports custom CIDR ranges
- Multithreaded host scanning using ThreadPoolExecutor
- Cross-platform support (Windows/Linux/macOS)
- CLI-based interface
- Graceful interrupt handling
- IPv4 subnet parsing and CIDR support

---

## Project Structure

```text
NetScan/
│
├── netscan.py
├── README.md
├── requirements.txt
├── .gitignore
└── LICENSE
```

---

## Installation

Clone the repository:

```bash
git clone https://github.com/Vatsaul/Net-scan.git
cd NetScan
```

Run the scanner:

```bash
python netscan.py
```

---

## Usage

### Scan local network automatically

```bash
python netscan.py
```

### Scan a /24 subnet

```bash
python netscan.py 192.168.1
```

```bash
python netscan.py 192.168.1.0
```

```bash
python netscan.py 192.168.1.0/24
```

### Show help

```bash
python netscan.py --help
```

---

## Technical Concepts Used

- Python socket programming
- Multithreading with ThreadPoolExecutor
- IPv4 networking and subnetting
- CIDR calculations
- Regex parsing
- Cross-platform subprocess handling
- ICMP host discovery

---

## Example Output

```text

 __    __              __
/  \  /  |            /  |
$$  \ $$ |  ______   _$$ |_    _______   _______   ______   _______
$$$  \$$ | /      \ / $$   |  /       | /       | /      \ /       \
$$$$  $$ |/$$$$$$  |$$$$$$/  /$$$$$$$/ /$$$$$$$/  $$$$$$  |$$$$$$$  |
$$ $$ $$ |$$    $$ |  $$ | __$$      \ $$ |       /    $$ |$$ |  $$ |
$$ |$$$$ |$$$$$$$$/   $$ |/  |$$$$$$  |$$ \_____ /$$$$$$$ |$$ |  $$ |
$$ | $$$ |$$       |  $$  $$//     $$/ $$       |$$    $$ |$$ |  $$ |
$$/   $$/  $$$$$$$/    $$$$/ $$$$$$$/   $$$$$$$/  $$$$$$$/ $$/   $$/

Welcome to NetScan, a simple network scanner brought to you by Vatsaul
for business inquires contact by email : vatsaul.desai8@gmail.com                                                       


Scanning network: 192.168.1.0/24 ...

Found 3 online hosts:
  192.168.1.1
  192.168.1.5
  192.168.1.8
```

---

## Disclaimer

This tool is intended for educational purposes and authorized network scanning only.

---

## Author

Created by Vatsaul Desai
