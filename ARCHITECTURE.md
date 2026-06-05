# Compiler Copilot - Architecture Documentation

## Overview

Compiler Copilot is an AI-powered debugging and compiler analysis tool that integrates debuggers (GDB, LLDB, DBX), compiler toolchains (Clang/LLVM), and Large Language Models to provide intelligent assistance for compiler development and debugging tasks.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    User Interface Layer                      │
│  ┌────────────────────────────────────────────────────────┐ │
│  │         Interactive Shell (Rich Terminal UI)           │ │
│  │  - Command interpretation                              │ │
│  │  - Natural language processing                         │ │
│  │  - Syntax highlighting                                 │ │
│  │  - Auto-completion                                     │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   MCP Integration Layer                      │
│  ┌────────────────────────────────────────────────────────┐ │
│  │              MCP Server (Model Context Protocol)       │ │
│  │  - Tool registration and discovery                     │ │
│  │  - Request/response handling                           │ │
│  │  - Context management                                  │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        ▼                   ▼                   ▼
┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│   Debugger   │   │   Compiler   │   │     LLM      │
│   Module     │   │   Module     │   │   Module     │
└──────────────┘   └──────────────┘   └──────────────┘
        │                   │                   │
        ▼                   ▼                   ▼
┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│ GDB Wrapper  │   │ IR Generator │   │  IBM watsonx │
│ LLDB Wrapper │   │ ASM Generator│   │   OpenAI     │
│ DBX Wrapper  │   │ Pass Analyzer│   │  Anthropic   │
└──────────────┘   └──────────────┘   └──────────────┘
        │                   │                   │
        ▼                   ▼                   ▼
