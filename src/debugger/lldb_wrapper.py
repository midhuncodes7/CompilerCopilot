"""LLDB debugger wrapper for Compiler Copilot."""

import asyncio
import re
from typing import List, Optional, Dict
import pexpect

from ..config import Config


class LLDBWrapper:
    """Wrapper for LLDB debugger with async support."""
    
    def __init__(self, config: Config):
        self.config = config
        self.process: Optional[pexpect.spawn] = None
        self.prompt = r"\(lldb\)\s*"
        self.timeout = config.debugger.timeout
        
    async def start(self, program: str, args: Optional[List[str]] = None) -> str:
        """Start LLDB with a program."""
        args = args or []
        
        # Get LLDB path
        lldb_path = self.config.debugger.lldb_path or "lldb"
        
        # Start LLDB process
        self.process = pexpect.spawn(
            lldb_path,
            timeout=self.timeout,
            encoding='utf-8'
        )
        
        # Wait for LLDB prompt
        await asyncio.sleep(0.5)
        
        # Load target
        await self.execute(f"target create {program}")
        
        # Set program arguments if provided
        if args:
            await self.execute(f"settings set target.run-args {' '.join(args)}")
        
        output = f"LLDB started with program: {program}"
        if args:
            output += f"\nArguments: {' '.join(args)}"
        
        return output
    
    async def execute(self, command: str) -> str:
        """Execute an LLDB command and return output."""
        if not self.process:
            raise RuntimeError("LLDB not started. Call start() first.")
        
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
            return "LLDB process terminated"
    
    async def analyze_crash(self, executable: str, core_file: Optional[str] = None) -> str:
        """Analyze a crash using LLDB."""
        # Get LLDB path
        lldb_path = self.config.debugger.lldb_path or "lldb"
        
        # Start LLDB with executable
        if core_file:
            lldb_cmd = f"{lldb_path} -c {core_file} {executable}"
        else:
            lldb_cmd = f"{lldb_path} {executable}"
        
        self.process = pexpect.spawn(
            lldb_cmd,
            timeout=self.timeout,
            encoding='utf-8'
        )
        
        await asyncio.sleep(0.5)
        
        # Collect crash information
        results = []
        
        # Get backtrace
        bt_output = await self.execute("thread backtrace")
        results.append(f"Backtrace:\n{bt_output}")
        
        # Get thread info
        thread_output = await self.execute("thread list")
        results.append(f"\nThread Information:\n{thread_output}")
        
        # Get registers
        reg_output = await self.execute("register read")
        results.append(f"\nRegisters:\n{reg_output}")
        
        # Get local variables
        locals_output = await self.execute("frame variable")
        results.append(f"\nLocal Variables:\n{locals_output}")
        
        # Get frame info
        frame_output = await self.execute("frame info")
        results.append(f"\nFrame Information:\n{frame_output}")
        
        return "\n".join(results)
    
    async def get_backtrace(self) -> str:
        """Get backtrace."""
        return await self.execute("thread backtrace")
    
    async def get_locals(self) -> str:
        """Get local variables."""
        return await self.execute("frame variable")
    
    async def get_registers(self) -> str:
        """Get register values."""
        return await self.execute("register read")
    
    async def set_breakpoint(self, location: str) -> str:
        """Set a breakpoint."""
        return await self.execute(f"breakpoint set --name {location}")
    
    async def run_program(self) -> str:
        """Run the program."""
        return await self.execute("run")
    
    async def continue_execution(self) -> str:
        """Continue execution."""
        return await self.execute("continue")
    
    async def step(self) -> str:
        """Step into."""
        return await self.execute("step")
    
    async def next_line(self) -> str:
        """Step over."""
        return await self.execute("next")
    
    async def print_variable(self, var_name: str) -> str:
        """Print variable value."""
        return await self.execute(f"expression {var_name}")
    
    async def examine_memory(self, address: str, count: int = 10) -> str:
        """Examine memory."""
        return await self.execute(f"memory read --count {count} {address}")
    
    async def disassemble(self, function: Optional[str] = None) -> str:
        """Disassemble function or current location."""
        if function:
            return await self.execute(f"disassemble --name {function}")
        return await self.execute("disassemble")
    
    async def get_source(self) -> str:
        """Get source code at current location."""
        return await self.execute("source list")
    
    async def quit(self) -> None:
        """Quit LLDB."""
        if self.process:
            self.process.sendline("quit")
            self.process.close()
            self.process = None
    
    def _clean_output(self, output: str) -> str:
        """Clean LLDB output."""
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
