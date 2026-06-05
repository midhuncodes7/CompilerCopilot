#!/bin/bash

# Compiler Copilot Configuration Wizard
# Interactive shell-based UI for setting up environment parameters

set -e

# Colors for better UI
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Configuration file path
CONFIG_FILE="config/.env"
CONFIG_EXAMPLE="config/env.example"

# Clear screen and show banner
clear
echo -e "${CYAN}"
cat << "EOF"
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║         🔧 Compiler Copilot Configuration Wizard         ║
║                                                           ║
║              Powered by IBM BOB 🤖                       ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
EOF
echo -e "${NC}"

echo -e "${YELLOW}This wizard will help you configure Compiler Copilot.${NC}"
echo -e "${YELLOW}Press Enter to use default values shown in [brackets].${NC}\n"

# Function to prompt for input with default
prompt_with_default() {
    local prompt="$1"
    local default="$2"
    local var_name="$3"
    local is_required="$4"
    
    while true; do
        echo -e -n "${BLUE}${prompt}${NC}"
        if [ -n "$default" ]; then
            echo -e -n " ${GREEN}[${default}]${NC}: "
        else
            echo -e -n ": "
        fi
        
        read -r input
        
        # Use default if input is empty
        if [ -z "$input" ]; then
            input="$default"
        fi
        
        # Check if required field is empty
        if [ "$is_required" = "true" ] && [ -z "$input" ]; then
            echo -e "${RED}✗ This field is required!${NC}\n"
            continue
        fi
        
        eval "$var_name='$input'"
        break
    done
}

# Function to detect tool path
detect_tool() {
    local tool="$1"
    which "$tool" 2>/dev/null || echo ""
}

# Function to validate path
validate_path() {
    local path="$1"
    if [ -f "$path" ] || [ -d "$path" ]; then
        return 0
    else
        return 1
    fi
}

echo -e "${CYAN}═══════════════════════════════════════════════════════════${NC}"
echo -e "${CYAN}  SECTION 1: IBM BOB Configuration (Required)${NC}"
echo -e "${CYAN}═══════════════════════════════════════════════════════════${NC}\n"

prompt_with_default "IBM BOB API Key" "" "IBM_BOB_API_KEY" "true"
prompt_with_default "IBM BOB Project ID" "" "IBM_BOB_PROJECT_ID" "true"
prompt_with_default "IBM BOB Endpoint" "https://us-south.ml.cloud.ibm.com" "IBM_BOB_ENDPOINT" "false"
prompt_with_default "IBM BOB Model" "ibm/granite-13b-chat-v2" "IBM_BOB_MODEL" "false"

echo -e "\n${CYAN}═══════════════════════════════════════════════════════════${NC}"
echo -e "${CYAN}  SECTION 2: Debugger Configuration${NC}"
echo -e "${CYAN}═══════════════════════════════════════════════════════════${NC}\n"

# Detect debuggers
GDB_DEFAULT=$(detect_tool gdb)
LLDB_DEFAULT=$(detect_tool lldb)

if [ -n "$GDB_DEFAULT" ]; then
    echo -e "${GREEN}✓ GDB detected at: $GDB_DEFAULT${NC}"
    DEBUGGER_TYPE_DEFAULT="gdb"
elif [ -n "$LLDB_DEFAULT" ]; then
    echo -e "${GREEN}✓ LLDB detected at: $LLDB_DEFAULT${NC}"
    DEBUGGER_TYPE_DEFAULT="lldb"
else
    echo -e "${YELLOW}⚠ No debugger detected. Please install GDB or LLDB.${NC}"
    DEBUGGER_TYPE_DEFAULT="gdb"
fi

prompt_with_default "Debugger Type (gdb/lldb)" "$DEBUGGER_TYPE_DEFAULT" "DEBUGGER_TYPE" "false"
prompt_with_default "GDB Path" "$GDB_DEFAULT" "DEBUGGER_PATH" "false"
prompt_with_default "LLDB Path" "$LLDB_DEFAULT" "LLDB_PATH" "false"

echo -e "\n${CYAN}═══════════════════════════════════════════════════════════${NC}"
echo -e "${CYAN}  SECTION 3: Compiler Toolchain${NC}"
echo -e "${CYAN}═══════════════════════════════════════════════════════════${NC}\n"

# Detect compiler tools
CLANG_DEFAULT=$(detect_tool clang)
CLANGXX_DEFAULT=$(detect_tool clang++)
OPT_DEFAULT=$(detect_tool opt)