┌──────────────────────────────────────────────────────┐
│              External Tools & Services                │
│  - GDB/LLDB/DBX                                      │
│  - Clang/LLVM toolchain                              │
│  - LLM APIs                                          │
└──────────────────────────────────────────────────────┘
```

## Component Details

### 1. Interactive Shell (`src/shell/interactive.py`)

**Purpose:** Provides the main user interface for interacting with the tool.

**Key Features:**
- Rich terminal UI with syntax highlighting
- Command history and auto-completion
- Natural language command interpretation
- Context-aware suggestions
- Real-time status display

**Technologies:**
- `prompt_toolkit`: Interactive command-line interface
- `rich`: Terminal formatting and display
- `asyncio`: Asynchronous command execution

### 2. MCP Server (`src/mcp/server.py`)

**Purpose:** Implements the Model Context Protocol for tool integration.

**Key Features:**
- Tool registration and discovery
- Standardized request/response handling
- Context management across sessions
- Async tool execution

**Tools Provided:**
- `start_debug_session`: Initialize debugger
- `execute_debug_command`: Run debugger commands
- `analyze_crash`: Analyze core dumps
- `generate_ir`: Generate LLVM IR
- `generate_assembly`: Generate assembly code
- `analyze_ir`: Analyze IR transformations
- `identify_optimization_pass`: Find responsible passes
- `generate_test_case`: Create reproducible tests
- `suggest_fix`: Propose code fixes
- `apply_fix`: Apply suggested fixes

### 3. Debugger Module (`src/debugger/`)

**Purpose:** Wraps debugger tools with a unified interface.

#### GDB Wrapper (`gdb_wrapper.py`)
- Process management with `pexpect`
- Command execution and output parsing
- Crash analysis automation
- Backtrace, locals, registers inspection

#### LLDB Wrapper (`lldb_wrapper.py`)
- Similar interface to GDB wrapper
- LLDB-specific command translation
- Compatible API for seamless switching

#### DBX Wrapper (Future)
- Support for Solaris DBX debugger
- Unified interface with GDB/LLDB

**Key Methods:**
- `start()`: Initialize debugger session
- `execute()`: Run debugger command
- `analyze_crash()`: Automated crash analysis
- `get_backtrace()`: Extract call stack
- `set_breakpoint()`: Set breakpoints
- `step()`, `next()`: Step through code

### 4. Compiler Module (`src/compiler/`)

**Purpose:** Interface with compiler toolchain for analysis.

#### Compiler Analyzer (`analyzer.py`)

**Key Features:**
- IR generation at multiple optimization levels
- Assembly code generation
- Optimization pass identification
- Optimization remarks analysis
- IR comparison and diff

**Key Methods:**
- `generate_ir()`: Create LLVM IR
- `generate_assembly()`: Create assembly
- `identify_pass()`: Find optimization pass
- `run_specific_pass()`: Execute single pass
- `analyze_optimization_remarks()`: Get compiler feedback

### 5. LLM Module (`src/llm/`)

**Purpose:** Integrate with Large Language Models for AI assistance.

#### LLM Client (`client.py`)

**Supported Providers:**
- IBM watsonx
- OpenAI (GPT-4, etc.)
- Anthropic (Claude)

**Key Features:**
- Multi-provider support
- Async API calls
- Context-aware prompting
- Specialized analysis functions

**Key Methods:**
- `summarize_debug_output()`: Summarize debugger output
- `analyze_crash()`: Provide crash insights
- `analyze_ir()`: Explain IR code
- `generate_test_case()`: Create test cases
- `suggest_fix()`: Propose code fixes
- `interpret_command()`: Parse natural language

### 6. Configuration Module (`src/config.py`)

**Purpose:** Centralized configuration management.

**Configuration Sections:**
- Debugger paths and settings
- Compiler toolchain paths
- Repository configuration
- LLM provider settings
- MCP server configuration
- Logging configuration
- Feature flags

**Implementation:**
- Pydantic models for validation
- Environment variable loading
- Type-safe configuration access

## Data Flow

### Example: Debugging Session

1. **User Input:**
   ```
   copilot> debug myprogram --debugger gdb
   ```

2. **Shell Processing:**
   - Parse command
   - Send to LLM for interpretation
   - Extract parameters

3. **MCP Server:**
   - Receive `start_debug_session` tool call
   - Route to debugger module

4. **Debugger Module:**
   - Initialize GDB process
   - Load program
   - Return session info

5. **LLM Analysis:**
   - Summarize debugger output
   - Provide context-aware insights

6. **Display:**
   - Show formatted output
   - Display AI summary
   - Update session context

### Example: IR Analysis

1. **User Input:**
   ```
   copilot> analyze ir mycode.c and explain optimizations
   ```

2. **Compiler Module:**
   - Generate IR at O0
   - Generate IR at O2
   - Compare differences

3. **LLM Analysis:**
   - Analyze IR transformations
   - Identify optimization passes
   - Explain changes

4. **Display:**
   - Show IR with syntax highlighting
   - Display AI explanation
   - Suggest improvements

## Integration Points

### MCP Integration

The tool uses Model Context Protocol (MCP) for:
- Standardized tool interface
- Context sharing between components
- Extensibility for new tools
- Integration with other MCP-compatible systems

### VS Code Integration (Future)

Potential integration as VS Code extension:
- Side panel for chat interface
- Inline debugging assistance
- Code action providers
- Diagnostic integration

## Security Considerations

1. **Command Execution:**
   - Sandboxed execution environment
   - Timeout protection
   - Input validation

2. **File Access:**
   - Restricted to configured repository paths
   - No arbitrary file system access
   - Backup before modifications

3. **API Keys:**
   - Stored in environment variables
   - Never logged or displayed
   - Secure credential management

## Performance Considerations

1. **Async Operations:**
   - All I/O operations are async
   - Non-blocking debugger commands
   - Parallel IR generation

2. **Caching:**
   - LLM response caching (future)
   - IR generation caching
   - Command history

3. **Resource Management:**
   - Timeout protection
   - Process cleanup
   - Memory-efficient streaming

## Extensibility

### Adding New Debuggers

1. Create wrapper in `src/debugger/`
2. Implement standard interface
3. Register in configuration
4. Update MCP server

### Adding New LLM Providers

1. Add provider in `src/llm/client.py`
2. Implement `_generate_*` method
3. Update configuration
4. Add to requirements.txt

### Adding New Tools

1. Define tool in MCP server
2. Implement handler method
3. Add to tool list
4. Update documentation

## Testing Strategy

1. **Unit Tests:**
   - Individual component testing
   - Mock external dependencies
   - Configuration validation

2. **Integration Tests:**
   - End-to-end workflows
   - Debugger integration
   - Compiler toolchain integration

3. **LLM Testing:**
   - Mock LLM responses
   - Prompt validation
   - Response parsing

## Deployment

### Local Development

```bash
git clone <repo>
cd CompilerCopilot
./setup.sh
source venv/bin/activate
./compiler-copilot.sh
```

### Production Deployment

1. Configure environment variables
2. Set up LLM API access
3. Install system dependencies (GDB, Clang)
4. Run setup script
5. Deploy as service (optional)

## Future Enhancements

1. **Web Interface:**
   - Browser-based UI
   - Remote debugging support
   - Collaborative sessions

2. **Advanced Analysis:**
   - Performance profiling integration
   - Memory leak detection
   - Static analysis integration

3. **Machine Learning:**
   - Pattern recognition in bugs
   - Automated fix suggestions
   - Code quality metrics

4. **Integration:**
   - CI/CD pipeline integration
   - Issue tracker integration
   - Code review integration

## Dependencies

### Core Dependencies
- Python 3.9+
- pexpect (debugger control)
- prompt_toolkit (interactive shell)
- rich (terminal UI)
- pydantic (configuration)

### External Tools
- GDB or LLDB
- Clang/LLVM toolchain
- LLM API access

### Optional Dependencies
- DBX (for Solaris support)
- Additional LLVM tools

## License

MIT License - See LICENSE file for details.