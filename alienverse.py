#!/usr/bin/env python3
"""
ALIEN - Advanced Linux Integrated Exploitation Network
Kali Linux Exclusive Security Toolkit v3.0
"""

import os
import sys
import time
import json
import signal
import socket
import struct
import random
import threading
import subprocess
import ipaddress
import configparser
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
import argparse

# ============================================
# ENSURE KALI LINUX
# ============================================

def enforce_kali_linux():
    """Ensure we're running on Kali Linux"""
    try:
        with open('/etc/os-release', 'r') as f:
            os_info = f.read()
        
        if 'kali' not in os_info.lower() and 'kali' not in socket.gethostname().lower():
            print(f"\n{'═'*60}")
            print("⚠️  WARNING: This tool is designed EXCLUSIVELY for Kali Linux")
            print("   Some features may not work on other distributions")
            print(f"{'═'*60}")
            
            response = input("\nContinue anyway? (yes/NO): ").strip().lower()
            if response != 'yes':
                print("Exiting...")
                sys.exit(1)
    except:
        pass

# ============================================
# CHECK AND INSTALL DEPENDENCIES
# ============================================

def check_and_install_dependencies():
    """Check and install required dependencies"""
    required_packages = [
        'python3-colorama',
        'python3-netifaces',
        'python3-requests',
        'python3-scapy',
        'python3-rich'
    ]
    
    required_tools = [
        'nmap',
        'tcpdump',
        'aircrack-ng',
        'wireshark',
        'netdiscover',
        'nikto',
        'hydra',
        'sqlmap',
        'metasploit-framework',
        'john',
        'hashcat',
        'gobuster',
        'dirb',
        'whatweb',
        'wfuzz'
    ]
    
    print("[*] Checking dependencies...")
    
    missing_packages = []
    for pkg in required_packages:
        try:
            subprocess.run(['dpkg', '-l', pkg], check=True, 
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except:
            missing_packages.append(pkg)
    
    missing_tools = []
    for tool in required_tools:
        result = subprocess.run(['which', tool], 
                              capture_output=True, text=True)
        if result.returncode != 0:
            missing_tools.append(tool)
    
    if missing_packages or missing_tools:
        print(f"[!] Missing {len(missing_packages)} packages and {len(missing_tools)} tools")
        
        if os.geteuid() == 0:  # Running as root
            install = input("[?] Install missing dependencies? (yes/NO): ").strip().lower()
            if install == 'yes':
                if missing_packages:
                    print("[*] Installing Python packages...")
                    subprocess.run(['apt', 'install', '-y'] + missing_packages)
                
                if missing_tools:
                    print("[*] Installing security tools...")
                    subprocess.run(['apt', 'install', '-y'] + missing_tools)
        else:
            print("[!] Run with sudo to install missing dependencies")
            print(f"    sudo apt install {' '.join(missing_packages + missing_tools)}")
    
    return True

# ============================================
# COLOR AND UI SETUP
# ============================================

try:
    from colorama import init, Fore, Back, Style
    init(autoreset=True)
    
    # Custom color scheme
    class Colors:
        RED = Fore.RED
        GREEN = Fore.GREEN
        YELLOW = Fore.YELLOW
        BLUE = Fore.BLUE
        MAGENTA = Fore.MAGENTA
        CYAN = Fore.CYAN
        WHITE = Fore.WHITE
        
        # Bright colors
        BRIGHT_RED = Style.BRIGHT + Fore.RED
        BRIGHT_GREEN = Style.BRIGHT + Fore.GREEN
        BRIGHT_YELLOW = Style.BRIGHT + Fore.YELLOW
        BRIGHT_BLUE = Style.BRIGHT + Fore.BLUE
        BRIGHT_MAGENTA = Style.BRIGHT + Fore.MAGENTA
        BRIGHT_CYAN = Style.BRIGHT + Fore.CYAN
        
        # Backgrounds
        BG_RED = Back.RED
        BG_GREEN = Back.GREEN
        BG_YELLOW = Back.YELLOW
        
        # Styles
        BOLD = Style.BRIGHT
        DIM = Style.DIM
        RESET = Style.RESET_ALL
        
except ImportError:
    # Fallback if colorama not installed
    class Colors:
        RED = GREEN = YELLOW = BLUE = MAGENTA = CYAN = WHITE = ''
        BRIGHT_RED = BRIGHT_GREEN = BRIGHT_YELLOW = BRIGHT_BLUE = ''
        BRIGHT_MAGENTA = BRIGHT_CYAN = BG_RED = BG_GREEN = BG_YELLOW = ''
        BOLD = DIM = RESET = ''

# ============================================
# ASCII ART AND BANNER
# ============================================

ALIEN_BANNER = f"""
{Colors.BRIGHT_CYAN}
    ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
    ██╗    ██╗ █████╗ ██╗  ██╗███████╗███╗   ██╗███████╗
    ██║    ██║██╔══██╗██║ ██╔╝██╔════╝████╗  ██║██╔════╝
    ██║ █╗ ██║███████║█████╔╝ █████╗  ██╔██╗ ██║███████╗
    ██║███╗██║██╔══██║██╔═██╗ ██╔══╝  ██║╚██╗██║╚════██║
    ╚███╔███╔╝██║  ██║██║  ██╗███████╗██║ ╚████║███████║
     ╚══╝╚══╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═══╝╚══════╝
{Colors.RESET}{Colors.BRIGHT_GREEN}
    Advanced Linux Integrated Exploitation Network
    Kali Linux Exclusive Security Toolkit v3.0
{Colors.RESET}{Colors.BRIGHT_RED}
    ════════════════════════════════════════════════
    ⚠️  FOR EDUCATIONAL & AUTHORIZED TESTING ONLY ⚠️
    ════════════════════════════════════════════════
{Colors.RESET}
"""

# ============================================
# MAIN ALIEN TOOL CLASS
# ============================================

class AlienTool:
    def __init__(self):
        self.running = True
        self.config = self.load_config()
        self.results_dir = Path("results")
        self.logs_dir = Path("logs")
        self.modules_dir = Path("modules")
        
        # Create directories
        self.results_dir.mkdir(exist_ok=True)
        self.logs_dir.mkdir(exist_ok=True)
        self.modules_dir.mkdir(exist_ok=True)
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
        
        # Check root
        self.is_root = os.geteuid() == 0
    
    def load_config(self):
        """Load configuration"""
        config = configparser.ConfigParser()
        config['DEFAULT'] = {
            'scan_timeout': '5',
            'max_threads': '10',
            'default_ports': '21-23,25,53,80,110,111,135,139,143,443,445,993,995,1723,3306,3389,5900,8080',
            'nmap_timing': '-T4',
            'wireless_interface': 'wlan0',
            'output_format': 'json'
        }
        return config
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        print(f"\n{Colors.YELLOW}[!] Shutting down ALIEN Tool...{Colors.RESET}")
        self.running = False
        sys.exit(0)
    
    def clear_screen(self):
        """Clear terminal screen"""
        os.system('clear')
    
    def print_banner(self):
        """Print the ALIEN banner"""
        self.clear_screen()
        print(ALIEN_BANNER)
    
    def legal_disclaimer(self):
        """Display legal disclaimer"""
        self.print_banner()
        
        disclaimer = f"""
{Colors.BRIGHT_RED}╔{'═'*78}╗
║{'IMPORTANT LEGAL DISCLAIMER'.center(78)}║
╠{'═'*78}╣
║{Colors.BRIGHT_YELLOW}THIS TOOL IS FOR EDUCATIONAL PURPOSES ONLY{Colors.BRIGHT_RED}                    ║
║                                                                              ║
║ By using this tool, you AGREE that:                                         ║
║ 1. You will ONLY test networks you OWN or have EXPLICIT WRITTEN PERMISSION  ║
║ 2. Unauthorized access is ILLEGAL and punishable by law                     ║
║ 3. You take FULL RESPONSIBILITY for your actions                            ║
║ 4. The authors are NOT RESPONSIBLE for misuse                               ║
║                                                                              ║
║ Type 'I AGREE' to continue:                                                 ║
╚{'═'*78}╝{Colors.RESET}
        """
        
        print(disclaimer)
        
        try:
            response = input(f"{Colors.CYAN}>>> {Colors.RESET}")
            if response.upper() != "I AGREE":
                print(f"{Colors.RED}[!] Access denied. You must agree to continue.{Colors.RESET}")
                sys.exit(1)
        except KeyboardInterrupt:
            print(f"\n{Colors.YELLOW}[*] Exiting...{Colors.RESET}")
            sys.exit(0)
        
        # Network ownership confirmation
        print(f"\n{Colors.YELLOW}[?] Are you testing your OWN network? (yes/no): {Colors.RESET}", end='')
        try:
            confirm = input().strip().lower()
            if confirm != 'yes':
                print(f"{Colors.RED}[!] You must own the network or have explicit permission.{Colors.RESET}")
                sys.exit(1)
        except KeyboardInterrupt:
            print(f"\n{Colors.YELLOW}[*] Exiting...{Colors.RESET}")
            sys.exit(0)
        
        print(f"\n{Colors.GREEN}[✓] Legal agreement accepted.{Colors.RESET}")
        time.sleep(1)
    
    def check_root_warning(self):
        """Check and warn if not running as root"""
        if not self.is_root:
            print(f"\n{Colors.YELLOW}[!] Warning: Running without root privileges{Colors.RESET}")
            print(f"{Colors.YELLOW}[*] Some features will be limited:{Colors.RESET}")
            print(f"    - Packet injection")
            print(f"    - Raw socket operations")
            print(f"    - Wireless monitoring")
            print(f"    - Port scanning below 1024")
            print(f"\n{Colors.CYAN}[*] Run with 'sudo' for full functionality{Colors.RESET}")
            time.sleep(2)
    
    def run_command(self, cmd: str, capture: bool = True) -> Tuple[int, str, str]:
        """Run a shell command safely"""
        try:
            if capture:
                result = subprocess.run(cmd, shell=True, capture_output=True, 
                                      text=True, timeout=60)
                return result.returncode, result.stdout, result.stderr
            else:
                result = subprocess.run(cmd, shell=True)
                return result.returncode, "", ""
        except subprocess.TimeoutExpired:
            return -1, "", "Command timed out"
        except Exception as e:
            return -2, "", str(e)
    
    def main_menu(self):
        """Display main menu"""
        while self.running:
            self.print_banner()
            
            # System status
            status_color = Colors.GREEN if self.is_root else Colors.YELLOW
            status_text = "ROOT" if self.is_root else "USER"
            
            print(f"{Colors.CYAN}Status: {status_color}{status_text}{Colors.RESET}")
            print(f"{Colors.CYAN}Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{Colors.RESET}")
            print(f"{Colors.CYAN}{'─'*60}{Colors.RESET}")
            
            # Menu options
            menu_items = [
                ("1", "Network Discovery & Enumeration"),
                ("2", "Wireless Security Analysis"),
                ("3", "Packet Capture & Analysis"),
                ("4", "Vulnerability Assessment"),
                ("5", "Web Application Testing"),
                ("6", "Password Security Auditing"),
                ("7", "Social Engineering Toolkit"),
                ("8", "Digital Forensics"),
                ("9", "System Information & Utilities"),
                ("0", "Exit")
            ]
            
            for num, desc in menu_items:
                print(f"{Colors.GREEN}{num}.{Colors.RESET} {desc}")
            
            print(f"{Colors.CYAN}{'─'*60}{Colors.RESET}")
            
            try:
                choice = input(f"\n{Colors.BRIGHT_CYAN}[ALIEN] {Colors.RESET}").strip()
                
                if choice == "1":
                    self.network_discovery()
                elif choice == "2":
                    self.wireless_security()
                elif choice == "3":
                    self.packet_analysis()
                elif choice == "4":
                    self.vulnerability_assessment()
                elif choice == "5":
                    self.web_testing()
                elif choice == "6":
                    self.password_audit()
                elif choice == "7":
                    self.social_engineering()
                elif choice == "8":
                    self.digital_forensics()
                elif choice == "9":
                    self.system_utilities()
                elif choice == "0":
                    print(f"\n{Colors.YELLOW}[*] Exiting ALIEN Tool...{Colors.RESET}")
                    self.running = False
                else:
                    print(f"{Colors.RED}[!] Invalid choice{Colors.RESET}")
                    time.sleep(1)
                    
            except KeyboardInterrupt:
                print(f"\n{Colors.YELLOW}[*] Returning to main menu...{Colors.RESET}")
                time.sleep(1)
            except Exception as e:
                print(f"{Colors.RED}[!] Error: {e}{Colors.RESET}")
                time.sleep(2)
    
    # ============================================
    # MODULE 1: NETWORK DISCOVERY
    # ============================================
    
    def network_discovery(self):
        """Network discovery module"""
        from modules.network_scanner import NetworkScanner
        
        scanner = NetworkScanner()
        
        while True:
            self.print_banner()
            print(f"{Colors.CYAN}NETWORK DISCOVERY & ENUMERATION{Colors.RESET}")
            print(f"{Colors.YELLOW}{'─'*60}{Colors.RESET}")
            
            options = [
                ("1", "Network Host Discovery (ARP/Nmap)"),
                ("2", "Port Scanning"),
                ("3", "Service Version Detection"),
                ("4", "OS Fingerprinting"),
                ("5", "Network Topology Discovery"),
                ("6", "Vulnerability Scan"),
                ("7", "Export Results"),
                ("0", "Back to Main Menu")
            ]
            
            for num, desc in options:
                print(f"{Colors.GREEN}{num}.{Colors.RESET} {desc}")
            
            print(f"{Colors.YELLOW}{'─'*60}{Colors.RESET}")
            
            try:
                choice = input(f"\n{Colors.BRIGHT_CYAN}[NETWORK] {Colors.RESET}").strip()
                
                if choice == "1":
                    self.run_network_discovery(scanner)
                elif choice == "2":
                    self.run_port_scanning(scanner)
                elif choice == "3":
                    self.run_service_detection(scanner)
                elif choice == "4":
                    self.run_os_fingerprinting(scanner)
                elif choice == "5":
                    self.run_topology_discovery(scanner)
                elif choice == "6":
                    self.run_vulnerability_scan(scanner)
                elif choice == "7":
                    self.export_network_results(scanner)
                elif choice == "0":
                    break
                else:
                    print(f"{Colors.RED}[!] Invalid choice{Colors.RESET}")
                    time.sleep(1)
                    
            except KeyboardInterrupt:
                print(f"\n{Colors.YELLOW}[*] Returning...{Colors.RESET}")
                break
            except Exception as e:
                print(f"{Colors.RED}[!] Error: {e}{Colors.RESET}")
                time.sleep(2)
    
    def run_network_discovery(self, scanner):
        """Run network host discovery"""
        print(f"\n{Colors.CYAN}[*] Network Host Discovery{Colors.RESET}")
        
        print(f"\n{Colors.YELLOW}[1]{Colors.RESET} Scan local network (ARP)")
        print(f"{Colors.YELLOW}[2]{Colors.RESET} Scan specific subnet")
        print(f"{Colors.YELLOW}[3]{Colors.RESET} Use netdiscover")
        print(f"{Colors.YELLOW}[4]{Colors.RESET} Use nmap ping scan")
        
        try:
            choice = input(f"\n{Colors.CYAN}[?] Select method: {Colors.RESET}").strip()
            
            if choice == "1":
                # Get local network
                import netifaces
                gateways = netifaces.gateways()
                default_gateway = gateways['default'][netifaces.AF_INET]
                gateway_ip = default_gateway[0]
                
                # Calculate subnet
                network = ipaddress.ip_network(f"{gateway_ip}/24", strict=False)
                print(f"[*] Scanning network: {network}")
                
                # Run ARP scan
                cmd = f"nmap -sn {network} --disable-arp-ping"
                print(f"[*] Running: {cmd}")
                
                code, stdout, stderr = self.run_command(cmd)
                if code == 0:
                    print(stdout)
                else:
                    print(f"{Colors.RED}[!] Error: {stderr}{Colors.RESET}")
                    
            elif choice == "2":
                subnet = input(f"{Colors.CYAN}[?] Enter subnet (e.g., 192.168.1.0/24): {Colors.RESET}").strip()
                cmd = f"nmap -sn {subnet}"
                print(f"[*] Running: {cmd}")
                
                code, stdout, stderr = self.run_command(cmd)
                if code == 0:
                    print(stdout)
                else:
                    print(f"{Colors.RED}[!] Error: {stderr}{Colors.RESET}")
                    
            elif choice == "3":
                if not self.is_root:
                    print(f"{Colors.RED}[!] netdiscover requires root privileges{Colors.RESET}")
                    return
                
                interface = input(f"{Colors.CYAN}[?] Enter interface (e.g., eth0): {Colors.RESET}").strip()
                cmd = f"netdiscover -i {interface} -r {input('Enter range: ').strip()}"
                print(f"[*] Running: {cmd}")
                
                # Run without capture for interactive output
                os.system(cmd)
                
            elif choice == "4":
                target = input(f"{Colors.CYAN}[?] Enter target/hosts: {Colors.RESET}").strip()
                cmd = f"nmap -sn {target}"
                print(f"[*] Running: {cmd}")
                
                code, stdout, stderr = self.run_command(cmd)
                if code == 0:
                    print(stdout)
                else:
                    print(f"{Colors.RED}[!] Error: {stderr}{Colors.RESET}")
                    
        except KeyboardInterrupt:
            print(f"\n{Colors.YELLOW}[*] Cancelled{Colors.RESET}")
        except Exception as e:
            print(f"{Colors.RED}[!] Error: {e}{Colors.RESET}")
        
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def run_port_scanning(self, scanner):
        """Run port scanning"""
        print(f"\n{Colors.CYAN}[*] Port Scanning{Colors.RESET}")
        
        target = input(f"{Colors.CYAN}[?] Enter target IP/hostname: {Colors.RESET}").strip()
        
        print(f"\n{Colors.YELLOW}[1]{Colors.RESET} Quick scan (top 1000 ports)")
        print(f"{Colors.YELLOW}[2]{Colors.RESET} Full port scan (1-65535)")
        print(f"{Colors.YELLOW}[3]{Colors.RESET} Specific ports")
        print(f"{Colors.YELLOW}[4]{Colors.RESET} UDP scan")
        print(f"{Colors.YELLOW}[5]{Colors.RESET} Stealth scan")
        
        try:
            choice = input(f"\n{Colors.CYAN}[?] Select scan type: {Colors.RESET}").strip()
            
            if choice == "1":
                cmd = f"nmap -T4 {target}"
            elif choice == "2":
                cmd = f"nmap -T4 -p- {target}"
            elif choice == "3":
                ports = input(f"{Colors.CYAN}[?] Enter ports (e.g., 22,80,443): {Colors.RESET}").strip()
                cmd = f"nmap -T4 -p {ports} {target}"
            elif choice == "4":
                cmd = f"nmap -T4 -sU {target}"
            elif choice == "5":
                cmd = f"nmap -T4 -sS {target}"
            else:
                print(f"{Colors.RED}[!] Invalid choice{Colors.RESET}")
                return
            
            print(f"\n{Colors.GREEN}[*] Running: {cmd}{Colors.RESET}")
            
            # Run with progress indicator
            import threading
            
            def spinner():
                chars = ['|', '/', '-', '\\']
                i = 0
                while not scan_complete[0]:
                    print(f"\r{Colors.YELLOW}[*] Scanning... {chars[i % 4]}{Colors.RESET}", end='')
                    i += 1
                    time.sleep(0.1)
            
            scan_complete = [False]
            spinner_thread = threading.Thread(target=spinner)
            spinner_thread.start()
            
            code, stdout, stderr = self.run_command(cmd)
            scan_complete[0] = True
            spinner_thread.join()
            
            print("\r" + " " * 50 + "\r", end='')  # Clear line
            
            if code == 0:
                print(f"\n{Colors.GREEN}[+] Scan completed:{Colors.RESET}")
                print(stdout)
                
                # Save results
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = self.results_dir / f"nmap_scan_{target}_{timestamp}.txt"
                with open(filename, 'w') as f:
                    f.write(stdout)
                print(f"{Colors.GREEN}[*] Results saved to: {filename}{Colors.RESET}")
            else:
                print(f"{Colors.RED}[!] Error: {stderr}{Colors.RESET}")
                
        except KeyboardInterrupt:
            print(f"\n{Colors.YELLOW}[*] Cancelled{Colors.RESET}")
        except Exception as e:
            print(f"{Colors.RED}[!] Error: {e}{Colors.RESET}")
        
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def run_service_detection(self, scanner):
        """Run service version detection"""
        print(f"\n{Colors.CYAN}[*] Service Version Detection{Colors.RESET}")
        
        target = input(f"{Colors.CYAN}[?] Enter target IP/hostname: {Colors.RESET}").strip()
        
        cmd = f"nmap -sV --version-intensity 9 {target}"
        print(f"\n{Colors.GREEN}[*] Running: {cmd}{Colors.RESET}")
        
        code, stdout, stderr = self.run_command(cmd)
        
        if code == 0:
            print(stdout)
        else:
            print(f"{Colors.RED}[!] Error: {stderr}{Colors.RESET}")
        
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def run_os_fingerprinting(self, scanner):
        """Run OS fingerprinting"""
        print(f"\n{Colors.CYAN}[*] OS Fingerprinting{Colors.RESET}")
        
        target = input(f"{Colors.CYAN}[?] Enter target IP/hostname: {Colors.RESET}").strip()
        
        cmd = f"nmap -O --osscan-guess {target}"
        print(f"\n{Colors.GREEN}[*] Running: {cmd}{Colors.RESET}")
        
        code, stdout, stderr = self.run_command(cmd)
        
        if code == 0:
            print(stdout)
        else:
            print(f"{Colors.RED}[!] Error: {stderr}{Colors.RESET}")
        
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def run_topology_discovery(self, scanner):
        """Run network topology discovery"""
        print(f"\n{Colors.CYAN}[*] Network Topology Discovery{Colors.RESET}")
        
        target = input(f"{Colors.CYAN}[?] Enter target IP/hostname: {Colors.RESET}").strip()
        
        cmd = f"nmap --traceroute {target}"
        print(f"\n{Colors.GREEN}[*] Running: {cmd}{Colors.RESET}")
        
        code, stdout, stderr = self.run_command(cmd)
        
        if code == 0:
            print(stdout)
        else:
            print(f"{Colors.RED}[!] Error: {stderr}{Colors.RESET}")
        
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def run_vulnerability_scan(self, scanner):
        """Run vulnerability scan"""
        print(f"\n{Colors.CYAN}[*] Vulnerability Scan{Colors.RESET}")
        
        target = input(f"{Colors.CYAN}[?] Enter target IP/hostname: {Colors.RESET}").strip()
        
        cmd = f"nmap --script vuln {target}"
        print(f"\n{Colors.GREEN}[*] Running: {cmd}{Colors.RESET}")
        print(f"{Colors.YELLOW}[*] This may take several minutes...{Colors.RESET}")
        
        code, stdout, stderr = self.run_command(cmd, capture=False)
        
        if code == 0:
            print(f"{Colors.GREEN}[+] Scan completed{Colors.RESET}")
        else:
            print(f"{Colors.RED}[!] Error{Colors.RESET}")
        
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def export_network_results(self, scanner):
        """Export network results"""
        print(f"\n{Colors.CYAN}[*] Exporting Results{Colors.RESET}")
        
        # Check for recent scan files
        scan_files = list(self.results_dir.glob("nmap_scan_*.txt"))
        
        if scan_files:
            print(f"{Colors.GREEN}[+] Found {len(scan_files)} scan files:{Colors.RESET}")
            for i, file in enumerate(scan_files[:10], 1):
                print(f"  {i}. {file.name}")
            
            try:
                choice = input(f"\n{Colors.CYAN}[?] Select file to export (0 to cancel): {Colors.RESET}").strip()
                
                if choice.isdigit():
                    idx = int(choice) - 1
                    if 0 <= idx < len(scan_files):
                        selected_file = scan_files[idx]
                        
                        print(f"\n{Colors.YELLOW}[1]{Colors.RESET} Export as JSON")
                        print(f"{Colors.YELLOW}[2]{Colors.RESET} Export as CSV")
                        print(f"{Colors.YELLOW}[3]{Colors.RESET} Export as HTML")
                        
                        export_choice = input(f"\n{Colors.CYAN}[?] Select format: {Colors.RESET}").strip()
                        
                        if export_choice == "1":
                            # Convert to JSON
                            with open(selected_file, 'r') as f:
                                content = f.read()
                            
                            json_file = selected_file.with_suffix('.json')
                            with open(json_file, 'w') as f:
                                json.dump({'scan_results': content}, f, indent=4)
                            
                            print(f"{Colors.GREEN}[+] Exported to: {json_file}{Colors.RESET}")
                            
                        elif export_choice == "2":
                            # Simple CSV export
                            import csv
                            
                            csv_file = selected_file.with_suffix('.csv')
                            with open(csv_file, 'w', newline='') as f:
                                writer = csv.writer(f)
                                writer.writerow(['Scan Results'])
                                with open(selected_file, 'r') as scan_f:
                                    for line in scan_f:
                                        writer.writerow([line.strip()])
                            
                            print(f"{Colors.GREEN}[+] Exported to: {csv_file}{Colors.RESET}")
                            
                        elif export_choice == "3":
                            # HTML export
                            html_file = selected_file.with_suffix('.html')
                            
                            html_content = f"""
                            <!DOCTYPE html>
                            <html>
                            <head>
                                <title>ALIEN Scan Results - {selected_file.name}</title>
                                <style>
                                    body {{ font-family: Arial, sans-serif; margin: 20px; }}
                                    pre {{ background: #f4f4f4; padding: 10px; border-radius: 5px; }}
                                    .timestamp {{ color: #666; font-size: 0.9em; }}
                                </style>
                            </head>
                            <body>
                                <h1>ALIEN Scan Results</h1>
                                <p class="timestamp">Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                                <p>File: {selected_file.name}</p>
                                <pre>
                            """
                            
                            with open(selected_file, 'r') as f:
                                html_content += f.read()
                            
                            html_content += """
                                </pre>
                            </body>
                            </html>
                            """
                            
                            with open(html_file, 'w') as f:
                                f.write(html_content)
                            
                            print(f"{Colors.GREEN}[+] Exported to: {html_file}{Colors.RESET}")
                            
            except KeyboardInterrupt:
                print(f"\n{Colors.YELLOW}[*] Cancelled{Colors.RESET}")
        else:
            print(f"{Colors.YELLOW}[!] No scan files found{Colors.RESET}")
        
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    # ============================================
    # MODULE 2: WIRELESS SECURITY
    # ============================================
    
    def wireless_security(self):
        """Wireless security module"""
        if not self.is_root:
            print(f"\n{Colors.RED}[!] Wireless features require root privileges{Colors.RESET}")
            print(f"{Colors.YELLOW}[*] Run with: sudo python3 alien.py{Colors.RESET}")
            time.sleep(2)
            return
        
        while True:
            self.print_banner()
            print(f"{Colors.CYAN}WIRELESS SECURITY ANALYSIS{Colors.RESET}")
            print(f"{Colors.RED}{'═'*60}{Colors.RESET}")
            print(f"{Colors.RED}⚠️  REQUIRES WIRELESS ADAPTER WITH MONITOR MODE ⚠️{Colors.RESET}")
            print(f"{Colors.RED}{'═'*60}{Colors.RESET}")
            
            options = [
                ("1", "Wireless Interface Configuration"),
                ("2", "Scan for Access Points"),
                ("3", "Capture WPA Handshake"),
                ("4", "Deauthentication Attack (Educational)"),
                ("5", "WEP Cracking Demonstration"),
                ("6", "Wireless Security Assessment"),
                ("0", "Back to Main Menu")
            ]
            
            for num, desc in options:
                print(f"{Colors.GREEN}{num}.{Colors.RESET} {desc}")
            
            print(f"{Colors.YELLOW}{'─'*60}{Colors.RESET}")
            
            try:
                choice = input(f"\n{Colors.BRIGHT_CYAN}[WIRELESS] {Colors.RESET}").strip()
                
                if choice == "1":
                    self.wireless_interface_config()
                elif choice == "2":
                    self.scan_access_points()
                elif choice == "3":
                    self.capture_wpa_handshake()
                elif choice == "4":
                    self.deauth_attack_educational()
                elif choice == "5":
                    self.wep_cracking_demo()
                elif choice == "6":
                    self.wireless_security_assessment()
                elif choice == "0":
                    break
                else:
                    print(f"{Colors.RED}[!] Invalid choice{Colors.RESET}")
                    time.sleep(1)
                    
            except KeyboardInterrupt:
                print(f"\n{Colors.YELLOW}[*] Returning...{Colors.RESET}")
                break
            except Exception as e:
                print(f"{Colors.RED}[!] Error: {e}{Colors.RESET}")
                time.sleep(2)
    
    def wireless_interface_config(self):
        """Configure wireless interface"""
        print(f"\n{Colors.CYAN}[*] Wireless Interface Configuration{Colors.RESET}")
        
        # Get wireless interfaces
        cmd = "iwconfig 2>/dev/null | grep -v 'no wireless' | grep 'IEEE' | awk '{print $1}'"
        code, stdout, stderr = self.run_command(cmd)
        
        if not stdout.strip():
            print(f"{Colors.RED}[!] No wireless interfaces found{Colors.RESET}")
            input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
            return
        
        interfaces = stdout.strip().split('\n')
        print(f"\n{Colors.GREEN}[+] Found wireless interfaces:{Colors.RESET}")
        for i, iface in enumerate(interfaces, 1):
            print(f"  {i}. {iface}")
        
        try:
            choice = input(f"\n{Colors.CYAN}[?] Select interface (0 to cancel): {Colors.RESET}").strip()
            
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(interfaces):
                    iface = interfaces[idx]
                    
                    print(f"\n{Colors.YELLOW}[1]{Colors.RESET} Show interface status")
                    print(f"{Colors.YELLOW}[2]{Colors.RESET} Enable monitor mode")
                    print(f"{Colors.YELLOW}[3]{Colors.RESET} Disable monitor mode")
                    print(f"{Colors.YELLOW}[4]{Colors.RESET} Change MAC address")
                    
                    action = input(f"\n{Colors.CYAN}[?] Select action: {Colors.RESET}").strip()
                    
                    if action == "1":
                        cmd = f"iwconfig {iface}"
                        code, stdout, stderr = self.run_command(cmd)
                        print(stdout)
                        
                    elif action == "2":
                        print(f"{Colors.YELLOW}[*] Enabling monitor mode on {iface}...{Colors.RESET}")
                        
                        # Stop interfering processes
                        self.run_command("airmon-ng check kill")
                        
                        # Enable monitor mode
                        cmd = f"airmon-ng start {iface}"
                        code, stdout, stderr = self.run_command(cmd)
                        print(stdout)
                        
                        if code == 0:
                            # Find monitor interface
                            for line in stdout.split('\n'):
                                if 'monitor mode' in line.lower():
                                    parts = line.split()
                                    if len(parts) > 0:
                                        monitor_iface = parts[0]
                                        print(f"{Colors.GREEN}[+] Monitor interface: {monitor_iface}{Colors.RESET}")
                                        break
                    
                    elif action == "3":
                        print(f"{Colors.YELLOW}[*] Disabling monitor mode...{Colors.RESET}")
                        
                        cmd = f"airmon-ng stop {iface}"
                        code, stdout, stderr = self.run_command(cmd)
                        print(stdout)
                        
                    elif action == "4":
                        print(f"{Colors.YELLOW}[*] Changing MAC address of {iface}...{Colors.RESET}")
                        
                        # Bring interface down
                        self.run_command(f"ip link set {iface} down")
                        
                        # Change MAC
                        cmd = f"macchanger -r {iface}"
                        code, stdout, stderr = self.run_command(cmd)
                        print(stdout)
                        
                        # Bring interface up
                        self.run_command(f"ip link set {iface} up")
                        
        except KeyboardInterrupt:
            print(f"\n{Colors.YELLOW}[*] Cancelled{Colors.RESET}")
        except Exception as e:
            print(f"{Colors.RED}[!] Error: {e}{Colors.RESET}")
        
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def scan_access_points(self):
        """Scan for wireless access points"""
        print(f"\n{Colors.CYAN}[*] Scanning for Access Points{Colors.RESET}")
        
        # Check for monitor interface
        cmd = "iwconfig 2>/dev/null | grep 'Mode:Monitor' | awk '{print $1}'"
        code, stdout, stderr = self.run_command(cmd)
        
        if not stdout.strip():
            print(f"{Colors.RED}[!] No monitor interface found{Colors.RESET}")
            print(f"{Colors.YELLOW}[*] Enable monitor mode first{Colors.RESET}")
            input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
            return
        
        monitor_iface = stdout.strip().split('\n')[0]
        print(f"{Colors.GREEN}[+] Using monitor interface: {monitor_iface}{Colors.RESET}")
        
        # Create output file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = f"airodump_{timestamp}"
        
        print(f"\n{Colors.YELLOW}[*] Starting scan for 30 seconds...{Colors.RESET}")
        print(f"{Colors.YELLOW}[*] Press Ctrl+C to stop early{Colors.RESET}")
        
        try:
            # Run airodump-ng
            cmd = f"airodump-ng --write {output_file} --output-format csv {monitor_iface}"
            print(f"\n{Colors.GREEN}[*] Running: {cmd}{Colors.RESET}")
            
            # Run in background
            import threading
            
            def run_scan():
                os.system(cmd)
            
            scan_thread = threading.Thread(target=run_scan)
            scan_thread.daemon = True
            scan_thread.start()
            
            # Wait for 30 seconds
            for i in range(30, 0, -1):
                print(f"\r{Colors.YELLOW}[*] Time remaining: {i:2d} seconds{Colors.RESET}", end='')
                time.sleep(1)
            
            print(f"\r{Colors.GREEN}[*] Scan completed{' '*30}{Colors.RESET}")
            
            # Kill airodump-ng
            self.run_command("pkill airodump-ng")
            time.sleep(2)
            
            # Parse results
            csv_file = f"{output_file}-01.csv"
            if os.path.exists(csv_file):
                print(f"\n{Colors.GREEN}[+] Results saved to: {csv_file}{Colors.RESET}")
                
                # Parse and display APs
                self.parse_airodump_results(csv_file)
            else:
                print(f"{Colors.RED}[!] Results file not found{Colors.RESET}")
                
        except KeyboardInterrupt:
            print(f"\n{Colors.YELLOW}[*] Scan interrupted{Colors.RESET}")
            self.run_command("pkill airodump-ng")
        except Exception as e:
            print(f"{Colors.RED}[!] Error: {e}{Colors.RESET}")
        
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def parse_airodump_results(self, csv_file):
        """Parse airodump-ng CSV results"""
        try:
            import csv
            
            aps = []
            with open(csv_file, 'r', encoding='utf-8', errors='ignore') as f:
                reader = csv.reader(f)
                lines = list(reader)
            
            # Find AP section
            ap_start = None
            for i, line in enumerate(lines):
                if len(line) > 0 and 'BSSID' in line[0]:
                    ap_start = i + 1
                    break
            
            if ap_start:
                print(f"\n{Colors.CYAN}[*] Access Points Found:{Colors.RESET}")
                print(f"{Colors.YELLOW}{'─'*90}{Colors.RESET}")
                print(f"{'ESSID':<30} {'BSSID':<20} {'Channel':<8} {'Power':<8} {'Encryption':<15}")
                print(f"{Colors.YELLOW}{'─'*90}{Colors.RESET}")
                
                for line in lines[ap_start:]:
                    if len(line) >= 14:
                        # Check if we've reached the client section
                        if line[0].startswith('Station MAC'):
                            break
                        
                        bssid = line[0]
                        channel = line[3]
                        speed = line[4]
                        privacy = line[5]
                        cipher = line[6]
                        auth = line[7]
                        power = line[8]
                        essid = line[13] if len(line) > 13 else '(Hidden)'
                        
                        # Truncate long ESSIDs
                        if len(essid) > 28:
                            essid = essid[:25] + "..."
                        
                        print(f"{essid:<30} {bssid:<20} {channel:<8} {power:<8} {privacy:<15}")
                        
                        aps.append({
                            'essid': essid,
                            'bssid': bssid,
                            'channel': channel,
                            'power': power,
                            'encryption': privacy,
                            'cipher': cipher,
                            'auth': auth
                        })
                
                print(f"{Colors.YELLOW}{'─'*90}{Colors.RESET}")
                print(f"{Colors.GREEN}[+] Found {len(aps)} access points{Colors.RESET}")
                
                # Save to JSON
                json_file = csv_file.replace('.csv', '.json')
                with open(json_file, 'w') as f:
                    json.dump(aps, f, indent=4)
                print(f"{Colors.GREEN}[*] JSON export: {json_file}{Colors.RESET}")
                
        except Exception as e:
            print(f"{Colors.RED}[!] Error parsing CSV: {e}{Colors.RESET}")
    
    def capture_wpa_handshake(self):
        """Capture WPA handshake"""
        print(f"\n{Colors.CYAN}[*] WPA Handshake Capture{Colors.RESET}")
        
        # Check for monitor interface
        cmd = "iwconfig 2>/dev/null | grep 'Mode:Monitor' | awk '{print $1}'"
        code, stdout, stderr = self.run_command(cmd)
        
        if not stdout.strip():
            print(f"{Colors.RED}[!] No monitor interface found{Colors.RESET}")
            input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
            return
        
        monitor_iface = stdout.strip().split('\n')[0]
        
        print(f"{Colors.YELLOW}[*] This requires:{Colors.RESET}")
        print(f"  1. A WPA/WPA2 network")
        print(f"  2. Active clients on the network")
        print(f"  3. Deauthentication of a client (optional)")
        
        bssid = input(f"\n{Colors.CYAN}[?] Enter target BSSID: {Colors.RESET}").strip()
        channel = input(f"{Colors.CYAN}[?] Enter channel: {Colors.RESET}").strip()
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = f"handshake_{timestamp}"
        
        print(f"\n{Colors.GREEN}[*] Starting handshake capture...{Colors.RESET}")
        print(f"{Colors.YELLOW}[*] Run in another terminal for deauth:{Colors.RESET}")
        print(f"    aireplay-ng --deauth 10 -a {bssid} {monitor_iface}")
        print(f"\n{Colors.YELLOW}[*] Press Ctrl+C to stop{Colors.RESET}")
        
        try:
            cmd = f"airodump-ng --bssid {bssid} --channel {channel} --write {output_file} {monitor_iface}"
            print(f"\n{Colors.GREEN}[*] Running: {cmd}{Colors.RESET}")
            
            # Run airodump
            process = subprocess.Popen(cmd, shell=True)
            
            # Wait for user interruption
            input(f"\n{Colors.CYAN}[*] Press Enter when done...{Colors.RESET}")
            
            # Terminate process
            process.terminate()
            process.wait()
            
            # Check for handshake
            cap_file = f"{output_file}-01.cap"
            if os.path.exists(cap_file):
                print(f"\n{Colors.GREEN}[+] Capture file created: {cap_file}{Colors.RESET}")
                
                # Check for handshake
                cmd = f"aircrack-ng {cap_file} 2>/dev/null | grep -i handshake"
                code, stdout, stderr = self.run_command(cmd)
                
                if 'handshake' in stdout.lower():
                    print(f"{Colors.GREEN}[+] WPA handshake captured!{Colors.RESET}")
                    print(f"{Colors.YELLOW}[*] Crack with: aircrack-ng -w /usr/share/wordlists/rockyou.txt {cap_file}{Colors.RESET}")
                else:
                    print(f"{Colors.YELLOW}[!] No handshake found. Try deauthenticating a client.{Colors.RESET}")
            else:
                print(f"{Colors.RED}[!] Capture file not created{Colors.RESET}")
                
        except KeyboardInterrupt:
            print(f"\n{Colors.YELLOW}[*] Cancelled{Colors.RESET}")
        except Exception as e:
            print(f"{Colors.RED}[!] Error: {e}{Colors.RESET}")
        
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def deauth_attack_educational(self):
        """Educational deauthentication attack demonstration"""
        print(f"\n{Colors.CYAN}[*] Deauthentication Attack - EDUCATIONAL{Colors.RESET}")
        print(f"{Colors.RED}{'═'*60}{Colors.RESET}")
        print(f"{Colors.RED}⚠️  FOR EDUCATIONAL PURPOSES ONLY ⚠️{Colors.RESET}")
        print(f"{Colors.RED}⚠️  AUTHORIZED NETWORKS ONLY ⚠️{Colors.RESET}")
        print(f"{Colors.RED}{'═'*60}{Colors.RESET}")
        
        print(f"\n{Colors.YELLOW}[*] What is a deauthentication attack?{Colors.RESET}")
        print("Deauthentication attacks send forged 802.11 deauth frames")
        print("to disconnect clients from wireless networks.")
        print("This exploits a design flaw in the 802.11 protocol.")
        
        print(f"\n{Colors.YELLOW}[*] How it works:{Colors.RESET}")
        print("1. Attacker captures target BSSID and client MAC")
        print("2. Attacker sends deauth packet to client")
        print("3. Client thinks packet came from access point")
        print("4. Client disconnects from network")
        
        print(f"\n{Colors.YELLOW}[*] Educational Commands:{Colors.RESET}")
        print(f"{Colors.CYAN}# Deauth all clients on network{Colors.RESET}")
        print("aireplay-ng --deauth 10 -a AP_BSSID wlan0mon")
        print(f"\n{Colors.CYAN}# Targeted deauth to specific client{Colors.RESET}")
        print("aireplay-ng --deauth 10 -a AP_BSSID -c CLIENT_MAC wlan0mon")
        
        print(f"\n{Colors.YELLOW}[*] Protection Methods:{Colors.RESET}")
        print("1. Use WPA3 (includes management frame protection)")
        print("2. Enable 802.11w (management frame protection)")
        print("3. Monitor for deauth floods")
        print("4. Use wireless intrusion detection systems")
        
        print(f"\n{Colors.RED}[!] LEGAL WARNING:{Colors.RESET}")
        print("Unauthorized deauth attacks are ILLEGAL in most countries.")
        print("They can be considered:")
        print("• Computer fraud")
        print("• Unauthorized access")
        print("• Denial of service")
        print("• Violation of CFAA (US)")
        
        print(f"\n{Colors.GREEN}[*] Educational Use Only{Colors.RESET}")
        print("Only practice on YOUR OWN networks")
        print("or in CONTROLLED LAB environments")
        print("with EXPLICIT WRITTEN PERMISSION")
        
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def wep_cracking_demo(self):
        """WEP cracking demonstration"""
        print(f"\n{Colors.CYAN}[*] WEP Cracking Demonstration{Colors.RESET}")
        
        print(f"\n{Colors.YELLOW}[*] WEP (Wired Equivalent Privacy){Colors.RESET}")
        print("WEP is an obsolete wireless encryption protocol.")
        print("It can be cracked in minutes due to cryptographic weaknesses.")
        
        print(f"\n{Colors.YELLOW}[*] Attack Process:{Colors.RESET}")
        print("1. Capture IVs (Initialization Vectors)")
        print("2. Generate traffic (ARP replay attack)")
        print("3. Crack key with captured IVs")
        
        print(f"\n{Colors.YELLOW}[*] Educational Commands:{Colors.RESET}")
        print(f"{Colors.CYAN}# 1. Start capture{Colors.RESET}")
        print("airodump-ng --bssid TARGET_BSSID --channel X --write capture wlan0mon")
        print(f"\n{Colors.CYAN}# 2. Fake authentication{Colors.RESET}")
        print("aireplay-ng --fakeauth 0 -a TARGET_BSSID -h YOUR_MAC wlan0mon")
        print(f"\n{Colors.CYAN}# 3. ARP replay attack{Colors.RESET}")
        print("aireplay-ng --arpreplay -b TARGET_BSSID -h YOUR_MAC wlan0mon")
        print(f"\n{Colors.CYAN}# 4. Crack WEP key{Colors.RESET}")
        print("aircrack-ng capture-01.cap")
        
        print(f"\n{Colors.YELLOW}[*] Time to crack:{Colors.RESET}")
        print("• With 10,000 IVs: 1-5 minutes")
        print("• With 50,000 IVs: < 1 minute")
        print("• Modern systems: seconds")
        
        print(f"\n{Colors.RED}[!] WEP Security Status:{Colors.RESET}")
        print("WEP has been broken since 2001.")
        print("NO network should use WEP in 2024.")
        print("If you find WEP networks, they are EXTREMELY vulnerable.")
        
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def wireless_security_assessment(self):
        """Wireless security assessment"""
        print(f"\n{Colors.CYAN}[*] Wireless Security Assessment{Colors.RESET}")
        
        # Check for recent scan files
        scan_files = list(Path('.').glob('airodump_*.csv'))
        
        if not scan_files:
            print(f"{Colors.YELLOW}[!] No scan files found{Colors.RESET}")
            print(f"{Colors.CYAN}[*] Run a wireless scan first{Colors.RESET}")
            input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
            return
        
        # Use most recent scan
        latest_scan = max(scan_files, key=os.path.getctime)
        print(f"{Colors.GREEN}[+] Using scan file: {latest_scan}{Colors.RESET}")
        
        try:
            import csv
            
            with open(latest_scan, 'r', encoding='utf-8', errors='ignore') as f:
                reader = csv.reader(f)
                lines = list(reader)
            
            # Find APs
            aps = []
            ap_start = None
            
            for i, line in enumerate(lines):
                if len(line) > 0 and 'BSSID' in line[0]:
                    ap_start = i + 1
                    break
            
            if ap_start:
                print(f"\n{Colors.CYAN}[*] Security Assessment:{Colors.RESET}")
                print(f"{Colors.YELLOW}{'─'*100}{Colors.RESET}")
                
                vulnerabilities = []
                
                for line in lines[ap_start:]:
                    if len(line) >= 14:
                        if line[0].startswith('Station MAC'):
                            break
                        
                        bssid = line[0]
                        channel = line[3]
                        privacy = line[5]
                        cipher = line[6]
                        auth = line[7]
                        power = line[8]
                        essid = line[13] if len(line) > 13 else '(Hidden)'
                        
                        print(f"\n{Colors.CYAN}AP: {essid}{Colors.RESET}")
                        print(f"BSSID: {bssid} | Channel: {channel} | Signal: {power}")
                        print(f"Encryption: {privacy} | Cipher: {cipher} | Auth: {auth}")
                        
                        # Security assessment
                        if 'WEP' in privacy:
                            print(f"{Colors.RED}[!] CRITICAL: WEP is easily crackable{Colors.RESET}")
                            vulnerabilities.append({
                                'ap': essid,
                                'issue': 'WEP encryption',
                                'severity': 'Critical',
                                'description': 'WEP can be cracked in minutes',
                                'recommendation': 'Upgrade to WPA2/WPA3 immediately'
                            })
                        
                        elif 'WPA' in privacy and 'WPA2' not in privacy:
                            print(f"{Colors.YELLOW}[!] MEDIUM: WPA is vulnerable to KRACK attacks{Colors.RESET}")
                            vulnerabilities.append({
                                'ap': essid,
                                'issue': 'WPA (TKIP)',
                                'severity': 'Medium',
                                'description': 'WPA with TKIP is vulnerable to KRACK',
                                'recommendation': 'Upgrade to WPA2 with AES-CCMP'
                            })
                        
                        elif 'WPA2' in privacy:
                            if 'PSK' in auth or not auth:
                                print(f"{Colors.GREEN}[+] GOOD: WPA2-PSK (vulnerable to dictionary attacks){Colors.RESET}")
                            else:
                                print(f"{Colors.GREEN}[+] EXCELLENT: WPA2-Enterprise{Colors.RESET}")
                        
                        elif 'OPN' in privacy or not privacy:
                            print(f"{Colors.RED}[!] CRITICAL: Open network (no encryption){Colors.RESET}")
                            vulnerabilities.append({
                                'ap': essid,
                                'issue': 'Open network',
                                'severity': 'Critical',
                                'description': 'All traffic is transmitted in clear text',
                                'recommendation': 'Enable WPA2/WPA3 encryption'
                            })
                        
                        # Check for WPS
                        if essid != '(Hidden)':
                            print(f"{Colors.CYAN}[*] WPS Status: Unknown (run 'wash' to check){Colors.RESET}")
                
                print(f"\n{Colors.YELLOW}{'─'*100}{Colors.RESET}")
                
                if vulnerabilities:
                    print(f"\n{Colors.RED}[!] Found {len(vulnerabilities)} security issues:{Colors.RESET}")
                    for vuln in vulnerabilities:
                        print(f"\nAP: {vuln['ap']}")
                        print(f"Severity: {vuln['severity']}")
                        print(f"Issue: {vuln['issue']}")
                        print(f"Recommendation: {vuln['recommendation']}")
                else:
                    print(f"\n{Colors.GREEN}[+] No critical vulnerabilities found{Colors.RESET}")
                    
        except Exception as e:
            print(f"{Colors.RED}[!] Error: {e}{Colors.RESET}")
        
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    # ============================================
    # MODULE 3: PACKET ANALYSIS
    # ============================================
    
    def packet_analysis(self):
        """Packet analysis module"""
        while True:
            self.print_banner()
            print(f"{Colors.CYAN}PACKET CAPTURE & ANALYSIS{Colors.RESET}")
            print(f"{Colors.YELLOW}{'─'*60}{Colors.RESET}")
            
            options = [
                ("1", "Live Packet Capture"),
                ("2", "Analyze PCAP File"),
                ("3", "HTTP/HTTPS Traffic Analysis"),
                ("4", "DNS Query Monitoring"),
                ("5", "ARP Spoofing Detection"),
                ("6", "Network Traffic Statistics"),
                ("0", "Back to Main Menu")
            ]
            
            for num, desc in options:
                print(f"{Colors.GREEN}{num}.{Colors.RESET} {desc}")
            
            print(f"{Colors.YELLOW}{'─'*60}{Colors.RESET}")
            
            try:
                choice = input(f"\n{Colors.BRIGHT_CYAN}[PACKET] {Colors.RESET}").strip()
                
                if choice == "1":
                    self.live_packet_capture()
                elif choice == "2":
                    self.analyze_pcap_file()
                elif choice == "3":
                    self.http_traffic_analysis()
                elif choice == "4":
                    self.dns_monitoring()
                elif choice == "5":
                    self.arp_spoofing_detection()
                elif choice == "6":
                    self.network_traffic_stats()
                elif choice == "0":
                    break
                else:
                    print(f"{Colors.RED}[!] Invalid choice{Colors.RESET}")
                    time.sleep(1)
                    
            except KeyboardInterrupt:
                print(f"\n{Colors.YELLOW}[*] Returning...{Colors.RESET}")
                break
            except Exception as e:
                print(f"{Colors.RED}[!] Error: {e}{Colors.RESET}")
                time.sleep(2)
    
    def live_packet_capture(self):
        """Live packet capture"""
        print(f"\n{Colors.CYAN}[*] Live Packet Capture{Colors.RESET}")
        
        if not self.is_root:
            print(f"{Colors.RED}[!] Packet capture requires root privileges{Colors.RESET}")
            input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
            return
        
        # Get network interfaces
        cmd = "ip link show | grep 'state UP' | awk -F': ' '{print $2}'"
        code, stdout, stderr = self.run_command(cmd)
        
        if not stdout.strip():
            print(f"{Colors.RED}[!] No active interfaces found{Colors.RESET}")
            input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
            return
        
        interfaces = stdout.strip().split('\n')
        print(f"\n{Colors.GREEN}[+] Available interfaces:{Colors.RESET}")
        for i, iface in enumerate(interfaces, 1):
            print(f"  {i}. {iface}")
        
        try:
            choice = input(f"\n{Colors.CYAN}[?] Select interface (0 to cancel): {Colors.RESET}").strip()
            
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(interfaces):
                    iface = interfaces[idx]
                    
                    print(f"\n{Colors.YELLOW}[1]{Colors.RESET} Capture all traffic")
                    print(f"{Colors.YELLOW}[2]{Colors.RESET} Capture HTTP traffic (port 80)")
                    print(f"{Colors.YELLOW}[3]{Colors.RESET} Capture DNS queries (port 53)")
                    print(f"{Colors.YELLOW}[4]{Colors.RESET} Capture specific port")
                    print(f"{Colors.YELLOW}[5]{Colors.RESET} Capture with custom filter")
                    
                    capture_type = input(f"\n{Colors.CYAN}[?] Select capture type: {Colors.RESET}").strip()
                    
                    filters = {
                        '1': '',
                        '2': 'port 80',
                        '3': 'port 53',
                        '4': f"port {input('Enter port: ').strip()}",
                        '5': input(f"{Colors.CYAN}[?] Enter custom filter: {Colors.RESET}").strip()
                    }
                    
                    if capture_type in filters:
                        filter_str = filters[capture_type]
                        
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        output_file = self.results_dir / f"capture_{iface}_{timestamp}.pcap"
                        
                        cmd = f"tcpdump -i {iface} -w {output_file}"
                        if filter_str:
                            cmd += f" {filter_str}"
                        
                        print(f"\n{Colors.GREEN}[*] Running: {cmd}{Colors.RESET}")
                        print(f"{Colors.YELLOW}[*] Press Ctrl+C to stop capture{Colors.RESET}")
                        
                        try:
                            # Run tcpdump
                            process = subprocess.Popen(cmd, shell=True)
                            
                            # Wait for user interruption
                            input(f"\n{Colors.CYAN}[*] Press Enter to stop capture...{Colors.RESET}")
                            
                            # Terminate process
                            process.terminate()
                            process.wait()
                            
                            if os.path.exists(output_file):
                                size = os.path.getsize(output_file)
                                print(f"\n{Colors.GREEN}[+] Capture saved: {output_file}{Colors.RESET}")
                                print(f"{Colors.GREEN}[+] File size: {size:,} bytes{Colors.RESET}")
                                
                                # Show packet count
                                cmd = f"tcpdump -r {output_file} -n 2>&1 | head -20"
                                code, stdout, stderr = self.run_command(cmd)
                                if 'packets captured' in stderr:
                                    print(f"\n{Colors.CYAN}[*] Capture summary:{Colors.RESET}")
                                    print(stderr)
                            else:
                                print(f"{Colors.RED}[!] Capture file not created{Colors.RESET}")
                                
                        except KeyboardInterrupt:
                            print(f"\n{Colors.YELLOW}[*] Capture stopped{Colors.RESET}")
                            if 'process' in locals():
                                process.terminate()
                        except Exception as e:
                            print(f"{Colors.RED}[!] Error: {e}{Colors.RESET}")
                    
        except KeyboardInterrupt:
            print(f"\n{Colors.YELLOW}[*] Cancelled{Colors.RESET}")
        except Exception as e:
            print(f"{Colors.RED}[!] Error: {e}{Colors.RESET}")
        
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def analyze_pcap_file(self):
        """Analyze PCAP file"""
        print(f"\n{Colors.CYAN}[*] PCAP File Analysis{Colors.RESET}")
        
        # Find PCAP files
        pcap_files = list(self.results_dir.glob("*.pcap"))
        
        if not pcap_files:
            print(f"{Colors.YELLOW}[!] No PCAP files found in results directory{Colors.RESET}")
            
            # Ask for custom path
            custom_path = input(f"{Colors.CYAN}[?] Enter PCAP file path (or leave blank): {Colors.RESET}").strip()
            if custom_path and os.path.exists(custom_path):
                pcap_files = [Path(custom_path)]
            else:
                input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
                return
        
        print(f"\n{Colors.GREEN}[+] Found PCAP files:{Colors.RESET}")
        for i, file in enumerate(pcap_files[:10], 1):
            size = os.path.getsize(file)
            print(f"  {i}. {file.name} ({size:,} bytes)")
        
        try:
            choice = input(f"\n{Colors.CYAN}[?] Select file (0 to cancel): {Colors.RESET}").strip()
            
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(pcap_files):
                    pcap_file = pcap_files[idx]
                    
                    print(f"\n{Colors.YELLOW}[1]{Colors.RESET} Basic packet info")
                    print(f"{Colors.YELLOW}[2]{Colors.RESET} Protocol distribution")
                    print(f"{Colors.YELLOW}[3]{Colors.RESET} Top talkers")
                    print(f"{Colors.YELLOW}[4]{Colors.RESET} Extract HTTP objects")
                    print(f"{Colors.YELLOW}[5]{Colors.RESET} Search for patterns")
                    
                    analysis_type = input(f"\n{Colors.CYAN}[?] Select analysis type: {Colors.RESET}").strip()
                    
                    if analysis_type == "1":
                        cmd = f"tcpdump -r {pcap_file} -n | head -50"
                        code, stdout, stderr = self.run_command(cmd)
                        print(f"\n{Colors.CYAN}[*] First 50 packets:{Colors.RESET}")
                        print(stdout)
                        
                    elif analysis_type == "2":
                        cmd = f"tshark -r {pcap_file} -q -z io,phs 2>/dev/null"
                        code, stdout, stderr = self.run_command(cmd)
                        if code == 0:
                            print(f"\n{Colors.CYAN}[*] Protocol Hierarchy:{Colors.RESET}")
                            print(stdout)
                        else:
                            print(f"{Colors.RED}[!] tshark not available{Colors.RESET}")
                            
                    elif analysis_type == "3":
                        cmd = f"tshark -r {pcap_file} -T fields -e ip.src -e ip.dst 2>/dev/null | sort | uniq -c | sort -rn | head -20"
                        code, stdout, stderr = self.run_command(cmd)
                        if code == 0:
                            print(f"\n{Colors.CYAN}[*] Top Talkers:{Colors.RESET}")
                            print(stdout)
                        else:
                            # Fallback to tcpdump
                            cmd = f"tcpdump -r {pcap_file} -n 2>/dev/null | awk '{{print $3, $5}}' | sort | uniq -c | sort -rn | head -20"
                            code, stdout, stderr = self.run_command(cmd)
                            print(f"\n{Colors.CYAN}[*] Top Talkers:{Colors.RESET}")
                            print(stdout)
                            
                    elif analysis_type == "4":
                        print(f"{Colors.YELLOW}[*] Extracting HTTP objects...{Colors.RESET}")
                        output_dir = self.results_dir / f"extracted_{pcap_file.stem}"
                        output_dir.mkdir(exist_ok=True)
                        
                        cmd = f"foremost -i {pcap_file} -o {output_dir} 2>/dev/null"
                        code, stdout, stderr = self.run_command(cmd)
                        
                        if code == 0:
                            # Count extracted files
                            extracted = list(output_dir.rglob("*"))
                            file_count = len([f for f in extracted if f.is_file()])
                            
                            print(f"{Colors.GREEN}[+] Extracted {file_count} files to: {output_dir}{Colors.RESET}")
                        else:
                            print(f"{Colors.RED}[!] foremost not available{Colors.RESET}")
                            
                    elif analysis_type == "5":
                        pattern = input(f"{Colors.CYAN}[?] Enter search pattern (e.g., password, login): {Colors.RESET}").strip()
                        if pattern:
                            cmd = f"strings {pcap_file} | grep -i '{pattern}' | head -50"
                            code, stdout, stderr = self.run_command(cmd)
                            
                            if stdout:
                                print(f"\n{Colors.CYAN}[*] Found '{pattern}' in packets:{Colors.RESET}")
                                print(stdout)
                            else:
                                print(f"{Colors.YELLOW}[!] Pattern not found{Colors.RESET}")
                    
        except KeyboardInterrupt:
            print(f"\n{Colors.YELLOW}[*] Cancelled{Colors.RESET}")
        except Exception as e:
            print(f"{Colors.RED}[!] Error: {e}{Colors.RESET}")
        
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def http_traffic_analysis(self):
        """HTTP traffic analysis"""
        print(f"\n{Colors.CYAN}[*] HTTP/HTTPS Traffic Analysis{Colors.RESET}")
        
        # Find PCAP files
        pcap_files = list(self.results_dir.glob("*.pcap"))
        
        if not pcap_files:
            print(f"{Colors.YELLOW}[!] No PCAP files found{Colors.RESET}")
            input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
            return
        
        print(f"\n{Colors.GREEN}[+] Select PCAP file:{Colors.RESET}")
        for i, file in enumerate(pcap_files[:5], 1):
            print(f"  {i}. {file.name}")
        
        try:
            choice = input(f"\n{Colors.CYAN}[?] Select file: {Colors.RESET}").strip()
            
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(pcap_files[:5]):
                    pcap_file = pcap_files[idx]
                    
                    print(f"\n{Colors.YELLOW}[1]{Colors.RESET} Extract HTTP requests")
                    print(f"{Colors.YELLOW}[2]{Colors.RESET} Extract HTTP responses")
                    print(f"{Colors.YELLOW}[3]{Colors.RESET} Find credentials")
                    print(f"{Colors.YELLOW}[4]{Colors.RESET} Extract URLs")
                    
                    analysis_type = input(f"\n{Colors.CYAN}[?] Select analysis: {Colors.RESET}").strip()
                    
                    if analysis_type == "1":
                        cmd = f"tshark -r {pcap_file} -Y 'http.request' -T fields -e http.host -e http.request.uri 2>/dev/null | head -50"
                        code, stdout, stderr = self.run_command(cmd)
                        
                        if code == 0 and stdout:
                            print(f"\n{Colors.CYAN}[*] HTTP Requests:{Colors.RESET}")
                            for line in stdout.strip().split('\n'):
                                if line:
                                    host, uri = line.split('\t') if '\t' in line else (line, '')
                                    print(f"Host: {host}, URI: {uri}")
                        else:
                            print(f"{Colors.YELLOW}[!] No HTTP requests found or tshark not available{Colors.RESET}")
                            
                    elif analysis_type == "2":
                        cmd = f"tshark -r {pcap_file} -Y 'http.response' -T fields -e http.response.code -e http.response.phrase 2>/dev/null | head -50"
                        code, stdout, stderr = self.run_command(cmd)
                        
                        if code == 0 and stdout:
                            print(f"\n{Colors.CYAN}[*] HTTP Responses:{Colors.RESET}")
                            for line in stdout.strip().split('\n'):
                                if line:
                                    code, phrase = line.split('\t') if '\t' in line else (line, '')
                                    print(f"Code: {code}, Phrase: {phrase}")
                                    
                    elif analysis_type == "3":
                        patterns = ['password', 'pass', 'login', 'user', 'username', 'email', 'credit', 'card', 'ssn']
                        
                        print(f"\n{Colors.CYAN}[*] Searching for credentials...{Colors.RESET}")
                        
                        for pattern in patterns:
                            cmd = f"strings {pcap_file} | grep -i {pattern} | head -10"
                            code, stdout, stderr = self.run_command(cmd)
                            
                            if stdout:
                                print(f"\n{Colors.YELLOW}[*] Found '{pattern}':{Colors.RESET}")
                                print(stdout)
                                
                    elif analysis_type == "4":
                        cmd = f"tshark -r {pcap_file} -Y 'http.request' -T fields -e http.request.full_uri 2>/dev/null | head -50"
                        code, stdout, stderr = self.run_command(cmd)
                        
                        if code == 0 and stdout:
                            print(f"\n{Colors.CYAN}[*] URLs Found:{Colors.RESET}")
                            urls = set(stdout.strip().split('\n'))
                            for url in urls:
                                if url:
                                    print(url)
        
        except KeyboardInterrupt:
            print(f"\n{Colors.YELLOW}[*] Cancelled{Colors.RESET}")
        except Exception as e:
            print(f"{Colors.RED}[!] Error: {e}{Colors.RESET}")
        
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def dns_monitoring(self):
        """DNS query monitoring"""
        print(f"\n{Colors.CYAN}[*] DNS Query Monitoring{Colors.RESET}")
        
        # Live DNS monitoring
        if not self.is_root:
            print(f"{Colors.RED}[!] Live monitoring requires root{Colors.RESET}")
            input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
            return
        
        print(f"\n{Colors.YELLOW}[1]{Colors.RESET} Live DNS monitoring")
        print(f"{Colors.YELLOW}[2]{Colors.RESET} Analyze DNS from PCAP")
        
        try:
            choice = input(f"\n{Colors.CYAN}[?] Select option: {Colors.RESET}").strip()
            
            if choice == "1":
                interface = input(f"{Colors.CYAN}[?] Enter interface (e.g., eth0): {Colors.RESET}").strip()
                
                print(f"\n{Colors.GREEN}[*] Starting DNS monitoring on {interface}{Colors.RESET}")
                print(f"{Colors.YELLOW}[*] Press Ctrl+C to stop{Colors.RESET}")
                
                cmd = f"tcpdump -i {interface} -n port 53"
                
                try:
                    process = subprocess.Popen(cmd, shell=True)
                    input(f"\n{Colors.CYAN}[*] Press Enter to stop...{Colors.RESET}")
                    process.terminate()
                except KeyboardInterrupt:
                    print(f"\n{Colors.YELLOW}[*] Stopped{Colors.RESET}")
                    if 'process' in locals():
                        process.terminate()
                        
            elif choice == "2":
                # Find PCAP files
                pcap_files = list(self.results_dir.glob("*.pcap"))
                
                if pcap_files:
                    print(f"\n{Colors.GREEN}[+] Select PCAP file:{Colors.RESET}")
                    for i, file in enumerate(pcap_files[:5], 1):
                        print(f"  {i}. {file.name}")
                    
                    file_choice = input(f"\n{Colors.CYAN}[?] Select file: {Colors.RESET}").strip()
                    
                    if file_choice.isdigit():
                        idx = int(file_choice) - 1
                        if 0 <= idx < len(pcap_files[:5]):
                            pcap_file = pcap_files[idx]
                            
                            cmd = f"tcpdump -r {pcap_file} -n port 53 2>/dev/null | head -50"
                            code, stdout, stderr = self.run_command(cmd)
                            
                            if stdout:
                                print(f"\n{Colors.CYAN}[*] DNS Queries:{Colors.RESET}")
                                print(stdout)
                            else:
                                print(f"{Colors.YELLOW}[!] No DNS queries found{Colors.RESET}")
                else:
                    print(f"{Colors.YELLOW}[!] No PCAP files found{Colors.RESET}")
                    
        except KeyboardInterrupt:
            print(f"\n{Colors.YELLOW}[*] Cancelled{Colors.RESET}")
        except Exception as e:
            print(f"{Colors.RED}[!] Error: {e}{Colors.RESET}")
        
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def arp_spoofing_detection(self):
        """ARP spoofing detection"""
        print(f"\n{Colors.CYAN}[*] ARP Spoofing Detection{Colors.RESET}")
        
        if not self.is_root:
            print(f"{Colors.RED}[!] ARP monitoring requires root{Colors.RESET}")
            input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
            return
        
        print(f"\n{Colors.YELLOW}[*] Monitoring ARP traffic for spoofing...{Colors.RESET}")
        print(f"{Colors.YELLOW}[*] This looks for duplicate IP to MAC mappings{Colors.RESET}")
        print(f"{Colors.YELLOW}[*] Press Ctrl+C to stop{Colors.RESET}")
        
        interface = input(f"\n{Colors.CYAN}[?] Enter interface (e.g., eth0): {Colors.RESET}").strip()
        
        # Create ARP table
        arp_table = {}
        
        try:
            # Run tcpdump for ARP
            cmd = f"tcpdump -i {interface} -n 'arp' -l"
            process = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, 
                                     stderr=subprocess.PIPE, text=True)
            
            print(f"\n{Colors.CYAN}[*] Starting ARP monitoring...{Colors.RESET}")
            print(f"{Colors.YELLOW}[*] Looking for ARP spoofing attempts{Colors.RESET}")
            print(f"{Colors.CYAN}{'─'*60}{Colors.RESET}")
            
            start_time = time.time()
            
            for line in process.stdout:
                if 'ARP' in line:
                    # Parse ARP packet
                    if 'Reply' in line:
                        # Extract IP and MAC
                        parts = line.split()
                        if len(parts) >= 8:
                            src_ip = parts[6]
                            src_mac = parts[4]
                            
                            # Check if IP already has a different MAC
                            if src_ip in arp_table:
                                if arp_table[src_ip] != src_mac:
                                    print(f"\n{Colors.RED}[!] ARP SPOOFING DETECTED!{Colors.RESET}")
                                    print(f"IP: {src_ip}")
                                    print(f"Original MAC: {arp_table[src_ip]}")
                                    print(f"Spoofed MAC: {src_mac}")
                                    print(f"{Colors.RED}{'═'*60}{Colors.RESET}")
                            else:
                                arp_table[src_ip] = src_mac
                    
                # Check time (run for 30 seconds)
                if time.time() - start_time > 30:
                    break
                
            process.terminate()
            
            if not arp_table:
                print(f"\n{Colors.GREEN}[+] No ARP spoofing detected{Colors.RESET}")
            else:
                print(f"\n{Colors.GREEN}[+] ARP Table ({len(arp_table)} entries):{Colors.RESET}")
                for ip, mac in list(arp_table.items())[:20]:  # Show first 20
                    print(f"  {ip:15} -> {mac}")
                    
        except KeyboardInterrupt:
            print(f"\n{Colors.YELLOW}[*] Stopped{Colors.RESET}")
            if 'process' in locals():
                process.terminate()
        except Exception as e:
            print(f"{Colors.RED}[!] Error: {e}{Colors.RESET}")
        
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def network_traffic_stats(self):
        """Network traffic statistics"""
        print(f"\n{Colors.CYAN}[*] Network Traffic Statistics{Colors.RESET}")
        
        # Check for PCAP files
        pcap_files = list(self.results_dir.glob("*.pcap"))
        
        if not pcap_files:
            print(f"{Colors.YELLOW}[!] No PCAP files found{Colors.RESET}")
            input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
            return
        
        print(f"\n{Colors.GREEN}[+] Select PCAP file for statistics:{Colors.RESET}")
        for i, file in enumerate(pcap_files[:5], 1):
            size = os.path.getsize(file)
            print(f"  {i}. {file.name} ({size:,} bytes)")
        
        try:
            choice = input(f"\n{Colors.CYAN}[?] Select file: {Colors.RESET}").strip()
            
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(pcap_files[:5]):
                    pcap_file = pcap_files[idx]
                    
                    print(f"\n{Colors.CYAN}[*] Statistics for {pcap_file.name}{Colors.RESET}")
                    print(f"{Colors.YELLOW}{'─'*60}{Colors.RESET}")
                    
                    # Get basic info with capinfos if available
                    cmd = f"capinfos {pcap_file} 2>/dev/null | grep -E '(File type|Number of packets|Data size|Average packet size)'"
                    code, stdout, stderr = self.run_command(cmd)
                    
                    if code == 0:
                        print(stdout)
                    else:
                        # Fallback to tcpdump
                        cmd = f"tcpdump -r {pcap_file} -n 2>&1 | tail -5"
                        code, stdout, stderr = self.run_command(cmd)
                        if 'packets captured' in stderr:
                            print(stderr)
                    
                    # Get protocol distribution
                    print(f"\n{Colors.CYAN}[*] Protocol Distribution:{Colors.RESET}")
                    
                    # Count packets by protocol
                    protocols = {
                        'TCP': 'tcp',
                        'UDP': 'udp',
                        'ICMP': 'icmp',
                        'ARP': 'arp',
                        'DNS': 'port 53',
                        'HTTP': 'port 80',
                        'HTTPS': 'port 443'
                    }
                    
                    for proto_name, proto_filter in protocols.items():
                        cmd = f"tcpdump -r {pcap_file} -n '{proto_filter}' 2>/dev/null | wc -l"
                        code, stdout, stderr = self.run_command(cmd)
                        
                        if stdout.strip().isdigit():
                            count = int(stdout.strip())
                            if count > 0:
                                print(f"  {proto_name:10}: {count:6} packets")
                    
                    # Get top talkers
                    print(f"\n{Colors.CYAN}[*] Top 10 Source IPs:{Colors.RESET}")
                    cmd = f"tcpdump -r {pcap_file} -n 2>/dev/null | awk '{{print $3}}' | cut -d. -f1-4 | sort | uniq -c | sort -rn | head -10"
                    code, stdout, stderr = self.run_command(cmd)
                    if stdout:
                        print(stdout)
                    
                    print(f"\n{Colors.CYAN}[*] Top 10 Destination IPs:{Colors.RESET}")
                    cmd = f"tcpdump -r {pcap_file} -n 2>/dev/null | awk '{{print $5}}' | cut -d. -f1-4 | sort | uniq -c | sort -rn | head -10"
                    code, stdout, stderr = self.run_command(cmd)
                    if stdout:
                        print(stdout)
                    
                    # Get busiest ports
                    print(f"\n{Colors.CYAN}[*] Top 10 Destination Ports:{Colors.RESET}")
                    cmd = f"tcpdump -r {pcap_file} -n 2>/dev/null | awk '{{print $5}}' | awk -F. '{{print $NF}}' | sort | uniq -c | sort -rn | head -10"
                    code, stdout, stderr = self.run_command(cmd)
                    if stdout:
                        print(stdout)
                    
        except KeyboardInterrupt:
            print(f"\n{Colors.YELLOW}[*] Cancelled{Colors.RESET}")
        except Exception as e:
            print(f"{Colors.RED}[!] Error: {e}{Colors.RESET}")
        
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    # ============================================
    # OTHER MODULES (SIMPLIFIED FOR SPACE)
    # ============================================
    
    def vulnerability_assessment(self):
        """Vulnerability assessment module"""
        print(f"\n{Colors.CYAN}[*] Vulnerability Assessment{Colors.RESET}")
        
        target = input(f"{Colors.CYAN}[?] Enter target IP/hostname: {Colors.RESET}").strip()
        
        print(f"\n{Colors.YELLOW}[1]{Colors.RESET} Quick vulnerability scan")
        print(f"{Colors.YELLOW}[2]{Colors.RESET} Full vulnerability scan")
        print(f"{Colors.YELLOW}[3]{Colors.RESET} Web application scan")
        print(f"{Colors.YELLOW}[4]{Colors.RESET} SSL/TLS security check")
        
        try:
            choice = input(f"\n{Colors.CYAN}[?] Select scan type: {Colors.RESET}").strip()
            
            if choice == "1":
                cmd = f"nmap --script vuln {target}"
            elif choice == "2":
                cmd = f"nmap -sV --script vuln,vulners {target}"
            elif choice == "3":
                cmd = f"nikto -h {target}"
            elif choice == "4":
                cmd = f"sslscan {target}"
            else:
                print(f"{Colors.RED}[!] Invalid choice{Colors.RESET}")
                return
            
            print(f"\n{Colors.GREEN}[*] Running: {cmd}{Colors.RESET}")
            print(f"{Colors.YELLOW}[*] This may take several minutes...{Colors.RESET}")
            
            # Run with progress indicator
            import threading
            
            def spinner():
                chars = ['|', '/', '-', '\\']
                i = 0
                while not scan_complete[0]:
                    print(f"\r{Colors.YELLOW}[*] Scanning... {chars[i % 4]}{Colors.RESET}", end='')
                    i += 1
                    time.sleep(0.1)
            
            scan_complete = [False]
            spinner_thread = threading.Thread(target=spinner)
            spinner_thread.start()
            
            # Run the scan
            if choice in ["1", "2"]:
                # Nmap scan - capture output
                code, stdout, stderr = self.run_command(cmd)
                scan_complete[0] = True
                spinner_thread.join()
                
                print("\r" + " " * 50 + "\r", end='')  # Clear line
                
                if code == 0:
                    print(f"\n{Colors.GREEN}[+] Scan completed:{Colors.RESET}")
                    print(stdout[:2000])  # Show first 2000 chars
                else:
                    print(f"{Colors.RED}[!] Error: {stderr}{Colors.RESET}")
            else:
                # Other tools - run interactively
                scan_complete[0] = True
                spinner_thread.join()
                os.system(cmd)
                
        except KeyboardInterrupt:
            print(f"\n{Colors.YELLOW}[*] Cancelled{Colors.RESET}")
        except Exception as e:
            print(f"{Colors.RED}[!] Error: {e}{Colors.RESET}")
        
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def web_testing(self):
        """Web application testing"""
        print(f"\n{Colors.CYAN}[*] Web Application Testing{Colors.RESET}")
        
        target = input(f"{Colors.CYAN}[?] Enter target URL (e.g., http://example.com): {Colors.RESET}").strip()
        
        print(f"\n{Colors.YELLOW}[1]{Colors.RESET} Directory enumeration")
        print(f"{Colors.YELLOW}[2]{Colors.RESET} Subdomain enumeration")
        print(f"{Colors.YELLOW}[3]{Colors.RESET} SQL injection test")
        print(f"{Colors.YELLOW}[4]{Colors.RESET} XSS vulnerability test")
        print(f"{Colors.YELLOW}[5]{Colors.RESET} CMS detection")
        
        try:
            choice = input(f"\n{Colors.CYAN}[?] Select test: {Colors.RESET}").strip()
            
            if choice == "1":
                wordlist = input(f"{Colors.CYAN}[?] Enter wordlist path (default: /usr/share/wordlists/dirb/common.txt): {Colors.RESET}").strip()
                if not wordlist:
                    wordlist = "/usr/share/wordlists/dirb/common.txt"
                
                cmd = f"gobuster dir -u {target} -w {wordlist}"
                
            elif choice == "2":
                domain = target.replace("http://", "").replace("https://", "").split("/")[0]
                cmd = f"gobuster dns -d {domain} -w /usr/share/wordlists/dns/subdomains-top1million-5000.txt"
                
            elif choice == "3":
                cmd = f"sqlmap -u {target} --batch"
                
            elif choice == "4":
                print(f"{Colors.YELLOW}[*] Testing for XSS vulnerabilities...{Colors.RESET}")
                cmd = f"nikto -h {target} -Tuning 8"
                
            elif choice == "5":
                cmd = f"whatweb {target} -v"
                
            else:
                print(f"{Colors.RED}[!] Invalid choice{Colors.RESET}")
                return
            
            print(f"\n{Colors.GREEN}[*] Running: {cmd}{Colors.RESET}")
            os.system(cmd)
            
        except KeyboardInterrupt:
            print(f"\n{Colors.YELLOW}[*] Cancelled{Colors.RESET}")
        except Exception as e:
            print(f"{Colors.RED}[!] Error: {e}{Colors.RESET}")
        
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def password_audit(self):
        """Password security auditing"""
        print(f"\n{Colors.CYAN}[*] Password Security Auditing{Colors.RESET}")
        
        print(f"\n{Colors.YELLOW}[1]{Colors.RESET} Password hash cracking")
        print(f"{Colors.YELLOW}[2]{Colors.RESET} Online password attack simulation")
        print(f"{Colors.YELLOW}[3]{Colors.RESET} Password policy testing")
        print(f"{Colors.YELLOW}[4]{Colors.RESET} Password list generation")
        
        try:
            choice = input(f"\n{Colors.CYAN}[?] Select option: {Colors.RESET}").strip()
            
            if choice == "1":
                hash_file = input(f"{Colors.CYAN}[?] Enter hash file path: {Colors.RESET}").strip()
                if os.path.exists(hash_file):
                    print(f"\n{Colors.YELLOW}[1]{Colors.RESET} Crack with John the Ripper")
                    print(f"{Colors.YELLOW}[2]{Colors.RESET} Crack with Hashcat")
                    
                    tool_choice = input(f"\n{Colors.CYAN}[?] Select tool: {Colors.RESET}").strip()
                    
                    if tool_choice == "1":
                        cmd = f"john {hash_file}"
                    elif tool_choice == "2":
                        cmd = f"hashcat -m 0 {hash_file} /usr/share/wordlists/rockyou.txt"
                    else:
                        print(f"{Colors.RED}[!] Invalid choice{Colors.RESET}")
                        return
                    
                    print(f"\n{Colors.GREEN}[*] Running: {cmd}{Colors.RESET}")
                    os.system(cmd)
                else:
                    print(f"{Colors.RED}[!] File not found{Colors.RESET}")
                    
            elif choice == "2":
                target = input(f"{Colors.CYAN}[?] Enter target (e.g., ssh://192.168.1.1): {Colors.RESET}").strip()
                service = input(f"{Colors.CYAN}[?] Enter service (ssh, ftp, http-form, etc.): {Colors.RESET}").strip()
                
                print(f"\n{Colors.YELLOW}[*] Educational use only!{Colors.RESET}")
                print(f"{Colors.YELLOW}[*] Only test your own systems{Colors.RESET}")
                
                confirm = input(f"{Colors.CYAN}[?] Continue? (yes/NO): {Colors.RESET}").strip().lower()
                
                if confirm == 'yes':
                    cmd = f"hydra -L /usr/share/wordlists/metasploit/common_users.txt -P /usr/share/wordlists/rockyou.txt {target} {service}"
                    print(f"\n{Colors.GREEN}[*] Educational command: {cmd}{Colors.RESET}")
                    print(f"{Colors.YELLOW}[*] This demonstrates how password attacks work{Colors.RESET}")
                else:
                    print(f"{Colors.YELLOW}[*] Cancelled{Colors.RESET}")
                    
            elif choice == "3":
                print(f"\n{Colors.YELLOW}[*] Password Policy Testing{Colors.RESET}")
                print(f"{Colors.CYAN}[*] Checking common password weaknesses:{Colors.RESET}")
                
                # Test passwords against common policies
                test_passwords = [
                    "password", "123456", "qwerty", "admin", "welcome",
                    "Password123", "Summer2023!", "Company@2023"
                ]
                
                for pwd in test_passwords:
                    strength = self.check_password_strength(pwd)
                    print(f"  '{pwd}': {strength}")
                    
            elif choice == "4":
                print(f"\n{Colors.YELLOW}[*] Password List Generation{Colors.RESET}")
                base_word = input(f"{Colors.CYAN}[?] Enter base word: {Colors.RESET}").strip()
                
                if base_word:
                    # Generate variations
                    variations = [
                        base_word,
                        base_word + "123",
                        base_word + "!",
                        base_word + "2023",
                        base_word.title(),
                        base_word.upper(),
                        base_word + "@123"
                    ]
                    
                    print(f"\n{Colors.CYAN}[*] Generated password variations:{Colors.RESET}")
                    for var in variations:
                        print(f"  {var}")
                    
                    # Save to file
                    save = input(f"\n{Colors.CYAN}[?] Save to file? (yes/NO): {Colors.RESET}").strip().lower()
                    if save == 'yes':
                        filename = f"password_list_{base_word}.txt"
                        with open(filename, 'w') as f:
                            for var in variations:
                                f.write(var + "\n")
                        print(f"{Colors.GREEN}[+] Saved to: {filename}{Colors.RESET}")
                
        except KeyboardInterrupt:
            print(f"\n{Colors.YELLOW}[*] Cancelled{Colors.RESET}")
        except Exception as e:
            print(f"{Colors.RED}[!] Error: {e}{Colors.RESET}")
        
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def check_password_strength(self, password):
        """Check password strength"""
        score = 0
        feedback = []
        
        if len(password) >= 8:
            score += 1
        else:
            feedback.append("Too short (min 8 chars)")
        
        if any(c.isupper() for c in password):
            score += 1
        else:
            feedback.append("No uppercase letters")
        
        if any(c.islower() for c in password):
            score += 1
        else:
            feedback.append("No lowercase letters")
        
        if any(c.isdigit() for c in password):
            score += 1
        else:
            feedback.append("No numbers")
        
        if any(not c.isalnum() for c in password):
            score += 1
        else:
            feedback.append("No special characters")
        
        # Common password check
        common = ["password", "123456", "qwerty", "admin", "welcome"]
        if password.lower() in common:
            score = 0
            feedback.append("Common password")
        
        if score == 5:
            return f"{Colors.GREEN}Strong{Colors.RESET}"
        elif score >= 3:
            return f"{Colors.YELLOW}Medium{Colors.RESET}"
        else:
            return f"{Colors.RED}Weak{Colors.RESET} ({', '.join(feedback)})"
    
    def social_engineering(self):
        """Social engineering toolkit"""
        print(f"\n{Colors.CYAN}[*] Social Engineering Toolkit{Colors.RESET}")
        print(f"{Colors.RED}{'═'*60}{Colors.RESET}")
        print(f"{Colors.RED}⚠️  FOR EDUCATIONAL PURPOSES ONLY ⚠️{Colors.RESET}")
        print(f"{Colors.RED}⚠️  ETHICAL USE REQUIRED ⚠️{Colors.RESET}")
        print(f"{Colors.RED}{'═'*60}{Colors.RESET}")
        
        print(f"\n{Colors.YELLOW}[*] Social Engineering Awareness:{Colors.RESET}")
        print("Social engineering manipulates people into")
        print("revealing confidential information or performing actions.")
        
        print(f"\n{Colors.YELLOW}[*] Common Techniques:{Colors.RESET}")
        print("1. Phishing (fake emails/websites)")
        print("2. Pretexting (fake scenarios)")
        print("3. Baiting (offering something enticing)")
        print("4. Quid pro quo (offering exchange)")
        print("5. Tailgating (physical access)")
        
        print(f"\n{Colors.YELLOW}[*] Educational Tools Available:{Colors.RESET}")
        print("• setoolkit (Social Engineer Toolkit)")
        print("• gophish (Phishing framework)")
        print("• king-phisher (Phishing campaign)")
        
        print(f"\n{Colors.RED}[!] Legal and Ethical Considerations:{Colors.RESET}")
        print("• Only test with EXPLICIT WRITTEN PERMISSION")
        print("• Phishing employees without consent is ILLEGAL")
        print("• Social engineering tests must be authorized")
        print("• Document all authorized testing")
        
        print(f"\n{Colors.GREEN}[*] Defensive Measures:{Colors.RESET}")
        print("1. Security awareness training")
        print("2. Email filtering and DMARC")
        print("3. Multi-factor authentication")
        print("4. Incident response plans")
        print("5. Regular phishing simulations")
        
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def digital_forensics(self):
        """Digital forensics module"""
        print(f"\n{Colors.CYAN}[*] Digital Forensics{Colors.RESET}")
        
        print(f"\n{Colors.YELLOW}[1]{Colors.RESET} File system analysis")
        print(f"{Colors.YELLOW}[2]{Colors.RESET} Memory forensics")
        print(f"{Colors.YELLOW}[3]{Colors.RESET} Network forensics")
        print(f"{Colors.YELLOW}[4]{Colors.RESET} Malware analysis basics")
        
        try:
            choice = input(f"\n{Colors.CYAN}[?] Select area: {Colors.RESET}").strip()
            
            if choice == "1":
                print(f"\n{Colors.YELLOW}[*] File System Forensics Tools:{Colors.RESET}")
                print("• Autopsy (GUI forensic browser)")
                print("• Sleuth Kit (CLI forensic tools)")
                print("• Foremost (file carving)")
                print("• Scalpel (file carving)")
                print("• bulk_extractor (data extraction)")
                
                print(f"\n{Colors.CYAN}[*] Example command:{Colors.RESET}")
                print("  foremost -i image.dd -o output_dir")
                
            elif choice == "2":
                print(f"\n{Colors.YELLOW}[*] Memory Forensics Tools:{Colors.RESET}")
                print("• Volatility (memory analysis framework)")
                print("• Rekall (memory analysis)")
                print("• LiME (Linux Memory Extractor)")
                
                print(f"\n{Colors.CYAN}[*] Example Volatility commands:{Colors.RESET}")
                print("  volatility -f memory.dump imageinfo")
                print("  volatility -f memory.dump pslist")
                print("  volatility -f memory.dump netscan")
                
            elif choice == "3":
                print(f"\n{Colors.YELLOW}[*] Network Forensics Tools:{Colors.RESET}")
                print("• Wireshark (packet analysis)")
                print("• tcpdump (packet capture)")
                print("• NetworkMiner (network forensics)")
                print("• Xplico (network forensics)")
                
                print(f"\n{Colors.CYAN}[*] Example command:{Colors.RESET}")
                print("  wireshark -r capture.pcap")
                
            elif choice == "4":
                print(f"\n{Colors.YELLOW}[*] Malware Analysis Basics:{Colors.RESET}")
                print("• Static Analysis (without execution):")
                print("  - strings (extract text)")
                print("  - file (identify file type)")
                print("  - objdump (disassembly)")
                
                print(f"\n• Dynamic Analysis (execution in sandbox):")
                print("  - Cuckoo Sandbox")
                print("  - Joe Sandbox")
                print("  - ANY.RUN")
                
                print(f"\n{Colors.RED}[!] WARNING:{Colors.RESET}")
                print("Malware analysis should be done in")
                print("isolated environments (sandboxes/VMs)")
                print("to prevent system infection.")
                
        except KeyboardInterrupt:
            print(f"\n{Colors.YELLOW}[*] Cancelled{Colors.RESET}")
        
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def system_utilities(self):
        """System information and utilities"""
        while True:
            self.print_banner()
            print(f"{Colors.CYAN}SYSTEM INFORMATION & UTILITIES{Colors.RESET}")
            print(f"{Colors.YELLOW}{'─'*60}{Colors.RESET}")
            
            options = [
                ("1", "System Information"),
                ("2", "Network Configuration"),
                ("3", "Running Processes"),
                ("4", "Open Ports & Connections"),
                ("5", "User Accounts"),
                ("6", "Disk Usage"),
                ("7", "Kernel Information"),
                ("8", "Security Status Check"),
                ("0", "Back to Main Menu")
            ]
            
            for num, desc in options:
                print(f"{Colors.GREEN}{num}.{Colors.RESET} {desc}")
            
            print(f"{Colors.YELLOW}{'─'*60}{Colors.RESET}")
            
            try:
                choice = input(f"\n{Colors.BRIGHT_CYAN}[SYSTEM] {Colors.RESET}").strip()
                
                if choice == "1":
                    self.show_system_info()
                elif choice == "2":
                    self.show_network_config()
                elif choice == "3":
                    self.show_running_processes()
                elif choice == "4":
                    self.show_open_ports()
                elif choice == "5":
                    self.show_user_accounts()
                elif choice == "6":
                    self.show_disk_usage()
                elif choice == "7":
                    self.show_kernel_info()
                elif choice == "8":
                    self.security_status_check()
                elif choice == "0":
                    break
                else:
                    print(f"{Colors.RED}[!] Invalid choice{Colors.RESET}")
                    time.sleep(1)
                    
            except KeyboardInterrupt:
                print(f"\n{Colors.YELLOW}[*] Returning...{Colors.RESET}")
                break
            except Exception as e:
                print(f"{Colors.RED}[!] Error: {e}{Colors.RESET}")
                time.sleep(2)
    
    def show_system_info(self):
        """Show system information"""
        print(f"\n{Colors.CYAN}[*] System Information{Colors.RESET}")
        print(f"{Colors.YELLOW}{'─'*60}{Colors.RESET}")
        
        # Get hostname
        hostname = socket.gethostname()
        print(f"{Colors.GREEN}Hostname:{Colors.RESET} {hostname}")
        
        # Get OS info
        try:
            with open('/etc/os-release', 'r') as f:
                os_info = {}
                for line in f:
                    if '=' in line:
                        key, value = line.strip().split('=', 1)
                        os_info[key] = value.strip('"')
                
                print(f"{Colors.GREEN}OS:{Colors.RESET} {os_info.get('PRETTY_NAME', 'Unknown')}")
                print(f"{Colors.GREEN}Version:{Colors.RESET} {os_info.get('VERSION', 'Unknown')}")
                print(f"{Colors.GREEN}ID:{Colors.RESET} {os_info.get('ID', 'Unknown')}")
        except:
            print(f"{Colors.GREEN}OS:{Colors.RESET} Kali Linux (unknown version)")
        
        # Get kernel
        cmd = "uname -r"
        code, stdout, stderr = self.run_command(cmd)
        if code == 0:
            print(f"{Colors.GREEN}Kernel:{Colors.RESET} {stdout.strip()}")
        
        # Get architecture
        cmd = "uname -m"
        code, stdout, stderr = self.run_command(cmd)
        if code == 0:
            print(f"{Colors.GREEN}Architecture:{Colors.RESET} {stdout.strip()}")
        
        # Get CPU info
        try:
            with open('/proc/cpuinfo', 'r') as f:
                cpu_info = f.read()
                for line in cpu_info.split('\n'):
                    if 'model name' in line:
                        cpu_model = line.split(':')[1].strip()
                        print(f"{Colors.GREEN}CPU:{Colors.RESET} {cpu_model}")
                        break
        except:
            pass
        
        # Get memory
        try:
            with open('/proc/meminfo', 'r') as f:
                mem_info = f.read()
                total_mem = 0
                for line in mem_info.split('\n'):
                    if 'MemTotal' in line:
                        total_kb = int(line.split()[1])
                        total_gb = total_kb / 1024 / 1024
                        print(f"{Colors.GREEN}Memory:{Colors.RESET} {total_gb:.2f} GB")
                        break
        except:
            pass
        
        # Get uptime
        cmd = "uptime -p"
        code, stdout, stderr = self.run_command(cmd)
        if code == 0:
            print(f"{Colors.GREEN}Uptime:{Colors.RESET} {stdout.strip()}")
        
        print(f"{Colors.YELLOW}{'─'*60}{Colors.RESET}")
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def show_network_config(self):
        """Show network configuration"""
        print(f"\n{Colors.CYAN}[*] Network Configuration{Colors.RESET}")
        print(f"{Colors.YELLOW}{'─'*60}{Colors.RESET}")
        
        # Get IP addresses
        try:
            import netifaces
            
            gateways = netifaces.gateways()
            default_gateway = gateways['default'][netifaces.AF_INET]
            print(f"{Colors.GREEN}Default Gateway:{Colors.RESET} {default_gateway[0]}")
            print(f"{Colors.GREEN}Interface:{Colors.RESET} {default_gateway[1]}")
            
            print(f"\n{Colors.GREEN}Network Interfaces:{Colors.RESET}")
            for iface in netifaces.interfaces():
                if iface != 'lo':
                    addrs = netifaces.ifaddresses(iface)
                    if netifaces.AF_INET in addrs:
                        ip_info = addrs[netifaces.AF_INET][0]
                        print(f"  {iface}: {ip_info['addr']}/{ip_info['netmask']}")
        except:
            # Fallback to ip command
            cmd = "ip addr show | grep 'inet ' | grep -v '127.0.0.1'"
            code, stdout, stderr = self.run_command(cmd)
            if code == 0:
                print(f"{Colors.GREEN}IP Addresses:{Colors.RESET}")
                for line in stdout.strip().split('\n'):
                    if line:
                        print(f"  {line}")
        
        # Get DNS servers
        try:
            with open('/etc/resolv.conf', 'r') as f:
                print(f"\n{Colors.GREEN}DNS Servers:{Colors.RESET}")
                for line in f:
                    if line.startswith('nameserver'):
                        dns = line.split()[1]
                        print(f"  {dns}")
        except:
            pass
        
        print(f"{Colors.YELLOW}{'─'*60}{Colors.RESET}")
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def show_running_processes(self):
        """Show running processes"""
        print(f"\n{Colors.CYAN}[*] Running Processes (Top 20){Colors.RESET}")
        print(f"{Colors.YELLOW}{'─'*60}{Colors.RESET}")
        
        cmd = "ps aux --sort=-%cpu | head -20"
        code, stdout, stderr = self.run_command(cmd)
        
        if code == 0:
            print(stdout)
        else:
            # Fallback
            cmd = "ps aux | head -20"
            code, stdout, stderr = self.run_command(cmd)
            print(stdout)
        
        print(f"{Colors.YELLOW}{'─'*60}{Colors.RESET}")
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def show_open_ports(self):
        """Show open ports and connections"""
        print(f"\n{Colors.CYAN}[*] Open Ports & Connections{Colors.RESET}")
        print(f"{Colors.YELLOW}{'─'*60}{Colors.RESET}")
        
        print(f"{Colors.GREEN}[*] Listening ports:{Colors.RESET}")
        cmd = "netstat -tulpn 2>/dev/null | grep LISTEN | head -20"
        code, stdout, stderr = self.run_command(cmd)
        
        if code == 0 and stdout:
            print(stdout)
        else:
            # Try ss instead
            cmd = "ss -tulpn 2>/dev/null | head -20"
            code, stdout, stderr = self.run_command(cmd)
            if stdout:
                print(stdout)
            else:
                print(f"{Colors.YELLOW}[!] Could not get listening ports{Colors.RESET}")
        
        print(f"\n{Colors.GREEN}[*] Active connections:{Colors.RESET}")
        cmd = "netstat -tupn 2>/dev/null | head -20"
        code, stdout, stderr = self.run_command(cmd)
        
        if code == 0 and stdout:
            print(stdout)
        
        print(f"{Colors.YELLOW}{'─'*60}{Colors.RESET}")
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def show_user_accounts(self):
        """Show user accounts"""
        print(f"\n{Colors.CYAN}[*] User Accounts{Colors.RESET}")
        print(f"{Colors.YELLOW}{'─'*60}{Colors.RESET}")
        
        # Get current user
        current_user = os.getenv('USER') or os.getenv('LOGNAME') or 'unknown'
        print(f"{Colors.GREEN}Current User:{Colors.RESET} {current_user}")
        
        # Check if root
        if self.is_root:
            print(f"{Colors.GREEN}Privileges:{Colors.RESET} {Colors.RED}ROOT{Colors.RESET}")
        else:
            print(f"{Colors.GREEN}Privileges:{Colors.RESET} Standard user")
        
        # Get all users
        cmd = "cut -d: -f1 /etc/passwd | sort"
        code, stdout, stderr = self.run_command(cmd)
        
        if code == 0:
            users = stdout.strip().split('\n')
            print(f"\n{Colors.GREEN}Total Users:{Colors.RESET} {len(users)}")
            
            # Show system vs regular users
            system_users = [u for u in users if int(self.run_command(f"id -u {u}")[0].strip()) < 1000]
            regular_users = [u for u in users if u not in system_users]
            
            print(f"{Colors.GREEN}System Users:{Colors.RESET} {len(system_users)}")
            print(f"{Colors.GREEN}Regular Users:{Colors.RESET} {len(regular_users)}")
            
            # Show recent logins
            print(f"\n{Colors.GREEN}Recent Logins:{Colors.RESET}")
            cmd = "last -n 10 | head -10"
            code, stdout, stderr = self.run_command(cmd)
            if code == 0:
                print(stdout)
        
        print(f"{Colors.YELLOW}{'─'*60}{Colors.RESET}")
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def show_disk_usage(self):
        """Show disk usage"""
        print(f"\n{Colors.CYAN}[*] Disk Usage{Colors.RESET}")
        print(f"{Colors.YELLOW}{'─'*60}{Colors.RESET}")
        
        cmd = "df -h"
        code, stdout, stderr = self.run_command(cmd)
        
        if code == 0:
            print(stdout)
        else:
            print(f"{Colors.RED}[!] Could not get disk usage{Colors.RESET}")
        
        print(f"\n{Colors.GREEN}[*] Largest directories in /:{Colors.RESET}")
        cmd = "du -sh /* 2>/dev/null | sort -hr | head -10"
        code, stdout, stderr = self.run_command(cmd)
        
        if code == 0:
            print(stdout)
        
        print(f"{Colors.YELLOW}{'─'*60}{Colors.RESET}")
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def show_kernel_info(self):
        """Show kernel information"""
        print(f"\n{Colors.CYAN}[*] Kernel Information{Colors.RESET}")
        print(f"{Colors.YELLOW}{'─'*60}{Colors.RESET}")
        
        # Kernel version
        cmd = "uname -a"
        code, stdout, stderr = self.run_command(cmd)
        if code == 0:
            print(f"{Colors.GREEN}Kernel:{Colors.RESET} {stdout.strip()}")
        
        # Loaded modules
        print(f"\n{Colors.GREEN}[*] Loaded Kernel Modules (count):{Colors.RESET}")
        cmd = "lsmod | wc -l"
        code, stdout, stderr = self.run_command(cmd)
        if code == 0:
            print(f"  {stdout.strip()} modules loaded")
        
        # Show some modules
        cmd = "lsmod | head -10"
        code, stdout, stderr = self.run_command(cmd)
        if code == 0:
            print(f"\n{Colors.GREEN}[*] First 10 modules:{Colors.RESET}")
            print(stdout)
        
        # Kernel parameters
        print(f"\n{Colors.GREEN}[*] Important Kernel Parameters:{Colors.RESET}")
        params = [
            'kernel.randomize_va_space',
            'net.ipv4.ip_forward',
            'net.ipv4.conf.all.send_redirects',
            'kernel.sysrq'
        ]
        
        for param in params:
            cmd = f"sysctl {param} 2>/dev/null"
            code, stdout, stderr = self.run_command(cmd)
            if code == 0:
                print(f"  {stdout.strip()}")
        
        print(f"{Colors.YELLOW}{'─'*60}{Colors.RESET}")
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")
    
    def security_status_check(self):
        """Check security status"""
        print(f"\n{Colors.CYAN}[*] Security Status Check{Colors.RESET}")
        print(f"{Colors.YELLOW}{'─'*60}{Colors.RESET}")
        
        checks = []
        
        # Check 1: Root access
        if self.is_root:
            checks.append((f"{Colors.RED}[!] Running as root{Colors.RESET}", "HIGH"))
        else:
            checks.append((f"{Colors.GREEN}[+] Running as standard user{Colors.RESET}", "LOW"))
        
        # Check 2: Firewall status
        cmd = "ufw status 2>/dev/null | grep -i active"
        code, stdout, stderr = self.run_command(cmd)
        if code == 0 and 'active' in stdout.lower():
            checks.append((f"{Colors.GREEN}[+] Firewall is active{Colors.RESET}", "LOW"))
        else:
            checks.append((f"{Colors.YELLOW}[!] Firewall may not be active{Colors.RESET}", "MEDIUM"))
        
        # Check 3: SSH service
        cmd = "systemctl is-active ssh 2>/dev/null"
        code, stdout, stderr = self.run_command(cmd)
        if code == 0 and 'active' in stdout.lower():
            checks.append((f"{Colors.YELLOW}[!] SSH service is running{Colors.RESET}", "MEDIUM"))
        else:
            checks.append((f"{Colors.GREEN}[+] SSH service is not running{Colors.RESET}", "LOW"))
        
        # Check 4: Open ports
        cmd = "netstat -tulpn 2>/dev/null | grep LISTEN | wc -l"
        code, stdout, stderr = self.run_command(cmd)
        if code == 0:
            port_count = int(stdout.strip())
            if port_count > 10:
                checks.append((f"{Colors.YELLOW}[!] {port_count} ports listening{Colors.RESET}", "MEDIUM"))
            else:
                checks.append((f"{Colors.GREEN}[+] {port_count} ports listening{Colors.RESET}", "LOW"))
        
        # Check 5: Updates
        cmd = "apt list --upgradable 2>/dev/null | wc -l"
        code, stdout, stderr = self.run_command(cmd)
        if code == 0:
            updates = int(stdout.strip()) - 1  # Subtract header
            if updates > 0:
                checks.append((f"{Colors.YELLOW}[!] {updates} updates available{Colors.RESET}", "MEDIUM"))
            else:
                checks.append((f"{Colors.GREEN}[+] System is up to date{Colors.RESET}", "LOW"))
        
        # Display checks
        print(f"{Colors.GREEN}[*] Security Checks:{Colors.RESET}")
        for check, severity in checks:
            print(f"  {severity}: {check}")
        
        # Recommendations
        print(f"\n{Colors.CYAN}[*] Recommendations:{Colors.RESET}")
        if self.is_root:
            print(f"  {Colors.YELLOW}• Run as standard user when possible{Colors.RESET}")
        
        print(f"  {Colors.YELLOW}• Enable firewall: sudo ufw enable{Colors.RESET}")
        print(f"  {Colors.YELLOW}• Disable unused services{Colors.RESET}")
        print(f"  {Colors.YELLOW}• Apply security updates regularly{Colors.RESET}")
        print(f"  {Colors.YELLOW}• Use strong passwords{Colors.RESET}")
        print(f"  {Colors.YELLOW}• Enable automatic security updates{Colors.RESET}")
        
        print(f"{Colors.YELLOW}{'─'*60}{Colors.RESET}")
        input(f"\n{Colors.CYAN}[*] Press Enter to continue...{Colors.RESET}")