if [ -n "$CLANG_DEFAULT" ]; then
    echo -e "${GREEN}✓ Clang detected at: $CLANG_DEFAULT${NC}"
fi

prompt_with_default "Clang Path" "$CLANG_DEFAULT" "CLANG_PATH" "false"
prompt_with_default "Clang++ Path" "$CLANGXX_DEFAULT" "CLANGXX_PATH" "false"
prompt_with_default "LLVM Path" "/usr/lib/llvm-14" "LLVM_PATH" "false"
prompt_with_default "LLVM opt Path" "$OPT_DEFAULT" "LLVM_OPT_PATH" "false"
prompt_with_default "LLVM dis Path" "$(detect_tool llvm-dis)" "LLVM_DIS_PATH" "false"
prompt_with_default "LLVM as Path" "$(detect_tool llvm-as)" "LLVM_AS_PATH" "false"

echo -e "\n${CYAN}═══════════════════════════════════════════════════════════${NC}"
echo -e "${CYAN}  SECTION 4: Binary Analysis Tools${NC}"
echo -e "${CYAN}═══════════════════════════════════════════════════════════${NC}\n"

# Detect binary tools
NM_DEFAULT=$(detect_tool nm)
OBJDUMP_DEFAULT=$(detect_tool objdump)
READELF_DEFAULT=$(detect_tool readelf)
STRINGS_DEFAULT=$(detect_tool strings)

if [ -n "$NM_DEFAULT" ]; then
    echo -e "${GREEN}✓ Binary tools detected${NC}"
fi

prompt_with_default "nm Path" "$NM_DEFAULT" "NM_PATH" "false"
prompt_with_default "objdump Path" "$OBJDUMP_DEFAULT" "OBJDUMP_PATH" "false"
prompt_with_default "readelf Path" "$READELF_DEFAULT" "READELF_PATH" "false"
prompt_with_default "strings Path" "$STRINGS_DEFAULT" "STRINGS_PATH" "false"

echo -e "\n${CYAN}═══════════════════════════════════════════════════════════${NC}"
echo -e "${CYAN}  SECTION 5: Repository Configuration${NC}"
echo -e "${CYAN}═══════════════════════════════════════════════════════════${NC}\n"

prompt_with_default "Repository Path" "$(pwd)" "REPO_PATH" "false"
prompt_with_default "Source Directory" "src" "SOURCE_DIR" "false"
prompt_with_default "Build Directory" "build" "BUILD_DIR" "false"

echo -e "\n${CYAN}═══════════════════════════════════════════════════════════${NC}"
echo -e "${CYAN}  SECTION 6: Advanced Settings${NC}"
echo -e "${CYAN}═══════════════════════════════════════════════════════════${NC}\n"

prompt_with_default "Log Level (DEBUG/INFO/WARNING/ERROR)" "INFO" "LOG_LEVEL" "false"
prompt_with_default "Debugger Timeout (seconds)" "300" "DEBUGGER_TIMEOUT" "false"
prompt_with_default "Compiler Timeout (seconds)" "120" "COMPILER_TIMEOUT" "false"
prompt_with_default "LLM Timeout (seconds)" "60" "LLM_TIMEOUT" "false"

# Generate configuration file
echo -e "\n${CYAN}═══════════════════════════════════════════════════════════${NC}"
echo -e "${CYAN}  Generating Configuration File...${NC}"
echo -e "${CYAN}═══════════════════════════════════════════════════════════${NC}\n"

# Create config directory if it doesn't exist
mkdir -p config

# Write configuration
cat > "$CONFIG_FILE" << EOF
# Compiler Copilot Configuration
# Generated by configure.sh on $(date)

# IBM BOB Configuration (Required)
IBM_BOB_API_KEY=$IBM_BOB_API_KEY
IBM_BOB_PROJECT_ID=$IBM_BOB_PROJECT_ID
IBM_BOB_ENDPOINT=$IBM_BOB_ENDPOINT
IBM_BOB_MODEL=$IBM_BOB_MODEL

# Debugger Configuration
DEBUGGER_PATH=$DEBUGGER_PATH
DEBUGGER_TYPE=$DEBUGGER_TYPE
LLDB_PATH=$LLDB_PATH
DBX_PATH=/usr/bin/dbx

