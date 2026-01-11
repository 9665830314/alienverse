#!/usr/bin/env python3
"""
Test script for ALIEN Tool
"""

print("="*60)
print("ALIEN Tool Test")
print("="*60)

# Test basic functionality
import sys
print(f"Python version: {sys.version}")

# Test imports
try:
    import colorama
    print("✓ colorama imported")
except ImportError:
    print("✗ colorama not found")

try:
    import netifaces
    print("✓ netifaces imported")
except ImportError:
    print("✗ netifaces not found")

# Test system tools
import subprocess

tools = ['nmap', 'tcpdump', 'aircrack-ng', 'wireshark']
print("\nChecking system tools:")
for tool in tools:
    result = subprocess.run(['which', tool], capture_output=True, text=True)
    if result.returncode == 0:
        print(f"✓ {tool}")
    else:
        print(f"✗ {tool}")

print("\n" + "="*60)
print("Test complete. Run 'sudo python3 alien.py' to start the tool.")