# ============================================
# MODULE FILE FOR NETWORK SCANNER
# ============================================

def create_network_scanner_module():
    """Create the network scanner module file"""
    module_content = '''import os
import sys
import subprocess
import json
import ipaddress
from datetime import datetime
from typing import Dict, List

class NetworkScanner:
    """Network scanning functionality"""
    
    def __init__(self):
        self.results = {}
    
    def scan_network(self, target: str) -> Dict:
        """Scan a network target"""
        results = {
            'target': target,
            'timestamp': datetime.now().isoformat(),
            'scan_results': {}
        }
        
        # Run nmap scan
        cmd = f"nmap -T4 -A {target}"
        print(f"[*] Running: {cmd}")
        
        try:
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=300)
            results['scan_results']['nmap'] = result.stdout
            
            if result.returncode == 0:
                print("[+] Scan completed successfully")
            else:
                print(f"[!] Scan completed with errors: {result.stderr}")
                
        except subprocess.TimeoutExpired:
            print("[!] Scan timed out after 5 minutes")
            results['scan_results']['error'] = 'Timeout'
        except Exception as e:
            print(f"[!] Error during scan: {e}")
            results['scan_results']['error'] = str(e)
        
        return results
    
    def quick_scan(self, target: str) -> str:
        """Quick network scan"""
        cmd = f"nmap -T4 -F {target}"
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        return result.stdout
    
    def service_scan(self, target: str) -> str:
        """Service version scan"""
        cmd = f"nmap -sV {target}"
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        return result.stdout
    
    def os_scan(self, target: str) -> str:
        """OS detection scan"""
        cmd = f"nmap -O {target}"
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        return result.stdout
'''
    
    module_path = Path("modules/network_scanner.py")
    module_path.parent.mkdir(exist_ok=True)
    
    with open(module_path, 'w') as f:
        f.write(module_content)
    
    print(f"[+] Created network scanner module: {module_path}")

# ============================================
# MAIN EXECUTION
# ============================================

def main():
    """Main function"""
    try:
        # Ensure Kali Linux
        enforce_kali_linux()
        
        # Check dependencies
        check_and_install_dependencies()
        
        # Create necessary directories and modules
        create_network_scanner_module()
        
        # Create and run tool
        tool = AlienTool()
        
        # Check root warning
        tool.check_root_warning()
        
        # Display legal disclaimer
        tool.legal_disclaimer()
        
        # Start main menu
        tool.main_menu()
        
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}[*] Tool interrupted by user{Colors.RESET}")
        sys.exit(0)
    except Exception as e:
        print(f"{Colors.RED}[!] Critical error: {e}{Colors.RESET}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()