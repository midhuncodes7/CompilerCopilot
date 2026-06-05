#!/usr/bin/env python3
"""Enhanced Interactive shell for Compiler Copilot with IBM BOB."""

import asyncio
import sys
import traceback
from pathlib import Path
from typing import Optional, Dict, Any, List
from datetime import datetime
import json

from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory
from prompt_toolkit.auto_suggest import AutoSuggestFromHistory
from prompt_toolkit.completion import WordCompleter
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.syntax import Syntax
from rich.table import Table

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.config import get_config
from src.debugger.gdb_wrapper import GDBWrapper
from src.debugger.lldb_wrapper import LLDBWrapper
from src.compiler.analyzer import CompilerAnalyzer
from src.compiler.tools import CompilerTools
from src.llm.ibm_bob_client import IBMBobClient
from src.debugger.autonomous_debugger import AutonomousDebugger


class SessionHistory:
    """Manages session history storage."""
    
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.sessions_dir = root_dir / "sessions"
        self.sessions_dir.mkdir(exist_ok=True)
        
        # Create session file with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.session_file = self.sessions_dir / f"session_{timestamp}.md"
        self.entries = []
        
        # Initialize session file
        self._init_session_file()
    
    def _init_session_file(self):
        """Initialize the session file with header."""
        header = f"""# Compiler Copilot Session
**Started:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

## Session Log

"""
        with open(self.session_file, 'w') as f:
            f.write(header)
    
    def add_entry(self, command: str, output: str, ibm_bob_response: str = "", suggestions: List[str] = None):
        """Add an entry to the session history."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        entry = {
            "timestamp": timestamp,
            "command": command,
            "output": output,
            "ibm_bob_response": ibm_bob_response,
            "suggestions": suggestions or []
        }
        
        self.entries.append(entry)
        self._write_entry(entry)
    
    def _write_entry(self, entry: Dict[str, Any]):
        """Write an entry to the session file."""
        with open(self.session_file, 'a') as f:
            f.write(f"\n### [{entry['timestamp']}] Command\n\n")
            f.write(f"```\n{entry['command']}\n```\n\n")
            
            if entry['output']:
                f.write(f"**Output:**\n\n```\n{entry['output'][:1000]}\n```\n\n")
            
            if entry['ibm_bob_response']:
                f.write(f"**IBM BOB Analysis:**\n\n{entry['ibm_bob_response']}\n\n")
            
            if entry['suggestions']:
                f.write(f"**Suggestions:**\n\n")
                for i, suggestion in enumerate(entry['suggestions'], 1):
                    f.write(f"{i}. {suggestion}\n")
                f.write("\n")
            
            f.write("---\n\n")
    
    def add_error(self, error: str, context: str = ""):
        """Add an error entry to the session history."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        with open(self.session_file, 'a') as f:
            f.write(f"\n### [{timestamp}] ❌ Error\n\n")
            f.write(f"**Error:** {error}\n\n")
            if context:
                f.write(f"**Context:** {context}\n\n")
            f.write("---\n\n")
    
    def finalize(self):
        """Finalize the session file."""
        with open(self.session_file, 'a') as f:
            f.write(f"\n## Session Ended\n\n")
            f.write(f"**Time:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"**Total Commands:** {len(self.entries)}\n")
    
    def get_session_path(self) -> str:
        """Get the path to the current session file."""
        return str(self.session_file)


class CompilerCopilotShell:
    """Enhanced interactive shell for Compiler Copilot with IBM BOB."""
    
    def __init__(self):
        try:
            self.config = get_config()
            self.console = Console()
            self.debugger: Optional[Any] = None
            self.compiler_analyzer = CompilerAnalyzer(self.config)
            self.compiler_tools = CompilerTools(self.config)
            self.ibm_bob = IBMBobClient(self.config)
            self.session_history = SessionHistory(self.config.root_dir)
            self.context: Dict[str, Any] = {
                "debug_session_active": False,
                "current_program": None,
                "last_command": None,
                "last_error": None
            }
            
            # Enhanced command completer with compiler tools and autonomous debugging
            commands = [
                "debug", "autodebug", "analyze", "generate", "explain", "fix", "test",
                "help", "quit", "exit", "clear", "status",
                "breakpoint", "run", "continue", "step", "next",
                "backtrace", "locals", "registers", "disassemble",
                "nm", "objdump", "readelf", "strings", "symbols"
            ]
            self.completer = WordCompleter(commands, ignore_case=True)
            
            # History file
            history_file = self.config.root_dir / ".copilot_history"
            self.session = PromptSession(
                history=FileHistory(str(history_file)),
                auto_suggest=AutoSuggestFromHistory(),
                completer=self.completer
            )
        except Exception as e:
            self.console = Console()
            self.console.print(f"[bold red]❌ Initialization Error:[/bold red] {str(e)}")
            self.console.print("\n[yellow]Suggestions:[/yellow]")
            self.console.print("1. Check config/.env file exists and is configured")
            self.console.print("2. Verify IBM_BOB_API_KEY and IBM_BOB_PROJECT_ID are set")
            self.console.print("3. Run: cp config/env.example config/.env")
            self.console.print("4. Edit config/.env with your credentials")
            sys.exit(1)
    
    def print_banner(self):
        """Print welcome banner."""
        banner = """
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║         🔧 Compiler Copilot with IBM BOB 🤖              ║
║                                                           ║
║     AI-Powered Debugging & Compiler Analysis Tool        ║
║     Side-by-Side Interactive Debugging Assistant         ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝

💡 Type 'help' for commands or just describe what you want to do!
🔍 All operations run on YOUR local machine with full access
📝 Session history: {session_file}
"""
        self.console.print(banner.format(session_file=self.session_history.get_session_path()), style="bold cyan")
    
    def print_help(self):
        """Print comprehensive help information."""
        help_text = """
# 🔧 Compiler Copilot Commands

## 🐛 Debugging Commands
- `debug <program> [--debugger gdb|lldb]` - Start manual debugging session
- `autodebug <program> "<goal>" [--debugger gdb|lldb]` - Start autonomous debugging (BOB takes control)
- `run` - Run the program
- `continue` - Continue execution
- `step` - Step into next line
- `next` - Step over next line
- `breakpoint <location>` - Set breakpoint
- `backtrace` - Show call stack
- `locals` - Show local variables
- `registers` - Show register values
- `disassemble [function]` - Disassemble code

## 🔬 Compiler Analysis
- `generate ir <file> [--opt O0|O1|O2|O3]` - Generate LLVM IR
- `generate assembly <file> [--opt O0|O1|O2|O3]` - Generate assembly
- `analyze ir <file>` - Analyze LLVM IR
- `analyze crash <executable> [--core <corefile>]` - Analyze crash
- `identify pass <file>` - Identify optimization pass

## 🛠️ Binary Analysis Tools
- `nm <binary>` - Show symbol table
- `objdump <binary>` - Disassemble binary
- `readelf <binary>` - Show ELF information
- `strings <binary>` - Extract strings from binary
- `symbols <binary>` - Show all symbols (demangled)

## 🤖 IBM BOB AI Features
- `explain <what>` - Get AI explanation from IBM BOB
- `suggest fix <file>` - Get fix suggestions
- `generate test <description>` - Generate test case
- Ask anything in natural language!

## 📊 General Commands
- `status` - Show current session status
- `clear` - Clear screen
- `help` - Show this help
- `quit` or `exit` - Exit the shell

## 💬 Natural Language Examples
- "Analyze the crash in my program"
- "Generate IR for main.c and explain what's happening"
- "Debug my program and show me where it crashes"
- "Show me the symbols in this binary"
- "What optimization passes were applied?"
- "Autonomously debug my program to find the segfault"
- "Let BOB debug this and tell me what's wrong"

## 💡 Tips
- IBM BOB provides follow-up suggestions after each command
- All tools run locally on your machine
- Full access to your file system and programs
- Virtual environment only affects Python packages
"""
        self.console.print(Markdown(help_text))
    
    def print_status(self):
        """Print current status."""
        table = Table(title="Session Status", show_header=True, header_style="bold magenta")
        table.add_column("Property", style="cyan")
        table.add_column("Value", style="green")
        
        table.add_row("Debug Session", "✅ Active" if self.context['debug_session_active'] else "❌ Inactive")
        table.add_row("Current Program", str(self.context.get('current_program', 'None')))
        table.add_row("Debugger Type", self.config.debugger.type)
        table.add_row("AI Assistant", "IBM BOB")
        table.add_row("Repository Path", str(self.config.repository.repo_path))
        table.add_row("Last Command", str(self.context.get('last_command', 'None')))
        
        self.console.print(table)
    
    def print_suggestions(self, suggestions: List[str]):
        """Print follow-up suggestions."""
        if not suggestions:
            return
        
        self.console.print("\n[bold cyan]💡 What would you like to do next?[/bold cyan]")
        for i, suggestion in enumerate(suggestions, 1):
            self.console.print(f"  {i}. {suggestion}", style="yellow")
        self.console.print()
    
    async def handle_error(self, error: Exception, context: str = ""):
        """Handle errors with IBM BOB assistance."""
        error_msg = str(error)
        error_trace = traceback.format_exc()
        
        self.console.print(f"\n[bold red]❌ Error:[/bold red] {error_msg}\n")
        
        # Log error to session history
        self.session_history.add_error(error_msg, context)
        
        # Get IBM BOB's help
        try:
            with self.console.status("[bold green]IBM BOB is analyzing the error..."):
                explanation, suggestions = await self.ibm_bob.handle_error(error, context)
            
            self.console.print(Panel(Markdown(explanation), title="🤖 IBM BOB's Analysis", border_style="yellow"))
            self.print_suggestions(suggestions)
        except Exception as bob_error:
            # Fallback if IBM BOB fails
            self.console.print("[yellow]💡 Suggestions:[/yellow]")
            if "FileNotFoundError" in str(type(error).__name__):
                self.console.print("  - Check if the file path is correct")
                self.console.print("  - Verify the file exists: ls -la <path>")
                self.console.print("  - Try using an absolute path")
            elif "Permission" in str(type(error).__name__):
                self.console.print("  - Check file permissions: ls -l <file>")
                self.console.print("  - Verify you have access to the file")
            else:
                self.console.print("  - Check the error message above")
                self.console.print("  - Try 'help' for available commands")
                self.console.print("  - Check logs/ directory for details")
        
        # Store error in context
        self.context["last_error"] = error_msg
    
    async def process_command(self, user_input: str):
        """Process user command with enhanced error handling."""
        user_input = user_input.strip()
        
        if not user_input:
            return
        
        # Store in context
        self.context["last_command"] = user_input
        
        # Handle built-in commands
        if user_input in ["quit", "exit"]:
            if self.debugger:
                try:
                    await self.debugger.quit()
                except:
                    pass
            # Finalize session history
            self.session_history.finalize()
            self.console.print(f"\n[bold green]👋 Goodbye! Happy debugging![/bold green]")
            self.console.print(f"[cyan]📝 Session saved to: {self.session_history.get_session_path()}[/cyan]\n")
            sys.exit(0)
        
        elif user_input == "help":
            self.print_help()
            return
        
        elif user_input == "status":
            self.print_status()
            return
        
        elif user_input == "clear":
            self.console.clear()
            self.print_banner()
            return
        
        # Handle autonomous debugging command
        if user_input.startswith("autodebug "):
            await self.handle_autonomous_debug(user_input)
            return
        
        # Handle compiler tool commands directly
        if user_input.startswith(("nm ", "objdump ", "readelf ", "strings ", "symbols ")):
            await self.handle_compiler_tool(user_input)
            return
        
        # Parse command using IBM BOB
        try:
            with self.console.status("[bold green]🤖 IBM BOB is interpreting your command..."):
                interpretation = await self.ibm_bob.interpret_command(user_input, self.context)
            
            # Check if clarification needed
            if interpretation.get("needs_clarification"):
                self.console.print(f"[yellow]❓ {interpretation['clarification_question']}[/yellow]")
                if "suggestions" in interpretation:
                    self.print_suggestions(interpretation["suggestions"])
                return
            
            # Execute action
            action = interpretation.get("action")
            
            if action == "start_debug":
                await self.handle_debug_start(interpretation)
            elif action == "debug_command":
                await self.handle_debug_command(interpretation)
            elif action == "generate_ir":
                await self.handle_generate_ir(interpretation)
            elif action == "generate_assembly":
                await self.handle_generate_assembly(interpretation)
            elif action == "analyze_crash":
                await self.handle_analyze_crash(interpretation)
            elif action == "explain":
                await self.handle_explain(interpretation)
            elif action == "suggest_fix":
                await self.handle_suggest_fix(interpretation)
            elif action == "generate_test":
                await self.handle_generate_test(interpretation)
            else:
                # Fallback: treat as natural language query
                await self.handle_natural_language(user_input)
        
        except Exception as e:
            await self.handle_error(e, f"Command: {user_input}")
    
    async def handle_compiler_tool(self, command: str):
        """Handle compiler tool commands (nm, objdump, etc.)."""
        parts = command.split(maxsplit=1)
        tool = parts[0]
        args = parts[1] if len(parts) > 1 else ""
        
        try:
            with self.console.status(f"[bold green]Running {tool}..."):
                if tool == "nm":
                    result = await self.compiler_tools.run_nm(args)
                elif tool == "objdump":
                    result = await self.compiler_tools.run_objdump(args)
                elif tool == "readelf":
                    result = await self.compiler_tools.run_readelf(args)
                elif tool == "strings":
                    result = await self.compiler_tools.run_strings(args)
                elif tool == "symbols":
                    result = await self.compiler_tools.get_symbols(args)
                else:
                    result = f"Unknown tool: {tool}"
            
            self.console.print(Panel(result[:5000], title=f"{tool} Output", border_style="blue"))
            
            # Get IBM BOB's analysis
            with self.console.status("[bold green]🤖 IBM BOB is analyzing the output..."):
                analysis, suggestions = await self.ibm_bob.explain_assembly(result[:2000])
            
    async def handle_autonomous_debug(self, user_input: str):
        """
        Handle autonomous debugging where IBM BOB takes control.
        Format: autodebug <program> "<goal>" [--debugger gdb|lldb]
        """
        # Parse command
        parts = user_input.split(maxsplit=1)
        if len(parts) < 2:
            self.console.print("[red]❌ Usage: autodebug <program> \"<goal>\" [--debugger gdb|lldb][/red]")
            self.print_suggestions([
                'Example: autodebug ./myprogram "Find cause of segfault"',
                'Example: autodebug ./app "Identify memory leak" --debugger gdb',
                'Example: autodebug ./test "Debug infinite loop"'
            ])
            return
        
        # Extract program and goal
        rest = parts[1]
        
        # Try to extract quoted goal
        import re
        match = re.search(r'([^\s]+)\s+"([^"]+)"(?:\s+--debugger\s+(\w+))?', rest)
        if not match:
            # Try single quotes
            match = re.search(r"([^\s]+)\s+'([^']+)'(?:\s+--debugger\s+(\w+))?", rest)
        
        if not match:
            self.console.print("[red]❌ Goal must be in quotes[/red]")
            self.print_suggestions([
                'Use double quotes: autodebug ./program "Find the bug"',
                'Use single quotes: autodebug ./program \'Find the bug\'',
                'Include debugging goal in quotes'
            ])
            return
        
        program = match.group(1)
        goal = match.group(2)
        debugger_type = match.group(3) if match.group(3) else self.config.debugger.type
        
        # Validate program exists
        if not Path(program).exists():
            self.console.print(f"[red]❌ Program not found: {program}[/red]")
            self.print_suggestions([
                f"Check path: ls -la {program}",
                "Use absolute path instead of relative",
                "Verify program was compiled successfully",
                "Compile with debug info: gcc -g program.c -o program"
            ])
            return
        
        self.console.print(f"\n[bold cyan]🚀 Starting Autonomous Debugging Session[/bold cyan]")
        self.console.print(f"[cyan]Program:[/cyan] {program}")
        self.console.print(f"[cyan]Goal:[/cyan] {goal}")
        self.console.print(f"[cyan]Debugger:[/cyan] {debugger_type.upper()}")
        self.console.print(f"[yellow]⚠️  IBM BOB will take control and run debugging commands automatically[/yellow]\n")
        
        try:
            # Create debugger wrapper
            if debugger_type == "gdb":
                debugger_wrapper = GDBWrapper(self.config)
            elif debugger_type == "lldb":
                debugger_wrapper = LLDBWrapper(self.config)
            else:
                self.console.print(f"[red]❌ Unsupported debugger: {debugger_type}[/red]")
                return
            
            # Create autonomous debugger
            auto_debugger = AutonomousDebugger(
                debugger_wrapper=debugger_wrapper,
                llm_client=self.ibm_bob,
                max_steps=50
            )
            
            # Start autonomous session (this will run until completion)
            session = auto_debugger.start_autonomous_session(
                program=program,
                initial_goal=goal,
                debugger_type=debugger_type
            )
            
            # Save session to file
            session_file = self.config.root_dir / "sessions" / f"autodebug_{session.session_id}.json"
            auto_debugger.save_session(str(session_file))
            
            # Log to session history
            self.session_history.add_entry(
                command=user_input,
                output=f"Autonomous debugging completed. {len(session.steps)} steps executed.",
                ibm_bob_response=session.summary or "Session completed",
                suggestions=[
                    f"Review session: cat {session_file}",
                    "Run again with different goal",
                    "Analyze specific findings"
                ]
            )
            
            # Print final suggestions
            self.console.print("\n[bold green]✅ Autonomous Debugging Complete![/bold green]")
            self.print_suggestions([
                f"Review detailed session: cat {session_file}",
                "Apply suggested fixes to your code",
                "Run program again to verify fixes",
                "Start another autonomous session if needed"
            ])
        
        except Exception as e:
            await self.handle_error(e, f"Autonomous debugging of {program}")
    
    async def handle_debug_start(self, interpretation: Dict[str, Any]):
        """Handle starting debug session."""
        params = interpretation.get("parameters", {})
        program = params.get("program")
        debugger_type = params.get("debugger", self.config.debugger.type)
        
        if not program:
            self.console.print("[red]❌ Program path required[/red]")
            self.print_suggestions([
                "Specify program path: debug /path/to/program",
                "Check if program exists: ls -la /path/to/program",
                "Compile with debug info: gcc -g program.c -o program"
            ])
            return
        
        # Check if program exists
        if not Path(program).exists():
            self.console.print(f"[red]❌ Program not found: {program}[/red]")
            self.print_suggestions([
                f"Check path: ls -la {program}",
                "Use absolute path instead of relative",
                "Verify program was compiled successfully"
            ])
            return
        
        try:
            with self.console.status(f"[bold green]Starting {debugger_type} session..."):
                if debugger_type == "gdb":
                    self.debugger = GDBWrapper(self.config)
                elif debugger_type == "lldb":
                    self.debugger = LLDBWrapper(self.config)
                else:
                    self.console.print(f"[red]❌ Unsupported debugger: {debugger_type}[/red]")
                    self.print_suggestions([
                        "Use: debug <program> --debugger gdb",
                        "Use: debug <program> --debugger lldb",
                        f"Check if {debugger_type} is installed"
                    ])
                    return
                
                result = await self.debugger.start(program)
                self.context["debug_session_active"] = True
                self.context["current_program"] = program
            
            self.console.print(Panel(result, title="✅ Debug Session Started", border_style="green"))
            
            # Get IBM BOB's suggestions
            suggestions = [
                "Set breakpoints: breakpoint main",
                "Run the program: run",
                "List source code: list",
                "Show program info: info program"
            ]
            self.print_suggestions(suggestions)
        
        except Exception as e:
            await self.handle_error(e, f"Starting debugger for {program}")
    
    async def handle_debug_command(self, interpretation: Dict[str, Any]):
        """Handle debug command execution."""
        if not self.debugger:
            self.console.print("[red]❌ No active debug session[/red]")
            self.print_suggestions([
                "Start debugging: debug <program>",
                "Example: debug ./myprogram",
                "Check program exists: ls -la ./myprogram"
            ])
            return
        
        params = interpretation.get("parameters", {})
        command = params.get("command")
        
        if not command:
            self.console.print("[red]❌ Command required[/red]")
            return
        
        try:
            with self.console.status(f"[bold green]Executing: {command}..."):
                result = await self.debugger.execute(command)
                summary, suggestions = await self.ibm_bob.summarize_debug_output(result)
            
            self.console.print(Panel(result, title=f"📤 Output: {command}", border_style="blue"))
            self.console.print(Panel(Markdown(summary), title="🤖 IBM BOB's Summary", border_style="cyan"))
            self.print_suggestions(suggestions)
        
        except Exception as e:
            await self.handle_error(e, f"Executing debug command: {command}")
    
    async def handle_generate_ir(self, interpretation: Dict[str, Any]):
        """Handle IR generation."""
        params = interpretation.get("parameters", {})
        source_file = params.get("source_file")
        opt_level = params.get("optimization_level", "O0")
        
        if not source_file:
            self.console.print("[red]❌ Source file required[/red]")
            self.print_suggestions([
                "Specify file: generate ir /path/to/file.c",
                "Check file exists: ls -la /path/to/file.c",
                "Try with optimization: generate ir file.c --opt O2"
            ])
            return
        
        if not Path(source_file).exists():
            self.console.print(f"[red]❌ File not found: {source_file}[/red]")
            self.print_suggestions([
                f"Check path: ls -la {source_file}",
                "Use absolute path",
                "Verify file extension (.c, .cpp, etc.)"
            ])
            return
        
        try:
            with self.console.status(f"[bold green]Generating IR at {opt_level}..."):
                ir_content = await self.compiler_analyzer.generate_ir(source_file, opt_level)
            
            if ir_content.startswith("❌"):
                self.console.print(ir_content)
                return
            
            # Display IR with syntax highlighting
            syntax = Syntax(ir_content[:3000], "llvm", theme="monokai", line_numbers=True)
            self.console.print(Panel(syntax, title=f"📄 LLVM IR ({opt_level})", border_style="green"))
            
            # Get IBM BOB's analysis
            with self.console.status("[bold green]🤖 IBM BOB is analyzing the IR..."):
                analysis, suggestions = await self.ibm_bob.analyze_ir(ir_content)
            
            self.console.print(Panel(Markdown(analysis), title="🤖 IBM BOB's Analysis", border_style="cyan"))
            self.print_suggestions(suggestions)
        
        except Exception as e:
            await self.handle_error(e, f"Generating IR for {source_file}")
    
    async def handle_generate_assembly(self, interpretation: Dict[str, Any]):
        """Handle assembly generation."""
        params = interpretation.get("parameters", {})
        source_file = params.get("source_file")
        opt_level = params.get("optimization_level", "O0")
        
        if not source_file:
            self.console.print("[red]❌ Source file required[/red]")
            return
        
        if not Path(source_file).exists():
            self.console.print(f"[red]❌ File not found: {source_file}[/red]")
            return
        
        try:
            with self.console.status(f"[bold green]Generating assembly at {opt_level}..."):
                asm_content = await self.compiler_analyzer.generate_assembly(source_file, opt_level)
            
            # Display assembly with syntax highlighting
            syntax = Syntax(asm_content[:3000], "asm", theme="monokai", line_numbers=True)
            self.console.print(Panel(syntax, title=f"📄 Assembly ({opt_level})", border_style="green"))
            
            # Get IBM BOB's analysis
            with self.console.status("[bold green]🤖 IBM BOB is analyzing the assembly..."):
                analysis, suggestions = await self.ibm_bob.explain_assembly(asm_content)
            
            self.console.print(Panel(Markdown(analysis), title="🤖 IBM BOB's Analysis", border_style="cyan"))
            self.print_suggestions(suggestions)
        
        except Exception as e:
            await self.handle_error(e, f"Generating assembly for {source_file}")
    
    async def handle_analyze_crash(self, interpretation: Dict[str, Any]):
        """Handle crash analysis."""
        params = interpretation.get("parameters", {})
        executable = params.get("executable")
        core_file = params.get("core_file")
        
        if not executable:
            self.console.print("[red]❌ Executable required[/red]")
            return
        
        try:
            with self.console.status("[bold green]🔍 Analyzing crash..."):
                if not self.debugger:
                    self.debugger = GDBWrapper(self.config)
                
                crash_info = await self.debugger.analyze_crash(executable, core_file)
                analysis, suggestions = await self.ibm_bob.analyze_crash(crash_info)
            
            self.console.print(Panel(crash_info, title="💥 Crash Information", border_style="red"))
            self.console.print(Panel(Markdown(analysis), title="🤖 IBM BOB's Analysis", border_style="cyan"))
            self.print_suggestions(suggestions)
        
        except Exception as e:
            await self.handle_error(e, f"Analyzing crash for {executable}")
    
    async def handle_explain(self, interpretation: Dict[str, Any]):
        """Handle explanation request."""
        params = interpretation.get("parameters", {})
        topic = params.get("topic", "")
        
        prompt = f"Explain: {topic}"
        
        try:
            with self.console.status("[bold green]🤖 IBM BOB is thinking..."):
                explanation = await self.ibm_bob._generate(prompt)
            
            self.console.print(Panel(Markdown(explanation), title="🤖 IBM BOB's Explanation", border_style="cyan"))
        
        except Exception as e:
            await self.handle_error(e, f"Getting explanation for: {topic}")
    
    async def handle_suggest_fix(self, interpretation: Dict[str, Any]):
        """Handle fix suggestion."""
        params = interpretation.get("parameters", {})
        file_path = params.get("file_path")
        issue = params.get("issue", "")
        
        if not file_path:
            self.console.print("[red]❌ File path required[/red]")
            return
        
        if not Path(file_path).exists():
            self.console.print(f"[red]❌ File not found: {file_path}[/red]")
            return
        
        try:
            with open(file_path, 'r') as f:
                code = f.read()
            
            with self.console.status("[bold green]🤖 IBM BOB is analyzing and suggesting a fix..."):
                fix, suggestions = await self.ibm_bob.suggest_fix(code, issue)
            
            self.console.print(Panel(Markdown(fix), title="🔧 IBM BOB's Suggested Fix", border_style="green"))
            self.print_suggestions(suggestions)
        
        except Exception as e:
            await self.handle_error(e, f"Suggesting fix for {file_path}")
    
    async def handle_generate_test(self, interpretation: Dict[str, Any]):
        """Handle test case generation."""
        params = interpretation.get("parameters", {})
        description = params.get("description", "")
        language = params.get("language", "c")
        
        try:
            with self.console.status("[bold green]🤖 IBM BOB is generating a test case..."):
                test_case, suggestions = await self.ibm_bob.generate_test_case(description, language)
            
            syntax = Syntax(test_case, language, theme="monokai", line_numbers=True)
            self.console.print(Panel(syntax, title="🧪 Generated Test Case", border_style="green"))
            self.print_suggestions(suggestions)
        
        except Exception as e:
            await self.handle_error(e, f"Generating test case")
    
    async def handle_natural_language(self, query: str):
        """Handle natural language query."""
        try:
            with self.console.status("[bold green]🤖 IBM BOB is processing your query..."):
                response = await self.ibm_bob._generate(
                    f"As a compiler and debugging expert, answer this question: {query}"
                )
            
            self.console.print(Panel(Markdown(response), title="🤖 IBM BOB's Response", border_style="cyan"))
        
        except Exception as e:
            await self.handle_error(e, f"Processing query")
    
    async def run(self):
        """Run the interactive shell."""
        self.print_banner()
        
        while True:
            try:
                user_input = await asyncio.get_event_loop().run_in_executor(
                    None,
                    lambda: self.session.prompt("copilot> ")
                )
                
                await self.process_command(user_input)
            
            except KeyboardInterrupt:
                self.console.print("\n[yellow]👋 Use 'quit' or 'exit' to leave[/yellow]")
            except EOFError:
                break
            except Exception as e:
                await self.handle_error(e, "Shell operation")


async def main():
    """Main entry point."""
    try:
        shell = CompilerCopilotShell()
        await shell.run()
    except Exception as e:
        console = Console()
        console.print(f"[bold red]❌ Fatal Error:[/bold red] {str(e)}")
        console.print("\n[yellow]Please check:[/yellow]")
        console.print("1. Configuration file: config/.env")
        console.print("2. IBM BOB credentials are set")
        console.print("3. Virtual environment is activated")
        console.print("4. All dependencies are installed")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())

# Made with Bob
