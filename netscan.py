# for command line arguments and executing
import struct
import sys
# for networking interface and ip operations
import socket
# for ip network calculations
import ipaddress
# for parallel thread execution
import concurrent.futures
# for detecting Operating system
import platform
# for running os commands
import subprocess
# for regular expressions
import re
# for possible future os operations
import os

# ========================================================================================

def print_app_name():
    print ("""
 __    __              __                                            
/  \\  /  |            /  |                                           
$$  \\ $$ |  ______   _$$ |_    _______   _______   ______   _______  
$$$  \\$$ | /      \\ / $$   |  /       | /       | /      \\ /       \\ 
$$$$  $$ |/$$$$$$  |$$$$$$/  /$$$$$$$/ /$$$$$$$/  $$$$$$  |$$$$$$$  |
$$ $$ $$ |$$    $$ |  $$ | __$$      \\ $$ |       /    $$ |$$ |  $$ |
$$ |$$$$ |$$$$$$$$/   $$ |/  |$$$$$$  |$$ \\_____ /$$$$$$$ |$$ |  $$ |
$$ | $$$ |$$       |  $$  $$//     $$/ $$       |$$    $$ |$$ |  $$ |
$$/   $$/  $$$$$$$/    $$$$/ $$$$$$$/   $$$$$$$/  $$$$$$$/ $$/   $$/ 
                                                                     
Welcome to NetScan, a simple network scanner brought to you by Vatsaul
for business inquires contact by email : vatsaul.desai8@gmail.com                                                                     
                                                                     
           """)

# ========================================================================================

# ========================================================================================

def get_local_ip_and_mask():
    """
    Detects the local IP address and subnet mask from the system.
    Works for both Windows and Unix-like systems.
    """

    system = platform.system().lower()  # Detect the os type
    if system == "windows":
        # Use ipconfig command to get network information
        output = subprocess.check_output("ipconfig", shell=True, universal_newlines=True)
        # Regular expression to find IPv4 address and subnet mask
        ip_pattern = re.compile(r"IPv4 Address[.\s]*:\s*([\d\.]+)")
        mask_pattern = re.compile(r"Subnet Mask[.\s]*:\s*([\d\.]+)")

        ip_match = ip_pattern.search(output)
        mask_match = mask_pattern.search(output)

        if ip_match and mask_match:
            return ip_match.group(1), mask_match.group(1)
    else:
        # For linux/macOS, use ifconfig and parse output
        output = subprocess.check_output("ifconfig", shell=True, universal_newlines=True)
        ip_match = re.search(r"inet ([\d.]+).*?netmask (0x[\da-f]+|[\d.]+)", output)
        if ip_match:
            ip = ip_match.group(1)
            mask = ip_match.group(2)
            # Convert hex mask to decimal if needed
            if mask.startswith("0x"):
                mask = socket.inet_ntoa(struct.pack('!I', int(mask, 16)))
            return ip, mask
    # Fall back : Try to infer IP, assume /24 mask
    s= socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        mask = '255.255.255.0'  # Default /24 mask
        return ip, mask
    except Exception:
        ip = '127.0.0.1'
    finally:    
        s.close()
    return ip, '255.255.255.0'  # Default to localhost and /24 mask if all else fails   

# ========================================================================================


# ========================================================================================
def mask_to_cidr(mask):
    """
    Converts a dotted-decimal subnet mask in dotted decimal format to CIDR notation.
    Example: '255.255.255.0' -> 24
    """
    return sum(bin(int(x)).count('1') for x in mask.split('.'))
# ========================================================================================


# ========================================================================================
def parse_network(arg=None):
    """
    Parses the network argument and returns an ipaddress.ip_network object.
    Handles no arguement (auto-detect), /24. /16. etc.
    """
    if not arg:
        # Auto-detect local network
        ip, mask = get_local_ip_and_mask()                          # Get local IP and mask
        cidr = mask_to_cidr(mask)                                   # Convert mask to CIDR
        return ipaddress.ip_network(f"{ip}/{cidr}", strict=False)   # Create network object
    if'/' in arg:                                                   
        return ipaddress.ip_network(arg, strict=False)              # User provided CIDR
    elif re.match(r'^\d+\.\d+\.\d+$', arg):
        return ipaddress.ip_network(arg + '.0/24', strict=False)    # e.g., 192.168.1 -> 192.168.1.0/24
    elif re.match(r'^\d+\.\d+\.\d+\.\d+$', arg):
        return ipaddress.ip_network(arg + '/24', strict=False)              # e.g., 192.168.1.5 -> 192.168.1.5/24
    else:
        raise ValueError("Invalid network format.")                 # Invalid input
