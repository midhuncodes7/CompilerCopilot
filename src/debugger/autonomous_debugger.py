"""
Autonomous Debugger - IBM BOB takes control of debugging session
Runs debugging commands automatically based on analysis of previous outputs
"""

import json
import time
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class DebugStep:
    """Represents a single debugging step"""
    step_number: int
    command: str
    output: str
    analysis: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class DebugSession:
    """Represents an autonomous debugging session"""
    session_id: str
    program: str
    debugger_type: str  # 'gdb' or 'lldb'
    initial_goal: str
    steps: List[DebugStep] = field(default_factory=list)
    findings: List[str] = field(default_factory=list)
    start_time: str = field(default_factory=lambda: datetime.now().isoformat())
    end_time: Optional[str] = None
    summary: Optional[str] = None


class AutonomousDebugger:
    """
    Autonomous debugger that uses IBM BOB to automatically run debugging commands
    based on analysis of previous outputs without user intervention.
    """
    
    def __init__(self, debugger_wrapper, llm_client, max_steps: int = 50):
        """
        Initialize autonomous debugger
        
        Args:
            debugger_wrapper: GDB or LLDB wrapper instance
            llm_client: IBM BOB client for AI-powered analysis
            max_steps: Maximum number of debugging steps to prevent infinite loops
        """
        self.debugger = debugger_wrapper
        self.llm = llm_client
        self.max_steps = max_steps
        self.current_session: Optional[DebugSession] = None
        
    def start_autonomous_session(
        self,
        program: str,
        initial_goal: str,
        debugger_type: str = 'gdb',
        args: Optional[List[str]] = None
    ) -> DebugSession:
        """
        Start an autonomous debugging session
        
        Args:
            program: Path to program to debug
            initial_goal: What to investigate (e.g., "Find cause of segfault")
            debugger_type: 'gdb' or 'lldb'
            args: Optional program arguments
            
        Returns:
            DebugSession object with all debugging steps and findings
        """
        session_id = f"debug_{int(time.time())}"
        self.current_session = DebugSession(
            session_id=session_id,
            program=program,
            debugger_type=debugger_type,
            initial_goal=initial_goal
        )
        
        print(f"\n{'='*80}")
        print(f"🤖 AUTONOMOUS DEBUGGING SESSION STARTED")
        print(f"{'='*80}")
        print(f"Session ID: {session_id}")
        print(f"Program: {program}")
        print(f"Goal: {initial_goal}")
        print(f"Debugger: {debugger_type.upper()}")
        print(f"Max Steps: {self.max_steps}")
        print(f"{'='*80}\n")
        
        # Start the debugger
        start_cmd = f"file {program}"
        if args:
            start_cmd += f"\nset args {' '.join(args)}"
        
        output = self.debugger.execute_command(start_cmd)
        self._add_step("start", output, "Debugger initialized with program")
        
        # Run autonomous debugging loop
        self._autonomous_debug_loop()
        
        # Finalize session
        self._finalize_session()
        
        return self.current_session
    
    def _autonomous_debug_loop(self):
        """
        Main autonomous debugging loop where BOB decides next steps
        """
        step_count = 0
        goal_achieved = False
        
        while step_count < self.max_steps and not goal_achieved:
            step_count += 1
            
            print(f"\n{'─'*80}")
            print(f"🔍 Step {step_count}/{self.max_steps}")
            print(f"{'─'*80}")
            
            # Ask BOB what to do next based on current state
            next_action = self._get_next_action(step_count)
            
            if next_action['action'] == 'COMPLETE':
                print(f"✅ BOB determined debugging goal is achieved")
                goal_achieved = True
                self.current_session.findings.append(next_action['reason'])
                break
            
            if next_action['action'] == 'STUCK':
                print(f"⚠️  BOB is unable to proceed: {next_action['reason']}")
                self.current_session.findings.append(f"Debugging stopped: {next_action['reason']}")
                break
            
            # Execute the command BOB suggested
            command = next_action['command']
            reasoning = next_action['reasoning']
            
            print(f"💭 BOB's reasoning: {reasoning}")
            print(f"🔧 Executing: {command}")
            
            try:
                output = self.debugger.execute_command(command)
                print(f"📤 Output:\n{output[:500]}{'...' if len(output) > 500 else ''}")
                
                # Analyze the output
                analysis = self._analyze_output(command, output, reasoning)
                print(f"🧠 BOB's analysis: {analysis}")
                
                self._add_step(command, output, analysis)
                
                # Check if we found something important
                if next_action.get('finding'):
                    self.current_session.findings.append(next_action['finding'])
                    
            except Exception as e:
                error_msg = f"Error executing command: {str(e)}"
                print(f"❌ {error_msg}")
                self._add_step(command, error_msg, "Command execution failed")
                
                # Ask BOB how to handle the error
                recovery = self._handle_error(command, str(e))
                if not recovery['can_continue']:
                    print(f"🛑 Cannot continue: {recovery['reason']}")
                    break
            
            # Small delay to prevent overwhelming output
            time.sleep(0.5)
        
        if step_count >= self.max_steps:
            print(f"\n⚠️  Reached maximum steps ({self.max_steps})")
            self.current_session.findings.append(
                f"Debugging stopped after {self.max_steps} steps (max limit reached)"
            )
    
    def _get_next_action(self, step_number: int) -> Dict:
        """
        Ask IBM BOB what debugging command to run next
        
        Returns:
            Dict with 'action', 'command', 'reasoning', and optional 'finding'
        """
        # Build context from previous steps
        context = self._build_context()
        
        prompt = f"""You are an expert debugger analyzing a debugging session.

DEBUGGING GOAL: {self.current_session.initial_goal}

PROGRAM: {self.current_session.program}

PREVIOUS STEPS:
{context}

Based on the debugging goal and previous steps, decide the NEXT debugging command to run.

Your response must be a JSON object with these fields:
- "action": One of ["CONTINUE", "COMPLETE", "STUCK"]
- "command": The exact debugger command to run (if action is CONTINUE)
- "reasoning": Why you chose this command
- "finding": Any important finding discovered (optional)

Guidelines:
1. Start with basic commands (run, backtrace, info registers)
2. Set breakpoints at suspicious locations
3. Examine variables and memory
4. Step through code if needed
5. Use 'info' commands to gather information
6. If goal is achieved, set action to "COMPLETE"
7. If stuck or can't proceed, set action to "STUCK"

Common debugging patterns:
- Segfault: backtrace, info registers, examine memory at crash point
- Logic error: breakpoints, step, print variables
- Performance: profile, examine hot paths
- Memory leak: info heap, examine allocations

Respond ONLY with valid JSON, no other text."""

        try:
            response, _ = self.llm.chat(prompt)
            
            # Parse JSON response
            # Try to extract JSON from response
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            if json_start >= 0 and json_end > json_start:
                json_str = response[json_start:json_end]
                action_data = json.loads(json_str)
                return action_data
            else:
                # Fallback if JSON parsing fails
                return {
                    'action': 'STUCK',
                    'reason': 'Failed to parse BOB response',
                    'command': '',
                    'reasoning': ''
                }
                
        except Exception as e:
            print(f"⚠️  Error getting next action from BOB: {e}")
            # Fallback to basic debugging sequence
            if step_number == 1:
                return {
                    'action': 'CONTINUE',
                    'command': 'run',
                    'reasoning': 'Start program execution'
                }
            elif step_number == 2:
                return {
                    'action': 'CONTINUE',
                    'command': 'backtrace',
                    'reasoning': 'Get stack trace'
                }
            else:
                return {
                    'action': 'STUCK',
                    'reason': f'Error communicating with BOB: {str(e)}',
                    'command': '',
                    'reasoning': ''
                }
    
    def _analyze_output(self, command: str, output: str, reasoning: str) -> str:
        """
        Ask IBM BOB to analyze the output of a debugging command
        
        Returns:
            Analysis string
        """
        prompt = f"""Analyze this debugging command output:

COMMAND: {command}
REASONING: {reasoning}

OUTPUT:
{output[:2000]}

Provide a brief analysis (2-3 sentences) of what this output tells us about the program state.
Focus on:
- What we learned
- Any anomalies or issues found
- Whether this helps achieve the debugging goal

Keep it concise and technical."""

        try:
            analysis, _ = self.llm.chat(prompt)
            return analysis.strip()
        except Exception as e:
            return f"Analysis unavailable: {str(e)}"
    
    def _handle_error(self, command: str, error: str) -> Dict:
        """
        Ask IBM BOB how to handle an error during debugging
        
        Returns:
            Dict with 'can_continue' and 'reason'
        """
        prompt = f"""A debugging command failed:

COMMAND: {command}
ERROR: {error}

Can we continue debugging or should we stop?

Respond with JSON:
{{"can_continue": true/false, "reason": "explanation"}}"""

        try:
            response, _ = self.llm.chat(prompt)
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            if json_start >= 0 and json_end > json_start:
                json_str = response[json_start:json_end]
                return json.loads(json_str)
        except:
            pass
        
        # Default: try to continue
        return {'can_continue': True, 'reason': 'Attempting to continue despite error'}
    
    def _build_context(self) -> str:
        """Build context string from previous debugging steps"""
        if not self.current_session.steps:
            return "No previous steps yet."
        
        # Include last 5 steps for context
        recent_steps = self.current_session.steps[-5:]
        context_parts = []
        
        for step in recent_steps:
            context_parts.append(
                f"Step {step.step_number}: {step.command}\n"
                f"Output: {step.output[:300]}{'...' if len(step.output) > 300 else ''}\n"
                f"Analysis: {step.analysis}\n"
            )
        
        return "\n".join(context_parts)
    
    def _add_step(self, command: str, output: str, analysis: str):
        """Add a debugging step to the current session"""
        if self.current_session:
            step = DebugStep(
                step_number=len(self.current_session.steps) + 1,
                command=command,
                output=output,
                analysis=analysis
            )
            self.current_session.steps.append(step)
    
    def _finalize_session(self):
        """Generate final summary of debugging session"""
        if not self.current_session:
            return
        
        self.current_session.end_time = datetime.now().isoformat()
        
        print(f"\n{'='*80}")
        print(f"📊 GENERATING DEBUGGING SUMMARY")
        print(f"{'='*80}\n")
        
        # Ask BOB to generate comprehensive summary
        summary = self._generate_summary()
        self.current_session.summary = summary
        
        # Print summary
        print(f"\n{'='*80}")
        print(f"📋 AUTONOMOUS DEBUGGING SESSION SUMMARY")
        print(f"{'='*80}")
        print(f"\nSession ID: {self.current_session.session_id}")
        print(f"Program: {self.current_session.program}")
        print(f"Goal: {self.current_session.initial_goal}")
        print(f"Total Steps: {len(self.current_session.steps)}")
        print(f"Duration: {self._calculate_duration()}")
        print(f"\n{summary}")
        print(f"\n{'='*80}\n")
    
    def _generate_summary(self) -> str:
        """Ask IBM BOB to generate a comprehensive debugging summary"""
        steps_summary = "\n".join([
            f"{i+1}. {step.command}: {step.analysis}"
            for i, step in enumerate(self.current_session.steps)
        ])
        
        findings_summary = "\n".join([
            f"- {finding}"
            for finding in self.current_session.findings
        ])
        
        prompt = f"""Generate a comprehensive debugging session summary.

DEBUGGING GOAL: {self.current_session.initial_goal}
PROGRAM: {self.current_session.program}
TOTAL STEPS: {len(self.current_session.steps)}

STEPS TAKEN:
{steps_summary}

KEY FINDINGS:
{findings_summary if findings_summary else "None recorded"}

Create a summary with these sections:
1. OBJECTIVE: What we were trying to find
2. APPROACH: High-level debugging strategy used
3. KEY FINDINGS: Important discoveries (bugs, issues, root causes)
4. TECHNICAL DETAILS: Relevant technical information (addresses, values, stack traces)
5. CONCLUSION: What was learned and whether goal was achieved
6. RECOMMENDATIONS: Next steps or fixes to apply

Keep it concise but informative. Use technical language."""

        try:
            summary, _ = self.llm.chat(prompt)
            return summary
        except Exception as e:
            return f"Summary generation failed: {str(e)}\n\nPlease review the debugging steps manually."
    
    def _calculate_duration(self) -> str:
        """Calculate session duration"""
        if not self.current_session.end_time:
            return "Unknown"
        
        from datetime import datetime
        start = datetime.fromisoformat(self.current_session.start_time)
        end = datetime.fromisoformat(self.current_session.end_time)
        duration = end - start
        
        minutes = int(duration.total_seconds() / 60)
        seconds = int(duration.total_seconds() % 60)
        
        return f"{minutes}m {seconds}s"
    
    def save_session(self, filepath: str):
        """Save debugging session to file"""
        if not self.current_session:
            return
        
        session_data = {
            'session_id': self.current_session.session_id,
            'program': self.current_session.program,
            'debugger_type': self.current_session.debugger_type,
            'initial_goal': self.current_session.initial_goal,
            'start_time': self.current_session.start_time,
            'end_time': self.current_session.end_time,
            'total_steps': len(self.current_session.steps),
            'findings': self.current_session.findings,
            'summary': self.current_session.summary,
            'steps': [
                {
                    'step_number': step.step_number,
                    'command': step.command,
                    'output': step.output,
                    'analysis': step.analysis,
                    'timestamp': step.timestamp
                }
                for step in self.current_session.steps
            ]
        }
        
        with open(filepath, 'w') as f:
            json.dump(session_data, f, indent=2)
        
        print(f"💾 Session saved to: {filepath}")

# Made with Bob
