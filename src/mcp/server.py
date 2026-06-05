"""MCP Server implementation for Compiler Copilot."""

import asyncio
import json
from typing import Any, Dict, List, Optional
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from ..config import get_config
from ..debugger.gdb_wrapper import GDBWrapper
from ..debugger.lldb_wrapper import LLDBWrapper
from ..compiler.analyzer import CompilerAnalyzer
from ..llm.client import LLMClient


class CompilerCopilotMCPServer:
    """MCP Server for Compiler Copilot tools."""
    
    def __init__(self):
        self.config = get_config()
        self.server = Server("compiler-copilot")
        self.debugger = None
        self.compiler_analyzer = CompilerAnalyzer(self.config)
        self.llm_client = LLMClient(self.config)
        
        # Register tools
        self._register_tools()
    
    def _register_tools(self):
        """Register all available tools."""
        
        @self.server.list_tools()
        async def list_tools() -> List[Tool]:
            """List all available tools."""
            return [
                Tool(
                    name="start_debug_session",
                    description="Start a debugging session with GDB, LLDB, or DBX",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "program": {"type": "string", "description": "Path to the program to debug"},
                            "debugger": {"type": "string", "enum": ["gdb", "lldb", "dbx"], "description": "Debugger to use"},
                            "args": {"type": "array", "items": {"type": "string"}, "description": "Program arguments"}
                        },
                        "required": ["program", "debugger"]
                    }
                ),
                Tool(
                    name="execute_debug_command",
                    description="Execute a debugger command and get results",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "command": {"type": "string", "description": "Debugger command to execute"}
                        },
                        "required": ["command"]
                    }
                ),
                Tool(
                    name="analyze_crash",
                    description="Analyze a crash or core dump",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "core_file": {"type": "string", "description": "Path to core dump file"},
                            "executable": {"type": "string", "description": "Path to executable"}
                        },
                        "required": ["executable"]
                    }
                ),
                Tool(
                    name="generate_ir",
                    description="Generate LLVM IR from source code",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "source_file": {"type": "string", "description": "Path to source file"},
                            "optimization_level": {"type": "string", "enum": ["O0", "O1", "O2", "O3"], "description": "Optimization level"}
                        },
                        "required": ["source_file"]
                    }
                ),
                Tool(
                    name="generate_assembly",
                    description="Generate assembly code from source",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "source_file": {"type": "string", "description": "Path to source file"},
                            "optimization_level": {"type": "string", "enum": ["O0", "O1", "O2", "O3"], "description": "Optimization level"}
                        },
                        "required": ["source_file"]
                    }
                ),
                Tool(
                    name="analyze_ir",
                    description="Analyze LLVM IR and explain transformations",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "ir_file": {"type": "string", "description": "Path to IR file"},
                            "focus": {"type": "string", "description": "Specific aspect to focus on"}
                        },
                        "required": ["ir_file"]
                    }
                ),
                Tool(
                    name="identify_optimization_pass",
                    description="Identify which optimization pass caused a change",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "source_file": {"type": "string", "description": "Path to source file"},
                            "issue_description": {"type": "string", "description": "Description of the issue"}
                        },
                        "required": ["source_file", "issue_description"]
                    }
                ),
                Tool(
                    name="generate_test_case",
                    description="Generate a test case to reproduce an issue",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "issue_description": {"type": "string", "description": "Description of the issue"},
                            "language": {"type": "string", "enum": ["c", "cpp"], "description": "Programming language"}
                        },
                        "required": ["issue_description"]
                    }
                ),
                Tool(
                    name="suggest_fix",
                    description="Suggest a fix for an identified issue",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "file_path": {"type": "string", "description": "Path to file with issue"},
                            "issue_description": {"type": "string", "description": "Description of the issue"},
                            "context": {"type": "string", "description": "Additional context"}
                        },
                        "required": ["file_path", "issue_description"]
                    }
                ),
                Tool(
                    name="apply_fix",
                    description="Apply a suggested fix to the code",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "file_path": {"type": "string", "description": "Path to file"},
                            "fix_content": {"type": "string", "description": "Fix to apply"}
                        },
                        "required": ["file_path", "fix_content"]
                    }
                )
            ]
        
        @self.server.call_tool()
        async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
            """Handle tool calls."""
            
            if name == "start_debug_session":
                return await self._start_debug_session(arguments)
            elif name == "execute_debug_command":
                return await self._execute_debug_command(arguments)
            elif name == "analyze_crash":
                return await self._analyze_crash(arguments)
            elif name == "generate_ir":
                return await self._generate_ir(arguments)
            elif name == "generate_assembly":
                return await self._generate_assembly(arguments)
            elif name == "analyze_ir":
                return await self._analyze_ir(arguments)
            elif name == "identify_optimization_pass":
                return await self._identify_optimization_pass(arguments)
            elif name == "generate_test_case":
                return await self._generate_test_case(arguments)
            elif name == "suggest_fix":
                return await self._suggest_fix(arguments)
            elif name == "apply_fix":
                return await self._apply_fix(arguments)
            else:
                raise ValueError(f"Unknown tool: {name}")
    
    async def _start_debug_session(self, args: Dict[str, Any]) -> List[TextContent]:
        """Start a debugging session."""
        debugger_type = args["debugger"]
        program = args["program"]
        program_args = args.get("args", [])
        
        if debugger_type == "gdb":
            self.debugger = GDBWrapper(self.config)
        elif debugger_type == "lldb":
            self.debugger = LLDBWrapper(self.config)
        else:
            return [TextContent(type="text", text=f"Debugger {debugger_type} not yet implemented")]
        
        result = await self.debugger.start(program, program_args)
        
        # Get LLM summary
        summary = await self.llm_client.summarize_debug_output(result)
        
        return [TextContent(
            type="text",
            text=f"Debug session started:\n\n{result}\n\nSummary:\n{summary}"
        )]
    
    async def _execute_debug_command(self, args: Dict[str, Any]) -> List[TextContent]:
        """Execute a debugger command."""
        if not self.debugger:
            return [TextContent(type="text", text="No active debug session. Start one first.")]
        
        command = args["command"]
        result = await self.debugger.execute(command)
        
        # Get LLM summary
        summary = await self.llm_client.summarize_debug_output(result)
        
        return [TextContent(
            type="text",
            text=f"Command: {command}\n\nOutput:\n{result}\n\nSummary:\n{summary}"
        )]
    
    async def _analyze_crash(self, args: Dict[str, Any]) -> List[TextContent]:
        """Analyze a crash."""
        executable = args["executable"]
        core_file = args.get("core_file")
        
        # Start debugger with core file
        if self.config.debugger.type == "gdb":
            self.debugger = GDBWrapper(self.config)
        else:
            self.debugger = LLDBWrapper(self.config)
        
        result = await self.debugger.analyze_crash(executable, core_file)
        
        # Get LLM analysis
        analysis = await self.llm_client.analyze_crash(result)
        
        return [TextContent(
            type="text",
            text=f"Crash Analysis:\n\n{result}\n\nAI Analysis:\n{analysis}"
        )]
    
    async def _generate_ir(self, args: Dict[str, Any]) -> List[TextContent]:
        """Generate LLVM IR."""
        source_file = args["source_file"]
        opt_level = args.get("optimization_level", "O0")
        
        ir_content = await self.compiler_analyzer.generate_ir(source_file, opt_level)
        
        return [TextContent(
            type="text",
            text=f"Generated IR for {source_file} at {opt_level}:\n\n{ir_content}"
        )]
    
    async def _generate_assembly(self, args: Dict[str, Any]) -> List[TextContent]:
        """Generate assembly code."""
        source_file = args["source_file"]
        opt_level = args.get("optimization_level", "O0")
        
        asm_content = await self.compiler_analyzer.generate_assembly(source_file, opt_level)
        
        return [TextContent(
            type="text",
            text=f"Generated assembly for {source_file} at {opt_level}:\n\n{asm_content}"
        )]
    
    async def _analyze_ir(self, args: Dict[str, Any]) -> List[TextContent]:
        """Analyze LLVM IR."""
        ir_file = args["ir_file"]
        focus = args.get("focus", "")
        
        with open(ir_file, 'r') as f:
            ir_content = f.read()
        
        analysis = await self.llm_client.analyze_ir(ir_content, focus)
        
        return [TextContent(
            type="text",
            text=f"IR Analysis:\n\n{analysis}"
        )]
    
    async def _identify_optimization_pass(self, args: Dict[str, Any]) -> List[TextContent]:
        """Identify optimization pass causing an issue."""
        source_file = args["source_file"]
        issue_desc = args["issue_description"]
        
        result = await self.compiler_analyzer.identify_pass(source_file, issue_desc)
        
        return [TextContent(
            type="text",
            text=f"Pass Identification:\n\n{result}"
        )]
    
    async def _generate_test_case(self, args: Dict[str, Any]) -> List[TextContent]:
        """Generate a test case."""
        issue_desc = args["issue_description"]
        language = args.get("language", "c")
        
        test_case = await self.llm_client.generate_test_case(issue_desc, language)
        
        return [TextContent(
            type="text",
            text=f"Generated Test Case:\n\n{test_case}"
        )]
    
    async def _suggest_fix(self, args: Dict[str, Any]) -> List[TextContent]:
        """Suggest a fix."""
        file_path = args["file_path"]
        issue_desc = args["issue_description"]
        context = args.get("context", "")
        
        with open(file_path, 'r') as f:
            code = f.read()
        
        fix = await self.llm_client.suggest_fix(code, issue_desc, context)
        
        return [TextContent(
            type="text",
            text=f"Suggested Fix:\n\n{fix}"
        )]
    
    async def _apply_fix(self, args: Dict[str, Any]) -> List[TextContent]:
        """Apply a fix."""
        file_path = args["file_path"]
        fix_content = args["fix_content"]
        
        # Backup original file
        import shutil
        shutil.copy(file_path, f"{file_path}.backup")
        
        # Apply fix
        with open(file_path, 'w') as f:
            f.write(fix_content)
        
        return [TextContent(
            type="text",
            text=f"Fix applied to {file_path}. Backup saved as {file_path}.backup"
        )]
    
    async def run(self):
        """Run the MCP server."""
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                self.server.create_initialization_options()
            )


async def main():
    """Main entry point for MCP server."""
    server = CompilerCopilotMCPServer()
    await server.run()


if __name__ == "__main__":
    asyncio.run(main())

# Made with Bob
