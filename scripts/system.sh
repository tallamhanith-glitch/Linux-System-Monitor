#!/bin/bash

# Get system information
hostname=$(hostname)
os=$(grep PRETTY_NAME /etc/os-release | cut -d '"' -f2)
kernel=$(uname -r)
uptime=$(uptime -p)
user=$(whoami)

echo
echo "========================================"
echo "         SYSTEM INFORMATION"
echo "========================================"

printf "  Hostname       : %s\n" "$hostname"
printf "  Operating System: %s\n" "$os"
printf "  Kernel Version  : %s\n" "$kernel"
printf "  System Uptime   : %s\n" "$uptime"
printf "  Current User    : %s\n" "$user"

echo "========================================"
echo