# ========================================================================================

# ========================================================================================
def ping(ip):
    """
    Pings a single IP address.
    Returns the IP if online ( responds to ping), otherwise None.
    """
    ip = str(ip)                                        #Ensure IP is string
    system = platform.system().lower()                  # Detect the os type
    if system == "windows":
        cmd = ["ping", "-n", "1", "-w", "1000", ip]  # Windows ping with 1 echo request and 1 second timeout
    else:
        cmd = ["ping", "-c", "1", "-W", "1", ip]  # Linux/macOS ping with 1 echo request and 1 second timeout
    try:
        result = subprocess.run(cmd, stdout=subprocess.PIPE,stderr=subprocess.PIPE, text=True, timeout=2)
        if re.search(r"TTL=\d+", result.stdout, re.IGNORECASE):  # Check for TTL in output to confirm host is alive
            return ip
    except subprocess.TimeoutExpired:
        return None                                              # Timed out, host is offline
    except Exception:
        return None                                              # Other error, treat as offline

# ========================================================================================

# ========================================================================================
def scan_network(network):
    """
    Scans all hosts in the given network in parallel.
    Returns a list of online hosts.
    """
    print(f"Scanning network: {network} ...")                                    # Inform user about the network being scanned
    active_hosts = []   
    try:                                                                         # List to store online hosts  
        with concurrent.futures.ThreadPoolExecutor(max_workers=100) as executor: # Use 100 threads for parallel scanning
            futures = {executor.submit(ping, ip): ip for ip in network.hosts()}  # Submit ping tasks
            for future in concurrent.futures.as_completed(futures):              # As each finishes
                ip = futures[future]                                             # Get the corresponding IP for this future
                try:
                    result = future.result()
                    if result:
                        active_hosts.append(result)                              # If ping was successful, add to active hosts
                except Exception:
                    continue                                                     # Ignore exceptions, treat as offline
    except KeyboardInterrupt:
        print("\nScan interrupted by user. Returning results found so far.")    # Handle user interrupt
    return active_hosts


# ========================================================================================
def show_help():
    """Prints usage and help information
    """
    print(
        "Usage: netscan.py [network]\n"
        "Scan a network for online devices. \n\n"
        "   -h, --help    Show this help message\n"
        "Examples:\n"
        "   netscan.py                  # Scan current local network\n"
        "   netscan.py 192.168.1.0      # Scan 192.168.1.0/24\n"
        "   netscan.py 192.168.1        # Scan 192.168.1.0/24\n"
        "   netscan.py 192.168.1.0/24   # Scan 192.168.1.0/24\n"
    )
# ========================================================================================
# MAIN
# ========================================================================================
def main():
    """
    Main function: parse arguments, run scans, prints results.
    """
    args = sys.argv[1:]                                                                  # Get command line arguments
    if not args:
        try:
            network = parse_network()  # Auto-detect local network
        except Exception as e:
            print(f"Error occurred while detecting local network: {e}")                  # No arg: auto-detect local network
            show_help()
            return
    elif args[0] in ("-h", "--help"):                                                    # Show help if -h or --help
        show_help()
        return
    elif len(args) == 1:
        try:
            network = parse_network(args[0])                                             # Parse user-provided network
        except Exception as e:
            print(f"Error occurred while parsing network: {e}")                          # Handle parsing errors
            show_help()
            return
    else:
        show_help()                                                                       # Too many arguments, show help
        return
    try:
        active_hosts = scan_network(network)                                              # Scan the network
        print(f"\nFound {len(active_hosts)} online hosts:")                               # Print the header
        for host in sorted(active_hosts, key=lambda ip: tuple(map(int, ip.split('.')))):
            print(f"  {host}")                                                            # Print each active host, sorted by IP address
    except KeyboardInterrupt:
        print(f"Scan interrupted by user.")                                               # Handle user interrupt gracefully

if __name__=="__main__":
    print_app_name()
    main()  