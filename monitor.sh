#!/bin/bash

# ============================================================
# LINUX SYSTEM MONITOR - TERMINAL GUI
# Embedded Linux | ECE 084 | CA-2
# ============================================================

# ---------- COLORS ----------
GREEN='\033[1;32m'
CYAN='\033[1;36m'
WHITE='\033[1;37m'
GRAY='\033[0;37m'
YELLOW='\033[1;33m'
RED='\033[1;31m'
BLUE='\033[1;34m'
RESET='\033[0m'

# ---------- TERMINAL ----------
WIDTH=$(tput cols)
HEIGHT=$(tput lines)

# ---------- DATA ----------
CPU_USAGE="N/A"
CPU_CORES="N/A"
CPU_STATUS="N/A"

MEMORY_USAGE="N/A"
MEMORY_TOTAL="N/A"
MEMORY_STATUS="N/A"

DISK_USAGE="N/A"
DISK_TOTAL="N/A"
DISK_STATUS="N/A"

DOWNLOAD_SPEED="N/A"
UPLOAD_SPEED="N/A"

OUTPUT_TITLE="MONITOR OUTPUT"
OUTPUT_CONTENT="Welcome to Linux System Monitor.

Select a monitoring option from the menu."

SELECTED="1"

# ---------- TERMINAL CONTROL ----------
tput civis

trap 'tput cnorm; clear; exit' EXIT
trap 'refresh_dimensions; render_screen' WINCH

clear

# ============================================================
# BASIC FUNCTIONS
# ============================================================

refresh_dimensions() {
    WIDTH=$(tput cols)
    HEIGHT=$(tput lines)
}

move() {
    tput cup "$1" "$2"
}

put_text() {
    local row=$1
    local col=$2
    local color=$3
    local text=$4

    move "$row" "$col"
    printf "${color}%s${RESET}" "$text"
}

draw_line() {
    local row=$1
    local color=$2

    move "$row" 0
    printf "${color}"
    printf '%*s' "$WIDTH" '' | tr ' ' '─'
    printf "${RESET}"
}

draw_box() {
    local row=$1
    local col=$2
    local box_width=$3
    local box_height=$4
    local color=$5

    if (( box_width < 3 || box_height < 3 )); then
        return
    fi

    printf "${color}"

    # Top
    move "$row" "$col"
    printf "┌"
    printf '%*s' "$((box_width-2))" '' | tr ' ' '─'
    printf "┐"

    # Sides
    for ((i=1; i<box_height-1; i++)); do
        move "$((row+i))" "$col"
        printf "│"

        move "$((row+i))" "$((col+box_width-1))"
        printf "│"
    done

    # Bottom
    move "$((row+box_height-1))" "$col"
    printf "└"
    printf '%*s' "$((box_width-2))" '' | tr ' ' '─'
    printf "┘"

    printf "${RESET}"
}

# ============================================================
# DATA COLLECTION
# ============================================================

get_value() {
    local output="$1"
    local label="$2"

    echo "$output" |
        grep -F "$label" |
        head -n 1 |
        awk -F ':' '{print $2}' |
        xargs
}

refresh_cpu() {
    local output

    output=$(bash scripts/cpu.sh 2>/dev/null)

    CPU_USAGE=$(get_value "$output" "CPU Usage")
    CPU_CORES=$(get_value "$output" "CPU Cores")
    CPU_STATUS=$(get_value "$output" "CPU Status")

    [[ -z "$CPU_USAGE" ]] && CPU_USAGE="N/A"
    [[ -z "$CPU_CORES" ]] && CPU_CORES="N/A"
    [[ -z "$CPU_STATUS" ]] && CPU_STATUS="N/A"
}

