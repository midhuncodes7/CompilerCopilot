"""Configuration management for Compiler Copilot."""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv
from pydantic import BaseModel, Field


class DebuggerConfig(BaseModel):
    """Debugger configuration."""
    path: str
    type: str = Field(default="gdb", pattern="^(gdb|lldb|dbx)$")
    lldb_path: Optional[str] = None
    dbx_path: Optional[str] = None
    timeout: int = 300


class CompilerConfig(BaseModel):
    """Compiler toolchain configuration."""
    clang_path: str
    clangxx_path: str
    llvm_path: str
    opt_path: str
    dis_path: str
    as_path: str
    timeout: int = 120


class RepositoryConfig(BaseModel):
    """Repository configuration."""
    repo_path: str
    source_dir: str = "src"
    build_dir: str = "build"


class IBMBobConfig(BaseModel):
    """IBM BOB configuration."""
    api_key: str
    endpoint: str
    model: str
    project_id: str
    timeout: int = 60


class CompilerToolsConfig(BaseModel):
    """Additional compiler tools configuration."""
    nm_path: str = "/usr/bin/nm"
    objdump_path: str = "/usr/bin/objdump"
    readelf_path: str = "/usr/bin/readelf"
    strings_path: str = "/usr/bin/strings"


class MCPConfig(BaseModel):
    """MCP server configuration."""
    host: str = "localhost"
    port: int = 8765
    enable_logging: bool = True


class LoggingConfig(BaseModel):
    """Logging configuration."""
    level: str = Field(default="INFO", pattern="^(DEBUG|INFO|WARNING|ERROR)$")
    log_dir: str = "logs"
    log_file: str = "compiler-copilot.log"


class FeatureFlags(BaseModel):
    """Feature flags."""
    enable_auto_fix: bool = True
    enable_test_generation: bool = True
    enable_ir_analysis: bool = True
    enable_assembly_analysis: bool = True
    max_debugging_iterations: int = 10


class Config(BaseModel):
    """Main configuration class."""
    debugger: DebuggerConfig
    compiler: CompilerConfig
    repository: RepositoryConfig
    ibm_bob: IBMBobConfig
    compiler_tools: CompilerToolsConfig
    mcp: MCPConfig
    logging: LoggingConfig
    features: FeatureFlags
    root_dir: Path


def load_config() -> Config:
    """Load configuration from environment variables."""
    # Get root directory
    root_dir = Path(os.getenv("COPILOT_ROOT", Path.cwd()))
    
    # Load .env file
    env_file = root_dir / "config" / ".env"
    if env_file.exists():
        load_dotenv(env_file)
    
    # Build configuration
    config = Config(
        debugger=DebuggerConfig(
            path=os.getenv("DEBUGGER_PATH", "/usr/bin/gdb"),
            type=os.getenv("DEBUGGER_TYPE", "gdb"),
            lldb_path=os.getenv("LLDB_PATH"),
            dbx_path=os.getenv("DBX_PATH"),
            timeout=int(os.getenv("DEBUGGER_TIMEOUT", "300"))
        ),
        compiler=CompilerConfig(
            clang_path=os.getenv("CLANG_PATH", "/usr/bin/clang"),
            clangxx_path=os.getenv("CLANGXX_PATH", "/usr/bin/clang++"),
            llvm_path=os.getenv("LLVM_PATH", "/usr/lib/llvm-14"),
            opt_path=os.getenv("LLVM_OPT_PATH", "/usr/bin/opt"),
            dis_path=os.getenv("LLVM_DIS_PATH", "/usr/bin/llvm-dis"),
            as_path=os.getenv("LLVM_AS_PATH", "/usr/bin/llvm-as"),
            timeout=int(os.getenv("COMPILER_TIMEOUT", "120"))
        ),
        repository=RepositoryConfig(
            repo_path=os.getenv("REPO_PATH", str(Path.cwd())),
            source_dir=os.getenv("SOURCE_DIR", "src"),
            build_dir=os.getenv("BUILD_DIR", "build")
        ),
        ibm_bob=IBMBobConfig(
            api_key=os.getenv("IBM_BOB_API_KEY", ""),
            endpoint=os.getenv("IBM_BOB_ENDPOINT", "https://us-south.ml.cloud.ibm.com"),
            model=os.getenv("IBM_BOB_MODEL", "ibm/granite-13b-chat-v2"),
            project_id=os.getenv("IBM_BOB_PROJECT_ID", ""),
            timeout=int(os.getenv("LLM_TIMEOUT", "60"))
        ),
        compiler_tools=CompilerToolsConfig(
            nm_path=os.getenv("NM_PATH", "/usr/bin/nm"),
            objdump_path=os.getenv("OBJDUMP_PATH", "/usr/bin/objdump"),
            readelf_path=os.getenv("READELF_PATH", "/usr/bin/readelf"),
            strings_path=os.getenv("STRINGS_PATH", "/usr/bin/strings")
        ),
        mcp=MCPConfig(
            host=os.getenv("MCP_SERVER_HOST", "localhost"),
            port=int(os.getenv("MCP_SERVER_PORT", "8765")),
            enable_logging=os.getenv("MCP_ENABLE_LOGGING", "true").lower() == "true"
        ),
        logging=LoggingConfig(
            level=os.getenv("LOG_LEVEL", "INFO"),
            log_dir=os.getenv("LOG_DIR", "logs"),
            log_file=os.getenv("LOG_FILE", "compiler-copilot.log")
        ),
        features=FeatureFlags(
            enable_auto_fix=os.getenv("ENABLE_AUTO_FIX", "true").lower() == "true",
            enable_test_generation=os.getenv("ENABLE_TEST_GENERATION", "true").lower() == "true",
            enable_ir_analysis=os.getenv("ENABLE_IR_ANALYSIS", "true").lower() == "true",
            enable_assembly_analysis=os.getenv("ENABLE_ASSEMBLY_ANALYSIS", "true").lower() == "true",
            max_debugging_iterations=int(os.getenv("MAX_DEBUGGING_ITERATIONS", "10"))
        ),
        root_dir=root_dir
    )
    
    return config


# Global config instance
_config: Optional[Config] = None


def get_config() -> Config:
    """Get the global configuration instance."""
    global _config
    if _config is None:
        _config = load_config()
    return _config

# Made with Bob
