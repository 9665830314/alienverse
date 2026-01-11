#!/bin/bash
# ALIEN Tool Installer for Kali Linux
# Run with: sudo ./install.sh

echo "╔═══════════════════════════════════════════════════════╗"
echo "║        ALIEN Tool Installer v3.0                     ║"
echo "║        Kali Linux Exclusive                          ║"
echo "╚═══════════════════════════════════════════════════════╝"
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo "❌ Please run as root: sudo ./install.sh"
    exit 1
fi

# Check if Kali Linux
if ! grep -qi "kali" /etc/os-release; then
    echo "⚠️  Warning: This tool is optimized for Kali Linux"
    echo "   Some features may not work on other distributions"
    read -p "Continue anyway? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

echo "📦 Updating package database..."
apt update -y

echo ""
echo "🔧 Installing Python dependencies..."
pip3 install colorama netifaces

echo ""
echo "🛠️  Installing security tools (this may take a while)..."
echo ""

# Essential tools
echo "[*] Installing network tools..."
apt install -y nmap tcpdump wireshark tshark netdiscover arp-scan

echo "[*] Installing wireless tools..."
apt install -y aircrack-ng wireless-tools wpasupplicant macchanger

echo "[*] Installing web testing tools..."
apt install -y nikto gobuster dirb sqlmap wpscan whatweb sslscan

echo "[*] Installing password tools..."
apt install -y hydra john hashcat

echo "[*] Installing exploitation tools..."
apt install -y metasploit-framework exploitdb searchsploit

echo "[*] Installing general utilities..."
apt install -y netcat-traditional curl wget git python3 python3-pip

echo ""
echo "🎯 Setting up directories..."
mkdir -p modules logs results

echo ""
echo "🔒 Setting permissions..."
chmod +x alien.py
chmod +x install.sh

echo ""
echo "✅ Installation complete!"
echo ""
echo "═══════════════════════════════════════════════════════"
echo "⚠️  LEGAL DISCLAIMER:"
echo "   This tool is for EDUCATIONAL PURPOSES ONLY."
echo "   Only use on networks you OWN or have PERMISSION to test."
echo "═══════════════════════════════════════════════════════"
echo ""
echo "🚀 To start the tool:"
echo "   sudo python3 alien.py"
echo ""