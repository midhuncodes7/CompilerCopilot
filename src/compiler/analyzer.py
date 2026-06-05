"""Compiler analysis tools for LLVM/Clang."""

import asyncio
import subprocess
from pathlib import Path
from typing import Optional, List, Dict
import tempfile
import os

from ..config import Config


class CompilerAnalyzer:
    """Analyzer for compiler operations and IR/assembly generation."""
    
    def __init__(self, config: Config):
        self.config = config
        self.clang = config.compiler.clang_path
        self.opt = config.compiler.opt_path
        self.llvm_dis = config.compiler.dis_path
        self.timeout = config.compiler.timeout
    
    async def generate_ir(self, source_file: str, opt_level: str = "O0") -> str:
        """Generate LLVM IR from source file."""
        source_path = Path(source_file)
        
        if not source_path.exists():
            raise FileNotFoundError(f"Source file not found: {source_file}")
        
        # Create temporary file for IR
        with tempfile.NamedTemporaryFile(mode='w', suffix='.ll', delete=False) as tmp:
            ir_file = tmp.name
        
        try:
            # Generate IR using clang
            cmd = [
                self.clang,
                f"-{opt_level}",
                "-S",
                "-emit-llvm",
                str(source_path),
                "-o",
                ir_file
            ]
            
            result = await self._run_command(cmd)
            
            if result.returncode != 0:
                return f"Error generating IR:\n{result.stderr}"
            
            # Read generated IR
            with open(ir_file, 'r') as f:
                ir_content = f.read()
            
            return ir_content
        
        finally:
            # Cleanup
            if os.path.exists(ir_file):
                os.unlink(ir_file)
    
    async def generate_assembly(self, source_file: str, opt_level: str = "O0") -> str:
        """Generate assembly code from source file."""
        source_path = Path(source_file)
        
        if not source_path.exists():
            raise FileNotFoundError(f"Source file not found: {source_file}")
        
        # Create temporary file for assembly
        with tempfile.NamedTemporaryFile(mode='w', suffix='.s', delete=False) as tmp:
            asm_file = tmp.name
        
        try:
            # Generate assembly using clang
            cmd = [
                self.clang,
                f"-{opt_level}",
                "-S",
                str(source_path),
                "-o",
                asm_file
            ]
            
            result = await self._run_command(cmd)
            
            if result.returncode != 0:
                return f"Error generating assembly:\n{result.stderr}"
            
            # Read generated assembly
            with open(asm_file, 'r') as f:
                asm_content = f.read()
            
            return asm_content
        
        finally:
            # Cleanup
            if os.path.exists(asm_file):
                os.unlink(asm_file)
    
    async def generate_ir_at_all_levels(self, source_file: str) -> Dict[str, str]:
        """Generate IR at all optimization levels."""
        levels = ["O0", "O1", "O2", "O3"]
        results = {}
        
        for level in levels:
            ir_content = await self.generate_ir(source_file, level)
            results[level] = ir_content
        
        return results
    
    async def identify_pass(self, source_file: str, issue_description: str) -> str:
        """Identify which optimization pass causes an issue."""
        # Generate IR at different optimization levels
        ir_levels = await self.generate_ir_at_all_levels(source_file)
        
        # Compare IR between levels to identify changes
        analysis = ["Optimization Pass Analysis:", ""]
        
        # Compare O0 vs O1
        analysis.append("O0 -> O1 Changes:")
        changes_01 = self._compare_ir(ir_levels["O0"], ir_levels["O1"])
        analysis.append(changes_01)
        analysis.append("")
        
        # Compare O1 vs O2
        analysis.append("O1 -> O2 Changes:")
        changes_12 = self._compare_ir(ir_levels["O1"], ir_levels["O2"])
        analysis.append(changes_12)
        analysis.append("")
        
        # Compare O2 vs O3
        analysis.append("O2 -> O3 Changes:")
        changes_23 = self._compare_ir(ir_levels["O2"], ir_levels["O3"])
        analysis.append(changes_23)
        
        return "\n".join(analysis)
    
    async def run_specific_pass(self, ir_file: str, pass_name: str) -> str:
        """Run a specific LLVM optimization pass."""
        # Create temporary output file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.ll', delete=False) as tmp:
            output_file = tmp.name
        
        try:
            # Run opt with specific pass
            cmd = [
                self.opt,
                f"-{pass_name}",
                "-S",
                ir_file,
                "-o",
                output_file
            ]
            
            result = await self._run_command(cmd)
            
            if result.returncode != 0:
                return f"Error running pass {pass_name}:\n{result.stderr}"
            
            # Read output
            with open(output_file, 'r') as f:
                output_content = f.read()
            
            return output_content
        
        finally:
            # Cleanup
            if os.path.exists(output_file):
                os.unlink(output_file)
    
    async def get_pass_list(self) -> List[str]:
        """Get list of available LLVM passes."""
        cmd = [self.opt, "--print-passes"]
        
        result = await self._run_command(cmd)
        
        if result.returncode != 0:
            return []
        
        # Parse pass list from output
        passes = []
        for line in result.stdout.split('\n'):
            line = line.strip()
            if line and not line.startswith('#'):
                passes.append(line)
        
        return passes
    
    async def compile_with_debug(self, source_file: str, output: str) -> str:
        """Compile with debug information."""
        cmd = [
            self.clang,
            "-g",
            "-O0",
            str(source_file),
            "-o",
            output
        ]
        
        result = await self._run_command(cmd)
        
        if result.returncode != 0:
            return f"Compilation failed:\n{result.stderr}"
        
        return f"Successfully compiled {source_file} to {output} with debug info"
    
    async def analyze_optimization_remarks(self, source_file: str, opt_level: str = "O2") -> str:
        """Get optimization remarks from compilation."""
        cmd = [
            self.clang,
            f"-{opt_level}",
            "-Rpass=.*",
            "-Rpass-missed=.*",
            "-Rpass-analysis=.*",
            "-c",
            str(source_file),
            "-o",
            "/dev/null"
        ]
        
        result = await self._run_command(cmd)
        
        # Remarks are in stderr
        return result.stderr
    
    def _compare_ir(self, ir1: str, ir2: str) -> str:
        """Compare two IR strings and identify differences."""
        lines1 = set(ir1.split('\n'))
        lines2 = set(ir2.split('\n'))
        
        added = lines2 - lines1
        removed = lines1 - lines2
        
        result = []
        
        if removed:
            result.append(f"Removed lines: {len(removed)}")
            result.append("Sample removed:")
            for line in list(removed)[:5]:
                if line.strip():
                    result.append(f"  - {line}")
        
        if added:
            result.append(f"Added lines: {len(added)}")
            result.append("Sample added:")
            for line in list(added)[:5]:
                if line.strip():
                    result.append(f"  + {line}")
        
        if not removed and not added:
            result.append("No significant changes detected")
        
        return "\n".join(result)
    
    async def _run_command(self, cmd: List[str]) -> subprocess.CompletedProcess:
        """Run a command asynchronously."""
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        try:
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=self.timeout
            )
            
            return subprocess.CompletedProcess(
                args=cmd,
                returncode=process.returncode or 0,
                stdout=stdout.decode('utf-8'),
                stderr=stderr.decode('utf-8')
            )
        except asyncio.TimeoutError:
            process.kill()
            await process.wait()
            raise TimeoutError(f"Command timed out: {' '.join(cmd)}")

# Made with Bob
