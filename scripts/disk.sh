#!/bin/bash

# Get disk information for the root filesystem
disk_info=$(df -h / | awk 'NR==2 {print $1, $2, $3, $4, $5}')

# Store the information in variables
read -r filesystem total used available usage <<< "$disk_info"

# Remove the percentage symbol
usage=${usage%\%}

# Display disk monitor
echo
echo "========================================"
echo "             DISK MONITOR"
echo "========================================"

printf "  Filesystem         : %s\n" "$filesystem"
printf "  Total Storage      : %s\n" "$total"
printf "  Used Storage       : %s\n" "$used"
printf "  Available Storage   : %s\n" "$available"
printf "  Disk Usage         : %s%%\n" "$usage"

echo "----------------------------------------"

# Check disk usage
if [ "$usage" -ge 80 ]; then
    printf "  Disk Status        : HIGH USAGE!\n"
else
    printf "  Disk Status        : NORMAL\n"
fi

echo "========================================"
echo
