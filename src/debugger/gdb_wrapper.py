"""GDB debugger wrapper for Compiler Copilot."""

import asyncio
import re
from typing import List, Optional, Dict, Any
import pexpect
from pathlib import Path

from ..config import Config


class GDBWrapper:
    """Wrapper for GDB debugger with async support."""
    
    def __init__(self, config: Config):
        self.config = config
        self.process: Optional[pexpect.spawn] = None
        self.prompt = r"\(gdb\)\s*"
        self.timeout = config.debugger.timeout
        
    async def start(self, program: str, args: List[str] = None) -> str:
        """Start GDB with a program."""
        args = args or []
        
        # Build GDB command
        gdb_cmd = [self.config.debugger.path, "--interpreter=mi", program]
        
        # Start GDB process
        self.process = pexpect.spawn(
            " ".join(gdb_cmd),
            timeout=self.timeout,
            encoding='utf-8'
        )
        
        # Wait for GDB prompt
        await asyncio.sleep(0.5)
        
        # Set program arguments if provided
        if args:
            await self.execute(f"set args {' '.join(args)}")
        
        output = f"GDB started with program: {program}"
        if args:
            output += f"\nArguments: {' '.join(args)}"
        
        return output
    
    async def execute(self, command: str) -> str:
        """Execute a GDB command and return output."""
        if not self.process:
            raise RuntimeError("GDB not started. Call start() first.")
        
        # Send command
        self.process.sendline(command)
        
        # Wait for output
        await asyncio.sleep(0.2)
        
        try:
            # Read until prompt
            self.process.expect(self.prompt, timeout=self.timeout)
            output = self.process.before
            
            # Clean up output
            output = self._clean_output(output)
            
            return output
        except pexpect.TIMEOUT:
            return "Command timed out"
        except pexpect.EOF:
            return "GDB process terminated"
    
    async def analyze_crash(self, executable: str, core_file: Optional[str] = None) -> str:
        """Analyze a crash using GDB."""
        # Start GDB with executable and core file
        if core_file:
            gdb_cmd = f"{self.config.debugger.path} {executable} {core_file}"
        else:
            gdb_cmd = f"{self.config.debugger.path} {executable}"
        
        self.process = pexpect.spawn(
            gdb_cmd,
            timeout=self.timeout,
            encoding='utf-8'
        )
        
        await asyncio.sleep(0.5)
        
        # Collect crash information
        results = []
        
        # Get backtrace
        bt_output = await self.execute("backtrace")
        results.append(f"Backtrace:\n{bt_output}")
        
        # Get thread info
        thread_output = await self.execute("info threads")
        results.append(f"\nThread Information:\n{thread_output}")
        
        # Get registers
        reg_output = await self.execute("info registers")
        results.append(f"\nRegisters:\n{reg_output}")
        
        # Get local variables
        locals_output = await self.execute("info locals")
        results.append(f"\nLocal Variables:\n{locals_output}")
        
        # Get frame info
        frame_output = await self.execute("info frame")
        results.append(f"\nFrame Information:\n{frame_output}")
        
        return "\n".join(results)
    
    async def get_backtrace(self) -> str:
        """Get backtrace."""
        return await self.execute("backtrace")
    
    async def get_locals(self) -> str:
        """Get local variables."""
        return await self.execute("info locals")
    
    async def get_registers(self) -> str:
        """Get register values."""
        return await self.execute("info registers")
    
    async def set_breakpoint(self, location: str) -> str:
        """Set a breakpoint."""
        return await self.execute(f"break {location}")
    
    async def run_program(self) -> str:
        """Run the program."""
        return await self.execute("run")
    
    async def continue_execution(self) -> str:
        """Continue execution."""
        return await self.execute("continue")
    
    async def step(self) -> str:
        """Step to next line."""
        return await self.execute("step")
    
    async def next_line(self) -> str:
        """Execute next line."""
        return await self.execute("next")
    
    async def print_variable(self, var_name: str) -> str:
        """Print variable value."""
        return await self.execute(f"print {var_name}")
    
    async def examine_memory(self, address: str, count: int = 10) -> str:
        """Examine memory."""
        return await self.execute(f"x/{count}x {address}")
    
    async def disassemble(self, function: Optional[str] = None) -> str:
        """Disassemble function or current location."""
        if function:
            return await self.execute(f"disassemble {function}")
        return await self.execute("disassemble")
    
    async def get_source(self) -> str:
        """Get source code at current location."""
        return await self.execute("list")
    
    async def quit(self) -> None:
        """Quit GDB."""
        if self.process:
            self.process.sendline("quit")
            self.process.sendline("y")  # Confirm quit
            self.process.close()
            self.process = None
    
    def _clean_output(self, output: str) -> str:
        """Clean GDB output."""
        # Remove ANSI escape codes
        ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
        output = ansi_escape.sub('', output)
        
        # Remove command echo
        lines = output.split('\n')
        if lines:
            lines = lines[1:]  # Remove first line (command echo)
        
        return '\n'.join(lines).strip()
    
    async def execute_batch(self, commands: List[str]) -> Dict[str, str]:
        """Execute multiple commands and return results."""
        results = {}
        for cmd in commands:
            results[cmd] = await self.execute(cmd)
        return results
    
    def __del__(self):
        """Cleanup on deletion."""
        if self.process:
            try:
                self.process.close()
            except:
                pass

# Made with Bob
