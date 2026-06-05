# Compiler Copilot - System Flowchart

## High-Level Architecture Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER                                     │
│                    (Your Terminal)                               │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ Types command
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│              Interactive Shell (interactive_v2.py)               │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  • Command parsing                                        │  │
│  │  • Input validation                                       │  │
│  │  • Error handling                                         │  │
│  │  • Session management                                     │  │
│  │  • History storage                                        │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ Interprets command
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    IBM BOB Client                                │
│                  (ibm_bob_client.py)                            │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  • Natural language understanding                         │  │
│  │  • Command interpretation                                 │  │
│  │  • Context analysis                                       │  │
│  │  • Follow-up suggestions                                  │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ Routes to appropriate module
                             ▼
              ┌──────────────┴──────────────┐
              │                             │
              ▼                             ▼
┌─────────────────────────┐   ┌─────────────────────────┐
│   Debugger Module       │   │   Compiler Module       │
│   (GDB/LLDB Wrapper)    │   │   (Analyzer + Tools)    │
└────────┬────────────────┘   └────────┬────────────────┘
         │                              │
         │ Executes on                  │ Executes on
         │ YOUR machine                 │ YOUR machine
         ▼                              ▼
┌─────────────────────────┐   ┌─────────────────────────┐
│   System Debugger       │   │   Compiler Toolchain    │
│   • GDB                 │   │   • Clang/LLVM          │
│   • LLDB                │   │   • nm, objdump         │
│   • DBX                 │   │   • readelf, strings    │
└────────┬────────────────┘   └────────┬────────────────┘
         │                              │
         │ Operates on                  │ Operates on
         │ YOUR programs                │ YOUR code
         ▼                              ▼
┌─────────────────────────────────────────────────────────┐
│              YOUR LOCAL FILE SYSTEM                      │
│  • Source code                                           │
│  • Binaries                                              │
│  • Core dumps                                            │
│  • Build artifacts                                       │
└─────────────────────────────────────────────────────────┘
```

## Detailed Command Flow

### 1. User Input Flow

```
User Types Command
       │
       ▼
┌──────────────────┐
│ Input Validation │
│  • Not empty?    │
│  • Valid syntax? │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Built-in Check   │
│  • help?         │
│  • status?       │
│  • quit?         │
└────────┬─────────┘
         │
         │ Not built-in
         ▼
┌──────────────────┐
│ Send to IBM BOB  │
│ for interpretation│
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ IBM BOB Returns  │
│  • Action type   │
│  • Parameters    │
│  • Suggestions   │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Execute Action   │
└──────────────────┘
```

### 2. Debugging Session Flow

```
debug <program>
       │
       ▼
┌──────────────────────┐
│ Check file exists    │
└────────┬─────────────┘
         │ Yes
         ▼
┌──────────────────────┐
│ Initialize Debugger  │
│  • GDB or LLDB       │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│ Start Debug Process  │
│  (pexpect spawn)     │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│ Load Program         │
│  (on YOUR machine)   │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│ Return to Shell      │
│  • Show status       │
│  • IBM BOB suggests  │
│    next steps        │
└──────────────────────┘
         │
         ▼
┌──────────────────────┐
│ User runs commands:  │
│  • run               │
│  • breakpoint        │
│  • backtrace         │
│  • etc.              │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│ Each command:        │
│  1. Execute in GDB   │
│  2. Get output       │
│  3. IBM BOB analyzes │
│  4. Show summary     │
│  5. Suggest next     │
└──────────────────────┘
```

### 3. Compiler Analysis Flow

```
generate ir <file>
       │
       ▼
┌──────────────────────┐
│ Check file exists    │
└────────┬─────────────┘
         │ Yes
         ▼
┌──────────────────────┐
│ Run Clang            │
│  -S -emit-llvm       │
│  (on YOUR machine)   │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│ Read generated IR    │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│ Display with         │
│ syntax highlighting  │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│ Send to IBM BOB      │
│ for analysis         │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│ IBM BOB Returns:     │
│  • Explanation       │
│  • Key findings      │
│  • Suggestions       │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│ Display to user      │
│  • Analysis          │
│  • Follow-up options │
└──────────────────────┘
```

### 4. Binary Analysis Flow

```
nm <binary>
       │
       ▼
┌──────────────────────┐
│ Check file exists    │
└────────┬─────────────┘
         │ Yes
         ▼
┌──────────────────────┐
│ Run nm tool          │
│  (on YOUR machine)   │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│ Capture output       │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│ Display output       │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│ IBM BOB analyzes     │
│ symbol table         │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│ Show analysis +      │
│ suggestions          │
└──────────────────────┘
```

### 5. Error Handling Flow

```
Error Occurs
       │
       ▼
