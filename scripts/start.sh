#!/bin/bash

# JobTracker Master Start Script
# This script provides options to start individual services or all services at once

SCRIPT_DIR="$(dirname "$0")"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

print_header() {
    echo -e "${BLUE}╔══════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║         JobTracker Services          ║${NC}"
    echo -e "${BLUE}╚══════════════════════════════════════╝${NC}"
    echo ""
}

print_service_info() {
    echo -e "${GREEN}Available Services:${NC}"
    echo -e "  ${YELLOW}1.${NC} backend      - JobTracker .NET API (http://localhost:5000)"
    echo -e "  ${YELLOW}2.${NC} frontend     - React Client (http://localhost:5173)"
    echo -e "  ${YELLOW}3.${NC} candidate    - CandidateRepresenter.Bot (http://localhost:8000)"
    echo -e "  ${YELLOW}4.${NC} applier      - JobApplier.Bot RabbitMQ Consumer"
    echo -e "  ${YELLOW}5.${NC} ingestor     - JobIngestor.JobUp Scheduler"
    echo -e "  ${YELLOW}6.${NC} mock         - FormMocks Test Server (http://127.0.0.1:5000)"
    echo ""
    echo -e "${GREEN}Batch Options:${NC}"
    echo -e "  ${YELLOW}core${NC}         - Start backend + frontend"
    echo -e "  ${YELLOW}bots${NC}         - Start candidate + applier bots"
    echo -e "  ${YELLOW}all${NC}          - Start all services"
    echo -e "  ${YELLOW}dev${NC}          - Start development stack (core + mock)"
    echo ""
}

start_service() {
    local service=$1
    local script_path=$2
    local description=$3
    
    echo -e "${CYAN}🚀 Starting $description...${NC}"
    
    if [ -f "$PROJECT_ROOT/$script_path/start.sh" ]; then
        # Start service in background with output redirection
        "$PROJECT_ROOT/$script_path/start.sh" > "/tmp/jobtracker-$service.log" 2>&1 &
        local pid=$!
        echo -e "${GREEN}✅ $description started (PID: $pid)${NC}"
        echo -e "   📋 Logs: tail -f /tmp/jobtracker-$service.log"
        sleep 2
    else
        echo -e "${RED}❌ Script not found: $script_path/start.sh${NC}"
        return 1
    fi
}

start_service_foreground() {
    local service=$1
    local script_path=$2
    local description=$3
    
    echo -e "${CYAN}🚀 Starting $description...${NC}"
    
    if [ -f "$PROJECT_ROOT/$script_path/start.sh" ]; then
        exec "$PROJECT_ROOT/$script_path/start.sh"
    else
        echo -e "${RED}❌ Script not found: $script_path/start.sh${NC}"
        return 1
    fi
}

show_usage() {
    echo "Usage: $0 [service]"
    echo ""
    echo "Examples:"
    echo "  $0                    # Interactive mode"
    echo "  $0 backend            # Start backend only"
    echo "  $0 all                # Start all services"
    echo "  $0 core               # Start backend + frontend"
    echo "  $0 dev                # Start development stack"
    echo ""
}

