#!/bin/bash

# Get memory information
read total used available < <(free -h | awk '/Mem:/ {print $2, $3, $7}')

# Calculate memory usage percentage
total_memory=$(free | awk '/Mem:/ {print $2}')
used_memory=$(free | awk '/Mem:/ {print $3}')

memory_usage=$((used_memory * 100 / total_memory))

# Display dashboard
echo
echo "========================================"
echo "          MEMORY MONITOR"
echo "========================================"

printf "  Total Memory      : %s\n" "$total"
printf "  Used Memory       : %s\n" "$used"
printf "  Available Memory  : %s\n" "$available"

echo "----------------------------------------"

printf "  Memory Usage      : %s%%\n" "$memory_usage"

echo "----------------------------------------"

# Check memory status
if [ "$memory_usage" -ge 80 ]; then
    echo "  Status            : HIGH USAGE!"
else
    echo "  Status            : NORMAL"
fi

echo "========================================"
echo
