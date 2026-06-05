"""Additional compiler and binary analysis tools."""

import asyncio
import subprocess
from pathlib import Path
from typing import Optional, List, Dict
import tempfile
import os

from ..config import Config


class CompilerTools:
    """Wrapper for additional compiler and binary analysis tools."""
    
    def __init__(self, config: Config):
        self.config = config
        self.nm_path = config.compiler_tools.nm_path
        self.objdump_path = config.compiler_tools.objdump_path
        self.readelf_path = config.compiler_tools.readelf_path
        self.strings_path = config.compiler_tools.strings_path
        self.timeout = config.compiler.timeout
    
    async def run_nm(self, binary_file: str, options: List[str] = None) -> str:
        """Run nm (symbol table) on a binary.
        
        Args:
            binary_file: Path to binary file
            options: Additional nm options (e.g., ['-C', '-D'])
        
        Returns:
            nm output
        """
        options = options or []
        
        if not Path(binary_file).exists():
            return f"❌ Error: File not found: {binary_file}\n\nSuggestions:\n- Check the file path\n- Verify the file exists: ls -la {binary_file}\n- Use absolute path"
        
        cmd = [self.nm_path] + options + [binary_file]
        
        try:
            result = await self._run_command(cmd)
            if result.returncode != 0:
                return f"❌ nm failed:\n{result.stderr}\n\nSuggestions:\n- Check if file is a valid binary\n- Try with different options\n- Verify nm is installed: which nm"
            return result.stdout
        except FileNotFoundError:
            return f"❌ nm not found at {self.nm_path}\n\nSuggestions:\n- Install binutils: sudo apt-get install binutils\n- Update NM_PATH in config/.env\n- Check installation: which nm"
        except Exception as e:
            return f"❌ Error running nm: {str(e)}"
    
    async def run_objdump(self, binary_file: str, options: List[str] = None) -> str:
        """Run objdump on a binary.
        
        Args:
            binary_file: Path to binary file
            options: Additional objdump options (e.g., ['-d', '-S'])
        
        Returns:
            objdump output
        """
        options = options or ['-d']  # Default to disassemble
        
        if not Path(binary_file).exists():
            return f"❌ Error: File not found: {binary_file}\n\nSuggestions:\n- Check the file path\n- Verify the file exists\n- Use absolute path"
        
        cmd = [self.objdump_path] + options + [binary_file]
        
        try:
            result = await self._run_command(cmd)
            if result.returncode != 0:
                return f"❌ objdump failed:\n{result.stderr}\n\nSuggestions:\n- Check if file is a valid binary\n- Try different options: -d (disassemble), -S (source), -t (symbols)\n- Verify objdump is installed"
            return result.stdout
        except FileNotFoundError:
            return f"❌ objdump not found at {self.objdump_path}\n\nSuggestions:\n- Install binutils: sudo apt-get install binutils\n- Update OBJDUMP_PATH in config/.env"
        except Exception as e:
            return f"❌ Error running objdump: {str(e)}"
    
    async def run_readelf(self, binary_file: str, options: List[str] = None) -> str:
        """Run readelf on a binary.
        
        Args:
            binary_file: Path to binary file
            options: Additional readelf options (e.g., ['-h', '-S'])
        
        Returns:
            readelf output
        """
        options = options or ['-a']  # Default to all info
        
        if not Path(binary_file).exists():
            return f"❌ Error: File not found: {binary_file}\n\nSuggestions:\n- Check the file path\n- Verify the file exists\n- Use absolute path"
        
        cmd = [self.readelf_path] + options + [binary_file]
        
        try:
            result = await self._run_command(cmd)
            if result.returncode != 0:
                return f"❌ readelf failed:\n{result.stderr}\n\nSuggestions:\n- Check if file is an ELF binary\n- Try different options: -h (header), -S (sections), -s (symbols)\n- Verify readelf is installed"
            return result.stdout
        except FileNotFoundError:
            return f"❌ readelf not found at {self.readelf_path}\n\nSuggestions:\n- Install binutils: sudo apt-get install binutils\n- Update READELF_PATH in config/.env"
        except Exception as e:
            return f"❌ Error running readelf: {str(e)}"
    
    async def run_strings(self, binary_file: str, min_length: int = 4) -> str:
        """Run strings on a binary to extract printable strings.
        
        Args:
            binary_file: Path to binary file
            min_length: Minimum string length to display
        
        Returns:
            strings output
        """
        if not Path(binary_file).exists():
            return f"❌ Error: File not found: {binary_file}\n\nSuggestions:\n- Check the file path\n- Verify the file exists\n- Use absolute path"
        
        cmd = [self.strings_path, f'-n{min_length}', binary_file]
        
        try:
            result = await self._run_command(cmd)
            if result.returncode != 0:
                return f"❌ strings failed:\n{result.stderr}\n\nSuggestions:\n- Check if file exists and is readable\n- Try with different min_length\n- Verify strings is installed"
            return result.stdout
        except FileNotFoundError:
            return f"❌ strings not found at {self.strings_path}\n\nSuggestions:\n- Install binutils: sudo apt-get install binutils\n- Update STRINGS_PATH in config/.env"
        except Exception as e:
            return f"❌ Error running strings: {str(e)}"
    
    async def disassemble_function(self, binary_file: str, function_name: str) -> str:
        """Disassemble a specific function from a binary.
        
        Args:
            binary_file: Path to binary file
            function_name: Name of function to disassemble
        
        Returns:
            Disassembled function
        """
        if not Path(binary_file).exists():
            return f"❌ Error: File not found: {binary_file}"
        
        # Use objdump to disassemble specific function
        cmd = [self.objdump_path, '-d', '--disassemble=' + function_name, binary_file]
        
        try:
            result = await self._run_command(cmd)
            if result.returncode != 0:
                return f"❌ Failed to disassemble function '{function_name}':\n{result.stderr}\n\nSuggestions:\n- Check if function name is correct\n- Try: nm {binary_file} | grep {function_name}\n- Function might be inlined or optimized away"
            
            if not result.stdout.strip():
                return f"❌ Function '{function_name}' not found in binary\n\nSuggestions:\n- List all functions: nm -C {binary_file}\n- Check if function was optimized away\n- Verify function name spelling"
            
            return result.stdout
        except Exception as e:
            return f"❌ Error disassembling function: {str(e)}"
    
    async def get_symbols(self, binary_file: str, demangle: bool = True) -> str:
        """Get symbol table from binary.
        
        Args:
            binary_file: Path to binary file
            demangle: Whether to demangle C++ symbols
        
        Returns:
            Symbol table
        """
        options = ['-C'] if demangle else []
        return await self.run_nm(binary_file, options)
    
    async def get_dynamic_symbols(self, binary_file: str) -> str:
        """Get dynamic symbol table from binary.
        
        Args:
            binary_file: Path to binary file
        
        Returns:
            Dynamic symbol table
        """
        return await self.run_nm(binary_file, ['-D'])
    
    async def get_section_headers(self, binary_file: str) -> str:
        """Get section headers from binary.
        
        Args:
            binary_file: Path to binary file
        
        Returns:
            Section headers
        """
        return await self.run_readelf(binary_file, ['-S'])
    
    async def get_program_headers(self, binary_file: str) -> str:
        """Get program headers from binary.
        
        Args:
            binary_file: Path to binary file
        
        Returns:
            Program headers
        """
        return await self.run_readelf(binary_file, ['-l'])
    
    async def analyze_binary(self, binary_file: str) -> Dict[str, str]:
        """Perform comprehensive binary analysis.
        
        Args:
            binary_file: Path to binary file
        
        Returns:
            Dictionary with various analysis results
        """
        if not Path(binary_file).exists():
            return {
                "error": f"File not found: {binary_file}",
                "suggestions": [
                    "Check the file path",
                    "Verify the file exists",
                    "Use absolute path"
                ]
            }
        
        results = {}
        
        # Run analyses in parallel
        tasks = {
            "symbols": self.get_symbols(binary_file),
            "sections": self.get_section_headers(binary_file),
            "headers": self.get_program_headers(binary_file),
            "strings": self.run_strings(binary_file)
        }
        
        for name, task in tasks.items():
            try:
                results[name] = await task
            except Exception as e:
                results[name] = f"Error: {str(e)}"
        
        return results
    
    async def compare_binaries(self, binary1: str, binary2: str) -> str:
        """Compare two binaries and show differences.
        
        Args:
            binary1: Path to first binary
            binary2: Path to second binary
        
        Returns:
            Comparison results
        """
        if not Path(binary1).exists():
            return f"❌ Error: First binary not found: {binary1}"
        if not Path(binary2).exists():
            return f"❌ Error: Second binary not found: {binary2}"
        
        # Get symbols from both binaries
        symbols1 = await self.get_symbols(binary1)
        symbols2 = await self.get_symbols(binary2)
        
        # Simple comparison (can be enhanced)
        result = [
            f"Comparing {binary1} and {binary2}",
            "",
            "=== Binary 1 Symbols ===",
            symbols1[:1000],  # Limit output
            "",
            "=== Binary 2 Symbols ===",
            symbols2[:1000],
            "",
            "💡 Suggestions:",
            "- Use 'diff' command for detailed comparison",
            "- Compare specific sections with readelf",
            "- Check for size differences: ls -lh"
        ]
        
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
                stdout=stdout.decode('utf-8', errors='replace'),
                stderr=stderr.decode('utf-8', errors='replace')
            )
        except asyncio.TimeoutError:
            process.kill()
            await process.wait()
            raise TimeoutError(f"Command timed out: {' '.join(cmd)}")

# Made with Bob