# Main script logic
case "$1" in
    "backend"|"1")
        print_header
        start_service_foreground "backend" "JobTracker" "JobTracker Backend API"
        ;;
    "frontend"|"2")
        print_header
        start_service_foreground "frontend" "JobTracker.Client" "JobTracker Frontend"
        ;;
    "candidate"|"3")
        print_header
        start_service_foreground "candidate" "CandidateRepresenter.Bot" "CandidateRepresenter.Bot"
        ;;
    "applier"|"4")
        print_header
        start_service_foreground "applier" "JobApplier.Bot" "JobApplier.Bot"
        ;;
    "ingestor"|"5")
        print_header
        start_service_foreground "ingestor" "JobIngestor.JobUp" "JobIngestor.JobUp"
        ;;
    "mock"|"6")
        print_header
        start_service_foreground "mock" "FormMocks/JobUpEasyApply" "FormMocks Test Server"
        ;;
    "core")
        print_header
        echo -e "${PURPLE}🚀 Starting Core Services (Backend + Frontend)...${NC}"
        echo ""
        start_service "backend" "JobTracker" "JobTracker Backend API"
        start_service "frontend" "JobTracker.Client" "JobTracker Frontend"
        echo ""
        echo -e "${GREEN}✅ Core services started!${NC}"
        echo -e "   🌐 Frontend: http://localhost:5173"
        echo -e "   🌐 Backend API: http://localhost:5000"
        echo ""
        echo "Press Ctrl+C to stop all services"
        wait
        ;;
    "bots")
        print_header
        echo -e "${PURPLE}🤖 Starting Bot Services...${NC}"
        echo ""
        start_service "candidate" "CandidateRepresenter.Bot" "CandidateRepresenter.Bot"
        start_service "applier" "JobApplier.Bot" "JobApplier.Bot"
        echo ""
        echo -e "${GREEN}✅ Bot services started!${NC}"
        echo -e "   🌐 CandidateRepresenter: http://localhost:8000"
        echo ""
        echo "Press Ctrl+C to stop all services"
        wait
        ;;
    "dev")
        print_header
        echo -e "${PURPLE}🔧 Starting Development Stack...${NC}"
        echo ""
        start_service "backend" "JobTracker" "JobTracker Backend API"
        start_service "frontend" "JobTracker.Client" "JobTracker Frontend"
        start_service "mock" "FormMocks/JobUpEasyApply" "FormMocks Test Server"
        echo ""
        echo -e "${GREEN}✅ Development stack started!${NC}"
        echo -e "   🌐 Frontend: http://localhost:5173"
        echo -e "   🌐 Backend API: http://localhost:5000"
        echo -e "   🌐 Form Mock: http://127.0.0.1:5000"
        echo ""
        echo "Press Ctrl+C to stop all services"
        wait
        ;;
    "all")
        print_header
        echo -e "${PURPLE}🚀 Starting All Services...${NC}"
        echo ""
        start_service "backend" "JobTracker" "JobTracker Backend API"
        start_service "frontend" "JobTracker.Client" "JobTracker Frontend"
        start_service "candidate" "CandidateRepresenter.Bot" "CandidateRepresenter.Bot"
        start_service "applier" "JobApplier.Bot" "JobApplier.Bot"
        start_service "ingestor" "JobIngestor.JobUp" "JobIngestor.JobUp"
        start_service "mock" "FormMocks/JobUpEasyApply" "FormMocks Test Server"
        echo ""
        echo -e "${GREEN}✅ All services started!${NC}"
        echo -e "   🌐 Frontend: http://localhost:5173"
        echo -e "   🌐 Backend API: http://localhost:5000"
        echo -e "   🌐 CandidateRepresenter: http://localhost:8000"
        echo -e "   🌐 Form Mock: http://127.0.0.1:5000"
        echo ""
        echo "Press Ctrl+C to stop all services"
        wait
        ;;
    "-h"|"--help"|"help")
        print_header
        print_service_info
        show_usage
        ;;
    "")
        # Interactive mode
        print_header
        print_service_info
        
        echo -e "${CYAN}What would you like to start?${NC}"
        read -p "Enter your choice: " choice
        
        case "$choice" in
            "1"|"backend")
                start_service_foreground "backend" "JobTracker" "JobTracker Backend API"
                ;;
            "2"|"frontend")
                start_service_foreground "frontend" "JobTracker.Client" "JobTracker Frontend"
                ;;
            "3"|"candidate")
                start_service_foreground "candidate" "CandidateRepresenter.Bot" "CandidateRepresenter.Bot"
                ;;
            "4"|"applier")
                start_service_foreground "applier" "JobApplier.Bot" "JobApplier.Bot"
                ;;
            "5"|"ingestor")
                start_service_foreground "ingestor" "JobIngestor.JobUp" "JobIngestor.JobUp"
                ;;
            "6"|"mock")
                start_service_foreground "mock" "FormMocks/JobUpEasyApply" "FormMocks Test Server"
                ;;
            "core")
                exec "$0" "core"
                ;;
            "bots")
                exec "$0" "bots"
                ;;
            "all")
                exec "$0" "all"
                ;;
            "dev")
                exec "$0" "dev"
                ;;
            *)
                echo -e "${RED}❌ Invalid choice: $choice${NC}"
                exit 1
                ;;
        esac
        ;;
    *)
        echo -e "${RED}❌ Unknown service: $1${NC}"
        show_usage
        exit 1
        ;;
esac