┌──────────────────────┐
│ Catch Exception      │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│ Display error        │
│ message to user      │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│ Send to IBM BOB      │
│  • Error type        │
│  • Error message     │
│  • Context           │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│ IBM BOB Returns:     │
│  • Explanation       │
│  • Root cause        │
│  • Fix suggestions   │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│ Display to user:     │
│  • What went wrong   │
│  • How to fix it     │
│  • Alternative steps │
└──────────────────────┘
```

### 6. Session History Flow

```
Every Command
       │
       ▼
┌──────────────────────┐
│ Create history entry │
│  • Timestamp         │
│  • Command           │
│  • Output            │
│  • IBM BOB response  │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│ Save to session file │
│ sessions/YYYYMMDD_   │
│ HHMMSS.md            │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│ File stored in repo  │
│ for future reference │
└──────────────────────┘
```

## Data Flow Diagram

```
┌─────────┐
│  User   │
└────┬────┘
     │ Command
     ▼
┌─────────────────┐
│ Interactive     │
│ Shell           │◄──────────┐
└────┬────────────┘           │
     │                        │
     │ Parse                  │
     ▼                        │
┌─────────────────┐           │
│ IBM BOB Client  │           │
└────┬────────────┘           │
     │                        │
     │ Route                  │
     ▼                        │
┌─────────────────┐           │
│ Module Layer    │           │
│ • Debugger      │           │
│ • Compiler      │           │
│ • Tools         │           │
└────┬────────────┘           │
     │                        │
     │ Execute                │
     ▼                        │
┌─────────────────┐           │
│ System Tools    │           │
│ (GDB, Clang,    │           │
│  nm, etc.)      │           │
└────┬────────────┘           │
     │                        │
     │ Results                │
     ▼                        │
┌─────────────────┐           │
│ IBM BOB         │           │
│ Analysis        │           │
└────┬────────────┘           │
     │                        │
     │ Summary +              │
     │ Suggestions            │
     └────────────────────────┘
```

## Component Interaction

```
┌──────────────────────────────────────────────────────────┐
│                    Configuration                          │
│  (config.py reads config/.env)                           │
└────────────────────┬─────────────────────────────────────┘
                     │ Provides settings to all components
                     ▼
┌──────────────────────────────────────────────────────────┐
│                 Interactive Shell                         │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐        │
│  │  Command   │  │  History   │  │   Error    │        │
│  │  Parser    │  │  Manager   │  │  Handler   │        │
│  └────────────┘  └────────────┘  └────────────┘        │
└────────────────────┬─────────────────────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────────────────────┐
│                   IBM BOB Client                          │
│  • Interprets commands                                    │
│  • Provides analysis                                      │
│  • Generates suggestions                                  │
└────────────────────┬─────────────────────────────────────┘
                     │
        ┌────────────┼────────────┐
        │            │            │
        ▼            ▼            ▼
┌──────────┐  ┌──────────┐  ┌──────────┐
│ Debugger │  │ Compiler │  │  Tools   │
│  Module  │  │  Module  │  │  Module  │
└────┬─────┘  └────┬─────┘  └────┬─────┘
     │             │             │
     │             │             │
     └─────────────┴─────────────┘
                   │
                   ▼
         ┌─────────────────┐
         │  YOUR MACHINE   │
         │  • File System  │
         │  • Programs     │
         │  • Tools        │
         └─────────────────┘
```

## Session Lifecycle

```
Start
  │
  ▼
┌─────────────────┐
│ Load Config     │
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│ Initialize      │
│ Components      │
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│ Create Session  │
│ History File    │
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│ Show Banner     │
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│ Wait for Input  │◄────┐
└────┬────────────┘     │
     │                  │
     │ Command          │
     ▼                  │
┌─────────────────┐     │
│ Process Command │     │
└────┬────────────┘     │
     │                  │
     ▼                  │
┌─────────────────┐     │
│ Log to History  │     │
└────┬────────────┘     │
     │                  │
     │ Continue?        │
     └──────────────────┘
     │
     │ quit
     ▼
┌─────────────────┐
│ Save Session    │
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│ Cleanup         │
└────┬────────────┘
     │
     ▼
  End
```

## Key Points

1. **Everything runs locally** - No containers, no remote execution
2. **IBM BOB provides intelligence** - Analysis, suggestions, error help
3. **Session history preserved** - Every interaction saved for future reference
4. **Modular design** - Easy to extend with new tools
5. **Error resilient** - Comprehensive error handling with helpful suggestions
6. **Context-aware** - IBM BOB understands your debugging session context