refresh_memory() {
    local output

    output=$(bash scripts/memory.sh 2>/dev/null)

    MEMORY_USAGE=$(get_value "$output" "Memory Usage")
    MEMORY_TOTAL=$(get_value "$output" "Total Memory")
    MEMORY_STATUS=$(get_value "$output" "Status")

    [[ -z "$MEMORY_USAGE" ]] && MEMORY_USAGE="N/A"
    [[ -z "$MEMORY_TOTAL" ]] && MEMORY_TOTAL="N/A"
    [[ -z "$MEMORY_STATUS" ]] && MEMORY_STATUS="N/A"
}

refresh_disk() {
    local output

    output=$(bash scripts/disk.sh 2>/dev/null)

    DISK_USAGE=$(get_value "$output" "Disk Usage")
    DISK_TOTAL=$(get_value "$output" "Total Storage")
    DISK_STATUS=$(get_value "$output" "Disk Status")

    [[ -z "$DISK_USAGE" ]] && DISK_USAGE="N/A"
    [[ -z "$DISK_TOTAL" ]] && DISK_TOTAL="N/A"
    [[ -z "$DISK_STATUS" ]] && DISK_STATUS="N/A"
}

refresh_network() {
    local output

    output=$(bash scripts/network.sh 2>/dev/null)

    DOWNLOAD_SPEED=$(get_value "$output" "Download Speed")
    UPLOAD_SPEED=$(get_value "$output" "Upload Speed")

    [[ -z "$DOWNLOAD_SPEED" ]] && DOWNLOAD_SPEED="N/A"
    [[ -z "$UPLOAD_SPEED" ]] && UPLOAD_SPEED="N/A"
}

refresh_dashboard_data() {
    refresh_cpu
    refresh_memory
    refresh_disk
    refresh_network
}

# ============================================================
# HEADER
# ============================================================