# Compiler Toolchain
CLANG_PATH=$CLANG_PATH
CLANGXX_PATH=$CLANGXX_PATH
LLVM_PATH=$LLVM_PATH
LLVM_OPT_PATH=$LLVM_OPT_PATH
LLVM_DIS_PATH=$LLVM_DIS_PATH
LLVM_AS_PATH=$LLVM_AS_PATH

# Binary Analysis Tools
NM_PATH=$NM_PATH
OBJDUMP_PATH=$OBJDUMP_PATH
READELF_PATH=$READELF_PATH
STRINGS_PATH=$STRINGS_PATH

# Repository Configuration
REPO_PATH=$REPO_PATH
SOURCE_DIR=$SOURCE_DIR
BUILD_DIR=$BUILD_DIR

# MCP Server Configuration
MCP_SERVER_HOST=localhost
MCP_SERVER_PORT=8765
MCP_ENABLE_LOGGING=true

# Logging Configuration
LOG_LEVEL=$LOG_LEVEL
LOG_DIR=logs
LOG_FILE=compiler-copilot.log

# Feature Flags
ENABLE_AUTO_FIX=true
ENABLE_TEST_GENERATION=true
ENABLE_IR_ANALYSIS=true
ENABLE_ASSEMBLY_ANALYSIS=true
MAX_DEBUGGING_ITERATIONS=10

# Timeout Configuration (in seconds)
DEBUGGER_TIMEOUT=$DEBUGGER_TIMEOUT
COMPILER_TIMEOUT=$COMPILER_TIMEOUT
LLM_TIMEOUT=$LLM_TIMEOUT
EOF

echo -e "${GREEN}✓ Configuration file created: $CONFIG_FILE${NC}\n"

# Validate configuration
echo -e "${CYAN}═══════════════════════════════════════════════════════════${NC}"
echo -e "${CYAN}  Validating Configuration...${NC}"
echo -e "${CYAN}═══════════════════════════════════════════════════════════${NC}\n"

VALIDATION_PASSED=true

# Check IBM BOB credentials
if [ -z "$IBM_BOB_API_KEY" ] || [ -z "$IBM_BOB_PROJECT_ID" ]; then
    echo -e "${RED}✗ IBM BOB credentials are required!${NC}"
    VALIDATION_PASSED=false
else
    echo -e "${GREEN}✓ IBM BOB credentials configured${NC}"
fi

# Check debugger
if [ -n "$DEBUGGER_PATH" ] && [ -f "$DEBUGGER_PATH" ]; then
    echo -e "${GREEN}✓ Debugger found: $DEBUGGER_PATH${NC}"
elif [ -n "$DEBUGGER_PATH" ]; then
    echo -e "${YELLOW}⚠ Debugger not found at: $DEBUGGER_PATH${NC}"
fi

# Check compiler
if [ -n "$CLANG_PATH" ] && [ -f "$CLANG_PATH" ]; then
    echo -e "${GREEN}✓ Clang found: $CLANG_PATH${NC}"
elif [ -n "$CLANG_PATH" ]; then
    echo -e "${YELLOW}⚠ Clang not found at: $CLANG_PATH${NC}"
fi

echo ""

if [ "$VALIDATION_PASSED" = true ]; then
    echo -e "${GREEN}╔═══════════════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║                                                           ║${NC}"
    echo -e "${GREEN}║              ✓ Configuration Complete!                   ║${NC}"
    echo -e "${GREEN}║                                                           ║${NC}"
    echo -e "${GREEN}╚═══════════════════════════════════════════════════════════╝${NC}\n"
    
    echo -e "${CYAN}Next steps:${NC}"
    echo -e "  1. Review configuration: ${YELLOW}cat $CONFIG_FILE${NC}"
    echo -e "  2. Run setup: ${YELLOW}./setup.sh${NC}"
    echo -e "  3. Start Compiler Copilot: ${YELLOW}./compiler-copilot.sh${NC}\n"
else
    echo -e "${RED}╔═══════════════════════════════════════════════════════════╗${NC}"
    echo -e "${RED}║                                                           ║${NC}"
    echo -e "${RED}║         ⚠ Configuration Incomplete                       ║${NC}"
    echo -e "${RED}║                                                           ║${NC}"
    echo -e "${RED}╚═══════════════════════════════════════════════════════════╝${NC}\n"
    
    echo -e "${YELLOW}Please fix the issues above and run ./configure.sh again.${NC}\n"
fi

# Made with Bob
