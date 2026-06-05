# 🔧 Compiler Copilot

**AI-Powered Debugging & Compiler Analysis Tool with IBM BOB**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![IBM watsonx](https://img.shields.io/badge/AI-IBM%20watsonx-blue)](https://www.ibm.com/watsonx)

A revolutionary compiler debugging and analysis tool that integrates IBM BOB (watsonx AI) with debuggers (GDB/LLDB) and compiler toolchains. Features **autonomous debugging** where AI takes complete control of debugging sessions, analyzes outputs, and provides comprehensive summaries.

## ✨ Key Features

### 🤖 Autonomous Debugging
- **Hands-off debugging**: IBM BOB automatically runs debugging commands
- **AI-driven analysis**: Analyzes each output and decides next steps
- **Comprehensive summaries**: Detailed reports with findings and recommendations
- **Goal-oriented**: Just specify what you want to find, BOB does the rest

### 🐛 Interactive Debugging
- **GDB & LLDB integration**: Full debugger support
- **Natural language commands**: Chat with your debugger
- **Real-time analysis**: IBM BOB explains what's happening
- **Session history**: All debugging sessions saved for review

### 🔬 Compiler Analysis
- **LLVM IR generation**: Generate and analyze intermediate representation
- **Assembly analysis**: Understand compiler output
- **Optimization insights**: See what passes were applied
- **Binary analysis**: nm, objdump, readelf, strings integration

### 🧪 Test Generation
- **AI-powered test cases**: Generate tests from descriptions
- **Bug reproduction**: Create test cases for customer issues
- **Edge case generation**: Comprehensive test coverage

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/CompilerCopilot.git
cd CompilerCopilot

# Run setup
./setup.sh

# Configure environment (interactive wizard)
./configure.sh
```

### Configuration

The interactive configuration wizard will:
- Auto-detect installed tools (GDB, LLDB, Clang, etc.)
- Prompt for IBM watsonx credentials
- Validate your configuration
- Generate `.env` file

Or manually edit `config/.env`:

```bash
# IBM watsonx Configuration
IBM_BOB_API_KEY=your_api_key_here
IBM_BOB_PROJECT_ID=your_project_id_here
IBM_BOB_URL=https://us-south.ml.cloud.ibm.com

# Debugger Configuration
DEBUGGER_TYPE=gdb
GDB_PATH=/usr/bin/gdb
LLDB_PATH=/usr/bin/lldb

# Compiler Configuration
CLANG_PATH=/usr/bin/clang
```

### Usage

```bash
# Start Compiler Copilot
./compiler-copilot.sh

# Or activate virtual environment and run directly
source venv/bin/activate
python -m src.shell.interactive_v2
```

## 📖 Usage Examples

### Autonomous Debugging (Hands-off)

```bash
copilot> autodebug ./myprogram "Find cause of segmentation fault"
```

IBM BOB will:
1. Start the debugger
2. Run the program
3. Analyze the crash
4. Examine memory and registers
5. Identify the root cause
6. Provide fix recommendations

**Output:**
```
🤖 AUTONOMOUS DEBUGGING SESSION STARTED
Session ID: debug_1717567890
Program: ./myprogram
Goal: Find cause of segmentation fault

🔍 Step 1/50: Starting program...
🔍 Step 2/50: Analyzing crash location...
🔍 Step 3/50: Examining pointer values...

✅ Goal achieved!

📋 SUMMARY:
- Segmentation fault at line 15
- NULL pointer dereference
- Pointer 'ptr' never initialized

💡 RECOMMENDATIONS:
1. Initialize ptr: int *ptr = malloc(sizeof(int));
2. Add NULL check before use
3. Free memory after use
```

### Manual Debugging

```bash
copilot> debug ./program
copilot> run
copilot> backtrace
copilot> print variable
```

### Compiler Analysis

```bash
# Generate LLVM IR
copilot> generate ir main.c --opt O2

# Generate assembly
copilot> generate assembly main.c

# Analyze optimization passes
copilot> analyze ir main.c
```

### Binary Analysis

```bash
# Show symbols
copilot> nm ./program

# Disassemble
copilot> objdump ./program

# Show ELF info
copilot> readelf ./program
```

### Natural Language

```bash
copilot> "Why is my program crashing?"
copilot> "Explain this assembly code"
copilot> "Generate a test case for buffer overflow"
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                  User Interface                         │
│            (Interactive Shell / Chat)                   │
└─────────────────┬───────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────┐
│              IBM BOB (watsonx AI)                       │
│    • Command Interpretation                             │
│    • Output Analysis                                    │
│    • Decision Making                                    │
│    • Summary Generation                                 │
└─────────────────┬───────────────────────────────────────┘
                  │
        ┌─────────┴─────────┬─────────────┐
        ▼                   ▼             ▼
┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│  Debuggers   │   │  Compiler    │   │   Binary     │
│  GDB/LLDB    │   │  Clang/LLVM  │   │   Analysis   │
│              │   │              │   │   Tools      │
└──────────────┘   └──────────────┘   └──────────────┘
```

## 📚 Documentation

- **[Quick Start Guide](docs/QUICKSTART.md)** - Get started in 5 minutes
- **[Autonomous Debugging](docs/AUTONOMOUS_DEBUGGING.md)** - Complete guide to hands-off debugging
- **[Architecture](docs/ARCHITECTURE.md)** - System design and components
- **[Flowcharts](docs/FLOWCHART.md)** - Visual system flows
- **[Virtual Environment Guide](docs/VIRTUAL_ENV_GUIDE.md)** - Understanding local execution
- **[Contributing](CONTRIBUTING.md)** - How to contribute
- **[Project Summary](PROJECT_SUMMARY.md)** - Detailed project overview

## 🎯 Use Cases

### 1. Customer Issue Investigation
```bash
# Reproduce customer issue
copilot> generate test "Customer reports crash when input > 1000"

# Debug autonomously
copilot> autodebug ./app "Find why crash occurs with large input"

# Analyze and fix
copilot> suggest fix app.c
```

### 2. Performance Analysis
```bash
# Generate optimized code
copilot> generate ir app.c --opt O3

# Analyze optimizations
copilot> analyze ir app.c

# Compare assembly
copilot> generate assembly app.c --opt O0
copilot> generate assembly app.c --opt O3
```

### 3. Memory Debugging
```bash
# Find memory leaks
copilot> autodebug ./program "Identify memory leak"

# Analyze allocations
copilot> debug ./program
copilot> break malloc
copilot> break free
```

### 4. Crash Analysis
```bash
# Analyze core dump
copilot> analyze crash ./program --core core.dump

# Get AI explanation
copilot> "Explain this crash"
```

## 🔧 Advanced Features

### Session History

All interactions are saved:
```bash
# View session history
cat sessions/session_20260605_120000.md

# View autonomous debugging session
cat sessions/autodebug_debug_1717567890.json
```

### MCP Integration

Model Context Protocol support for advanced tool integration:
```python
# MCP server provides tools to AI
- execute_debugger_command
- analyze_compiler_output
- generate_test_case
```

### Customization

```python
# Adjust autonomous debugging steps
auto_debugger = AutonomousDebugger(
    max_steps=100,  # Increase for complex issues
    debugger_type='lldb'
)
```

## 🛠️ Requirements

### System Requirements
- **OS**: macOS, Linux (Windows WSL)
- **Python**: 3.8 or higher
- **Debugger**: GDB 8.0+ or LLDB 10.0+
- **Compiler**: Clang/LLVM 10.0+

### Python Dependencies
- `prompt_toolkit` - Interactive shell
- `rich` - Beautiful terminal output
- `requests` - API communication
- `python-dotenv` - Environment configuration

### IBM watsonx Account
- IBM Cloud account
- watsonx.ai access
- API key and project ID

## 📦 Project Structure

```
CompilerCopilot/
├── src/
│   ├── debugger/
│   │   ├── gdb_wrapper.py          # GDB integration
│   │   ├── lldb_wrapper.py         # LLDB integration
│   │   └── autonomous_debugger.py  # Autonomous debugging
│   ├── compiler/
│   │   ├── analyzer.py             # Compiler analysis
│   │   └── tools.py                # Binary analysis tools
│   ├── llm/
│   │   └── ibm_bob_client.py       # IBM BOB integration
│   ├── shell/
│   │   └── interactive_v2.py       # Interactive shell
│   └── mcp/
│       └── server.py               # MCP server
├── config/
│   └── env.example                 # Configuration template
├── docs/
│   ├── QUICKSTART.md
│   ├── AUTONOMOUS_DEBUGGING.md
│   ├── ARCHITECTURE.md
│   └── FLOWCHART.md
├── examples/
│   ├── sample_program.c
│   └── workflow_examples.md
├── sessions/                       # Session history storage
├── setup.sh                        # Setup script
├── configure.sh                    # Configuration wizard
├── compiler-copilot.sh            # Main launcher
└── README.md
```

## 🤝 Contributing

We welcome contributions! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### Development Setup

```bash
# Clone repository
git clone https://github.com/yourusername/CompilerCopilot.git
cd CompilerCopilot

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run tests
python -m pytest tests/
```

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **IBM watsonx** - AI-powered analysis and decision making
- **GDB/LLDB** - Powerful debugging capabilities
- **LLVM/Clang** - Compiler infrastructure
- **Open Source Community** - Various tools and libraries

## 📧 Contact

- **Issues**: [GitHub Issues](https://github.com/yourusername/CompilerCopilot/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/CompilerCopilot/discussions)

## 🗺️ Roadmap

- [ ] Multi-threaded debugging support
- [ ] Performance profiling integration
- [ ] Automatic fix application
- [ ] Regression test generation
- [ ] VS Code extension
- [ ] Web interface
- [ ] Docker containerization
- [ ] CI/CD integration examples

## ⭐ Star History

If you find this project useful, please consider giving it a star!

---

**Made with ❤️ by the Compiler Copilot Team**

*Empowering developers with AI-assisted debugging and compiler analysis*