draw_header() {
    draw_line 0 "$GREEN"

    local title="LINUX SYSTEM MONITOR"
    local subtitle="EMBEDDED LINUX | CA-2 PROJECT"

    put_text 1 $(( (WIDTH-${#title})/2 )) "$GREEN" "$title"
    put_text 2 $(( (WIDTH-${#subtitle})/2 )) "$CYAN" "$subtitle"

    draw_line 3 "$GREEN"
}

# ============================================================
# DASHBOARD CARDS
# ============================================================

draw_dashboard() {

    local row=5
    local card_width=$(( (WIDTH-5)/4 ))
    local card_height=5

    local x1=1
    local x2=$((x1+card_width+1))
    local x3=$((x2+card_width+1))
    local x4=$((x3+card_width+1))

    # CPU
    draw_box "$row" "$x1" "$card_width" "$card_height" "$CYAN"

    put_text "$((row+1))" "$((x1+2))" "$CYAN" "CPU"
    put_text "$((row+2))" "$((x1+2))" "$WHITE" "Usage: $CPU_USAGE"
    put_text "$((row+3))" "$((x1+2))" "$GREEN" "Cores: $CPU_CORES"

    # MEMORY
    draw_box "$row" "$x2" "$card_width" "$card_height" "$CYAN"

    put_text "$((row+1))" "$((x2+2))" "$CYAN" "MEMORY"
    put_text "$((row+2))" "$((x2+2))" "$WHITE" "Usage: $MEMORY_USAGE"
    put_text "$((row+3))" "$((x2+2))" "$GREEN" "RAM: $MEMORY_TOTAL"

    # DISK
    draw_box "$row" "$x3" "$card_width" "$card_height" "$CYAN"

    put_text "$((row+1))" "$((x3+2))" "$CYAN" "DISK"
    put_text "$((row+2))" "$((x3+2))" "$WHITE" "Usage: $DISK_USAGE"
    put_text "$((row+3))" "$((x3+2))" "$GREEN" "Total: $DISK_TOTAL"

    # NETWORK
    draw_box "$row" "$x4" "$card_width" "$card_height" "$CYAN"

    put_text "$((row+1))" "$((x4+2))" "$CYAN" "NETWORK"
    put_text "$((row+2))" "$((x4+2))" "$WHITE" "Down: $DOWNLOAD_SPEED"
    put_text "$((row+3))" "$((x4+2))" "$WHITE" "Up: $UPLOAD_SPEED"
}

# ============================================================
# MAIN LAYOUT
# ============================================================

draw_main_layout() {

    local top=11
    local bottom=$((HEIGHT-5))
    local box_height=$((bottom-top))

    local menu_width=25
    local project_width=29

    local output_width=$((WIDTH-menu_width-project_width-8))

    local menu_x=1
    local output_x=$((menu_x+menu_width+2))
    local project_x=$((output_x+output_width+2))

    # ---------------- MENU ----------------

    draw_box "$top" "$menu_x" "$menu_width" "$box_height" "$GREEN"

    put_text "$((top+1))" "$((menu_x+2))" "$GREEN" "MONITORING MENU"

    local menu_row=$((top+4))

    if [[ "$SELECTED" == "1" ]]; then
        put_text "$menu_row" "$((menu_x+2))" "$YELLOW" "> [1] CPU MONITOR"
    else
        put_text "$menu_row" "$((menu_x+2))" "$WHITE" "  [1] CPU MONITOR"
    fi

    menu_row=$((menu_row+2))

    if [[ "$SELECTED" == "2" ]]; then
        put_text "$menu_row" "$((menu_x+2))" "$YELLOW" "> [2] MEMORY"
    else
        put_text "$menu_row" "$((menu_x+2))" "$WHITE" "  [2] MEMORY"
    fi

    menu_row=$((menu_row+2))

    if [[ "$SELECTED" == "3" ]]; then
        put_text "$menu_row" "$((menu_x+2))" "$YELLOW" "> [3] DISK"
    else
        put_text "$menu_row" "$((menu_x+2))" "$WHITE" "  [3] DISK"
    fi

    menu_row=$((menu_row+2))

    if [[ "$SELECTED" == "4" ]]; then
        put_text "$menu_row" "$((menu_x+2))" "$YELLOW" "> [4] NETWORK"
    else
        put_text "$menu_row" "$((menu_x+2))" "$WHITE" "  [4] NETWORK"
    fi

    menu_row=$((menu_row+2))

    if [[ "$SELECTED" == "5" ]]; then
        put_text "$menu_row" "$((menu_x+2))" "$YELLOW" "> [5] PROCESSES"
    else
        put_text "$menu_row" "$((menu_x+2))" "$WHITE" "  [5] PROCESSES"
    fi

    menu_row=$((menu_row+2))

    if [[ "$SELECTED" == "6" ]]; then
        put_text "$menu_row" "$((menu_x+2))" "$YELLOW" "> [6] SYSTEM INFO"
    else
        put_text "$menu_row" "$((menu_x+2))" "$WHITE" "  [6] SYSTEM INFO"
    fi

    put_text "$((bottom-2))" "$((menu_x+2))" "$RED" "[Q] EXIT"

    # ---------------- OUTPUT ----------------

    draw_box "$top" "$output_x" "$output_width" "$box_height" "$CYAN"

    put_text "$((top+1))" "$((output_x+2))" "$CYAN" "$OUTPUT_TITLE"

    display_output "$top" "$output_x" "$output_width" "$box_height"

    # ---------------- PROJECT INFORMATION ----------------

    draw_box "$top" "$project_x" "$project_width" "$box_height" "$YELLOW"

    put_text "$((top+1))" "$((project_x+2))" "$YELLOW" "PROJECT INFORMATION"

    put_text "$((top+4))" "$((project_x+2))" "$WHITE" "Course:"
    put_text "$((top+5))" "$((project_x+2))" "$GRAY" "ECE 084"

    put_text "$((top+7))" "$((project_x+2))" "$WHITE" "Project:"
    put_text "$((top+8))" "$((project_x+2))" "$GRAY" "Linux System Monitor"

    put_text "$((top+10))" "$((project_x+2))" "$WHITE" "Submitted To:"
    put_text "$((top+11))" "$((project_x+2))" "$GRAY" "Dr. Swapnil"
    put_text "$((top+12))" "$((project_x+2))" "$GRAY" "Bagwari"

    put_text "$((top+14))" "$((project_x+2))" "$WHITE" "Assessment:"
    put_text "$((top+15))" "$((project_x+2))" "$GRAY" "CA-2"
}

# ============================================================
# OUTPUT PANEL
# ============================================================

display_output() {

    local top=$1
    local col=$2
    local width=$3
    local height=$4

    local start_row=$((top+3))
    local max_rows=$((height-5))
    local max_chars=$((width-5))

    local current_row=$start_row

    while IFS= read -r line; do

        if (( current_row >= start_row+max_rows )); then
            break
        fi

        # Remove carriage returns
        line=${line//$'\r'/}

        # Limit line length to fit panel
        if (( ${#line} > max_chars )); then
            line="${line:0:max_chars}"
        fi

        put_text "$current_row" "$((col+2))" "$WHITE" "$line"

        current_row=$((current_row+1))

    done <<< "$OUTPUT_CONTENT"
}

# ============================================================
# FOOTER
# ============================================================

draw_footer() {

    local row=$((HEIGHT-3))

    draw_line "$row" "$GREEN"

    local footer="[1-6] Select Monitor     [Q] Quit     [AUTO REFRESH]"
    put_text "$((row+1))" $(( (WIDTH-${#footer})/2 )) "$WHITE" "$footer"

    draw_line "$((row+2))" "$GREEN"
}

# ============================================================
# SCREEN
# ============================================================

render_screen() {

    clear

    draw_header
    draw_dashboard
    draw_main_layout
    draw_footer

    move "$((HEIGHT-1))" 0
    printf "${WHITE}Select option: ${RESET}"
}

# ============================================================
# MONITORING FUNCTIONS
# ============================================================

show_cpu() {
    OUTPUT_TITLE="CPU MONITOR"
    OUTPUT_CONTENT=$(bash scripts/cpu.sh 2>&1)
}

show_memory() {
    OUTPUT_TITLE="MEMORY MONITOR"
    OUTPUT_CONTENT=$(bash scripts/memory.sh 2>&1)
}

show_disk() {
    OUTPUT_TITLE="DISK MONITOR"
    OUTPUT_CONTENT=$(bash scripts/disk.sh 2>&1)
}

show_network() {
    OUTPUT_TITLE="NETWORK MONITOR"
    OUTPUT_CONTENT=$(bash scripts/network.sh 2>&1)
}

show_processes() {
    OUTPUT_TITLE="PROCESS MONITOR"
    OUTPUT_CONTENT=$(bash scripts/processes.sh 2>&1)
}

show_system() {
    OUTPUT_TITLE="SYSTEM INFORMATION"
    OUTPUT_CONTENT=$(bash scripts/system.sh 2>&1)
}

# ============================================================
# MENU ACTION
# ============================================================

handle_selection() {

    case "$1" in
        1)
            SELECTED="1"
            show_cpu
            ;;
        2)
            SELECTED="2"
            show_memory
            ;;
        3)
            SELECTED="3"
            show_disk
            ;;
        4)
            SELECTED="4"
            show_network
            ;;
        5)
            SELECTED="5"
            show_processes
            ;;
        6)
            SELECTED="6"
            show_system
            ;;
        q|Q)
            exit
            ;;
    esac
}

# ============================================================
# MAIN LOOP
# ============================================================

refresh_dashboard_data
render_screen

while true; do

    # Wait for input, automatically refresh every 10 seconds
    if read -r -t 10 choice; then

        case "$choice" in
            1|2|3|4|5|6)
                handle_selection "$choice"
                refresh_dashboard_data
                render_screen
                ;;
            q|Q)
                exit
                ;;
            *)
                render_screen
                ;;
        esac

    else

        # Timeout: refresh live dashboard
        refresh_dashboard_data
        render_screen

    fi

done
