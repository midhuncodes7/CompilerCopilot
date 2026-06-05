"""IBM BOB client for AI-powered analysis and suggestions."""

import asyncio
from typing import Optional, Dict, Any, List
import json

from ..config import Config


class IBMBobClient:
    """Client for interacting with IBM BOB."""
    
    def __init__(self, config: Config):
        self.config = config
        self.api_key = config.ibm_bob.api_key
        self.endpoint = config.ibm_bob.endpoint
        self.model = config.ibm_bob.model
        self.project_id = config.ibm_bob.project_id
        self.timeout = config.ibm_bob.timeout
        
        # Initialize IBM BOB client
        self._init_ibm_bob()
    
    def _init_ibm_bob(self):
        """Initialize IBM BOB/watsonx client."""
        try:
            from ibm_watsonx_ai import APIClient
            from ibm_watsonx_ai import Credentials
            
            if not self.api_key:
                raise ValueError("IBM_BOB_API_KEY not configured. Please set it in config/.env")
            
            if not self.project_id:
                raise ValueError("IBM_BOB_PROJECT_ID not configured. Please set it in config/.env")
            
            credentials = Credentials(
                url=self.endpoint,
                api_key=self.api_key
            )
            
            self.client = APIClient(credentials)
        except ImportError:
            raise ImportError(
                "ibm-watsonx-ai package not installed. "
                "Please run: pip install ibm-watsonx-ai"
            )
        except Exception as e:
            raise RuntimeError(f"Failed to initialize IBM BOB client: {str(e)}")
    
    async def summarize_debug_output(self, debug_output: str) -> tuple[str, List[str]]:
        """Summarize debugging output and provide follow-up suggestions.
        
        Returns:
            tuple: (summary, list of follow-up suggestions)
        """
        prompt = f"""Analyze the following debugger output and provide a concise summary:

{debug_output}

Please provide:
1. Key findings
2. Potential issues identified
3. Suggested next steps for debugging

Keep the summary clear and actionable."""
        
        summary = await self._generate(prompt)
        suggestions = self._extract_suggestions(summary, [
            "Show backtrace with more detail",
            "Examine local variables",
            "Check register values",
            "Disassemble current function",
            "Continue execution to next breakpoint"
        ])
        
        return summary, suggestions
    
    async def analyze_crash(self, crash_info: str) -> tuple[str, List[str]]:
        """Analyze crash information and provide follow-up suggestions.
        
        Returns:
            tuple: (analysis, list of follow-up suggestions)
        """
        prompt = f"""Analyze this crash information and provide insights:

{crash_info}

Please provide:
1. Root cause analysis
2. The likely source of the crash
3. Specific code locations to investigate
4. Recommended fixes

Be specific and technical."""
        
        analysis = await self._generate(prompt)
        suggestions = self._extract_suggestions(analysis, [
            "Generate a test case to reproduce this crash",
            "Examine the source code at the crash location",
            "Check for similar crashes in the codebase",
            "Analyze memory usage patterns",
            "Review recent code changes"
        ])
        
        return analysis, suggestions
    
    async def analyze_ir(self, ir_content: str, focus: str = "") -> tuple[str, List[str]]:
        """Analyze LLVM IR code and provide follow-up suggestions.
        
        Returns:
            tuple: (analysis, list of follow-up suggestions)
        """
        focus_text = f"\nFocus on: {focus}" if focus else ""
        
        prompt = f"""Analyze this LLVM IR code:{focus_text}

{ir_content[:5000]}  # Limit to avoid token limits

Please explain:
1. What this IR code does
2. Key optimizations or transformations present
3. Any potential issues or inefficiencies
4. Suggestions for improvement

Provide a technical but clear explanation."""
        
        analysis = await self._generate(prompt)
        suggestions = self._extract_suggestions(analysis, [
            "Compare with IR at different optimization levels",
            "Identify which optimization pass made these changes",
            "Generate assembly code to see final output",
            "Analyze specific function in detail",
            "Check for vectorization opportunities"
        ])
        
        return analysis, suggestions
    
    async def identify_optimization_pass(self, ir_before: str, ir_after: str) -> tuple[str, List[str]]:
        """Identify which optimization pass caused changes.
        
        Returns:
            tuple: (analysis, list of follow-up suggestions)
        """
        prompt = f"""Compare these two LLVM IR snippets and identify the optimization pass:

BEFORE:
{ir_before[:2000]}

AFTER:
{ir_after[:2000]}

Please identify:
1. What changed between the two versions
2. Which LLVM optimization pass likely caused this change
3. Why this transformation was applied
4. Whether this is expected behavior"""
        
        analysis = await self._generate(prompt)
        suggestions = self._extract_suggestions(analysis, [
            "Run specific optimization pass in isolation",
            "Check optimization remarks for this pass",
            "Compare with other optimization levels",
            "Analyze performance impact",
            "Review pass documentation"
        ])
        
        return analysis, suggestions
    
    async def generate_test_case(self, issue_description: str, language: str = "c") -> tuple[str, List[str]]:
        """Generate a test case to reproduce an issue.
        
        Returns:
            tuple: (test_case, list of follow-up suggestions)
        """
        prompt = f"""Generate a minimal, reproducible test case in {language.upper()} for this issue:

{issue_description}

Requirements:
1. Keep it minimal (under 50 lines)
2. Include necessary headers
3. Add comments explaining the issue
4. Make it self-contained and compilable
5. Include expected vs actual behavior

Provide only the code, no additional explanation."""
        
        test_case = await self._generate(prompt)
        suggestions = self._extract_suggestions(test_case, [
            "Compile and run the test case",
            "Debug the test case with GDB/LLDB",
            "Generate IR to analyze the issue",
            "Add more test variations",
            "Create a fix for the issue"
        ])
        
        return test_case, suggestions
    
    async def suggest_fix(self, code: str, issue_description: str, context: str = "") -> tuple[str, List[str]]:
        """Suggest a fix for a code issue.
        
        Returns:
            tuple: (fix_suggestion, list of follow-up suggestions)
        """
        context_text = f"\nContext: {context}" if context else ""
        
        prompt = f"""Analyze this code and suggest a fix for the issue:{context_text}

CODE:
{code[:3000]}

ISSUE:
{issue_description}

Please provide:
1. Root cause of the issue
2. Detailed explanation of the fix
3. The corrected code
4. Why this fix resolves the issue

Format the corrected code clearly."""
        
        fix = await self._generate(prompt)
        suggestions = self._extract_suggestions(fix, [
            "Apply the suggested fix",
            "Test the fix with the test case",
            "Review for edge cases",
            "Check for similar issues in codebase",
            "Add regression test"
        ])
        
        return fix, suggestions
    
    async def explain_assembly(self, assembly: str) -> tuple[str, List[str]]:
        """Explain assembly code.
        
        Returns:
            tuple: (explanation, list of follow-up suggestions)
        """
        prompt = f"""Explain this assembly code in detail:

{assembly[:2000]}

Please provide:
1. High-level overview of what this code does
2. Explanation of key instructions
3. Register usage
4. Any optimizations or patterns present

Make it understandable for someone familiar with programming but not assembly."""
        
        explanation = await self._generate(prompt)
        suggestions = self._extract_suggestions(explanation, [
            "Compare with assembly at different optimization levels",
            "Analyze performance characteristics",
            "Identify optimization opportunities",
            "Check for vectorization",
            "Review calling conventions"
        ])
        
        return explanation, suggestions
    
    async def interpret_command(self, user_input: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Interpret user command and determine action.
        
        Returns:
            dict: Command interpretation with action, tool, parameters, and suggestions
        """
        context_str = json.dumps(context, indent=2)
        
        prompt = f"""Interpret this user command in the context of a debugging/compiler analysis session:

USER COMMAND: {user_input}

CURRENT CONTEXT:
{context_str}

Determine:
1. What action the user wants to perform
2. What tool/command should be used
3. What parameters are needed
4. Any clarifications needed

Respond in JSON format:
{{
    "action": "action_name",
    "tool": "tool_name",
    "parameters": {{}},
    "needs_clarification": false,
    "clarification_question": ""
}}"""
        
        response = await self._generate(prompt)
        
        # Try to parse JSON response
        try:
            result = json.loads(response)
            # Add follow-up suggestions
            result["suggestions"] = self._get_context_suggestions(result.get("action", ""), context)
            return result
        except json.JSONDecodeError:
            # If not valid JSON, return a default structure
            return {
                "action": "unknown",
                "tool": None,
                "parameters": {},
                "needs_clarification": True,
                "clarification_question": "Could you please clarify what you'd like to do?",
                "suggestions": [
                    "Try: 'debug <program>'",
                    "Try: 'generate ir <file>'",
                    "Try: 'analyze crash <executable>'",
                    "Type 'help' for available commands"
                ]
            }
    
    async def handle_error(self, error: Exception, context: str = "") -> tuple[str, List[str]]:
        """Provide user-friendly error explanation and suggestions.
        
        Returns:
            tuple: (error_explanation, list of suggestions to fix)
        """
        error_type = type(error).__name__
        error_msg = str(error)
        
        prompt = f"""A user encountered this error while using a compiler debugging tool:

ERROR TYPE: {error_type}
ERROR MESSAGE: {error_msg}
CONTEXT: {context}

Please provide:
1. A clear explanation of what went wrong
2. Why this error occurred
3. Step-by-step instructions to fix it
4. Alternative approaches if applicable

Be helpful and specific."""
        
        explanation = await self._generate(prompt)
        
        # Generate context-specific suggestions
        suggestions = []
        if "FileNotFoundError" in error_type or "not found" in error_msg.lower():
            suggestions = [
                "Check if the file path is correct",
                "Verify the file exists: ls -la <path>",
                "Check file permissions",
                "Use absolute path instead of relative path"
            ]
        elif "Permission" in error_type or "permission" in error_msg.lower():
            suggestions = [
                "Check file permissions: ls -l <file>",
                "Try running with appropriate permissions",
                "Verify you have access to the directory",
                "Check if file is owned by another user"
            ]
        elif "Timeout" in error_type or "timeout" in error_msg.lower():
            suggestions = [
                "Increase timeout in config/.env",
                "Check if the process is hanging",
                "Try with a simpler test case",
                "Check system resources"
            ]
        elif "API" in error_msg or "key" in error_msg.lower():
            suggestions = [
                "Verify IBM_BOB_API_KEY in config/.env",
                "Check IBM_BOB_PROJECT_ID is set correctly",
                "Ensure API endpoint is accessible",
                "Verify your IBM Cloud credentials"
            ]
        else:
            suggestions = [
                "Check the error message for specific details",
                "Review recent changes to configuration",
                "Try with a simpler example first",
                "Check logs in logs/ directory for more info"
            ]
        
        return explanation, suggestions
    
    def _extract_suggestions(self, text: str, default_suggestions: List[str]) -> List[str]:
        """Extract follow-up suggestions from text or use defaults."""
        # Try to find suggestions in the text
        suggestions = []
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if any(keyword in line.lower() for keyword in ['next step', 'suggest', 'try', 'consider', 'you could', 'you might']):
                # Clean up the suggestion
                suggestion = line.lstrip('- •*123456789.').strip()
                if suggestion and len(suggestion) > 10:
                    suggestions.append(suggestion[:100])  # Limit length
        
        # If we found good suggestions, return them; otherwise use defaults
        return suggestions[:5] if len(suggestions) >= 3 else default_suggestions[:5]
    
    def _get_context_suggestions(self, action: str, context: Dict[str, Any]) -> List[str]:
        """Get context-aware follow-up suggestions based on action."""
        if action == "start_debug":
            return [
                "Set breakpoints at key functions",
                "Run the program",
                "Check program arguments",
                "List source code"
            ]
        elif action == "debug_command":
            return [
                "Continue execution",
                "Step to next line",
                "Examine variables",
                "Show backtrace"
            ]
        elif action == "generate_ir":
            return [
                "Compare with different optimization levels",
                "Analyze specific functions",
                "Identify optimization passes",
                "Generate assembly code"
            ]
        elif action == "analyze_crash":
            return [
                "Generate test case to reproduce",
                "Examine source at crash location",
                "Check for memory issues",
                "Review recent changes"
            ]
        else:
            return [
                "Type 'help' for available commands",
                "Check 'status' for current session",
                "Try 'examples' for usage examples"
            ]
    
    async def _generate(self, prompt: str) -> str:
        """Generate response from IBM BOB."""
        try:
            from ibm_watsonx_ai.foundation_models import ModelInference
            
            model = ModelInference(
                model_id=self.model,
                api_client=self.client,
                project_id=self.project_id
            )
            
            # Run in thread pool since watsonx is synchronous
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: model.generate_text(prompt=prompt)
            )
            
            return response
        except Exception as e:
            error_msg = str(e)
            if "api" in error_msg.lower() or "key" in error_msg.lower():
                return f"❌ IBM BOB API Error: {error_msg}\n\nPlease check your IBM_BOB_API_KEY and IBM_BOB_PROJECT_ID in config/.env"
            elif "timeout" in error_msg.lower():
                return f"❌ Request timed out. Try increasing LLM_TIMEOUT in config/.env or simplify your query."
            else:
                return f"❌ Error generating response: {error_msg}"

# Made with Bob
