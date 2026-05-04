"""
Prompt Chaining with CrewAI
===========================
Demonstrates sequential task decomposition where each task's output
feeds into the next task. A system architecture is analyzed for
security flaws, risks are prioritized, and a mitigation plan is drafted.
"""

from crewai import Agent, Task, Crew, Process

# Agents (each handles one step in the chain)

security_analyst = Agent(
    role="Senior Security Analyst",
    goal="Identify potential security vulnerabilities in system architecture notes",
    backstory="You are a cybersecurity expert with decades of experience in threat modeling and vulnerability assessment.",
    verbose=True,
)

risk_assessor = Agent(
    role="Risk Assessment Specialist",
    goal="Prioritize identified vulnerabilities based on impact and likelihood",
    backstory="You excel at quantifying risk and helping teams focus on the most critical security threats first.",
    verbose=True,
)

mitigation_planner = Agent(
    role="Security Mitigation Architect",
    goal="Draft a clear, actionable mitigation plan for top-priority risks",
    backstory="You specialize in creating practical security roadmaps that balance protection with operational efficiency.",
    verbose=True,
)

# Tasks (chained sequentially)

SYSTEM_SPEC = """
Cloud Infrastructure Overview:
1. Public-facing S3 bucket 'company-backups' allows 'ListObject' for all users.
2. Web servers running on Ubuntu 18.04 (LTS expired).
3. Database access uses a shared 'admin' account across all microservices.
4. No Multi-Factor Authentication (MFA) required for SSH access to production.
5. API Gateway lacks rate limiting, exposing internal endpoints to potential brute-force.
"""

task_analyze = Task(
    description=f"Analyze the following system specification for security flaws:\n{SYSTEM_SPEC}",
    expected_output="A detailed list of potential security vulnerabilities found in the architecture.",
    agent=security_analyst,
)

task_prioritize = Task(
    description=(
        "Using the list of vulnerabilities from the previous task, identify the top 3 "
        "most critical risks. For each risk, provide a severity rating and justification."
    ),
    expected_output="A ranked list of the top 3 risks with severity levels.",
    agent=risk_assessor,
    context=[task_analyze],  # <-- chaining: uses output from task_analyze
)

task_plan = Task(
    description=(
        "Draft a concise mitigation roadmap for the top 3 risks identified in the "
        "previous task. Provide 1-2 practical steps for each."
    ),
    expected_output="A professional security mitigation plan ready for engineering review.",
    agent=mitigation_planner,
    context=[task_prioritize],  # <-- chaining: uses output from task_prioritize
)

#  Crew (sequential process enforces the chain)

crew = Crew(
    agents=[security_analyst, risk_assessor, mitigation_planner],
    tasks=[task_analyze, task_prioritize, task_plan],
    process=Process.sequential,
    verbose=True,
)

import sys
import re

class Tee(object):
    def __init__(self, terminal, file):
        self.terminal = terminal
        self.file = file
        # Regex to strip ANSI escape sequences (colors, formatting)
        self.ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')

    def write(self, obj):
        self.terminal.write(obj)
        # Strip ANSI codes for the file only
        clean_obj = self.ansi_escape.sub('', obj) if isinstance(obj, str) else obj
        self.file.write(clean_obj)

    def flush(self):
        self.terminal.flush()
        self.file.flush()

if __name__ == "__main__":
    # Open the output file
    f = open("crewai/output.txt", "w", encoding="utf-8")
    original_stdout = sys.stdout
    sys.stdout = Tee(sys.stdout, f)

    try:
        result = crew.kickoff()
        
        # Print to console (and file via Tee)
        print("\n" + "=" * 60)
        print("FINAL OUTPUT (Security Mitigation Plan):")
        print("=" * 60)
        print(result)
        
        print(f"\nFull log successfully saved to crewai/output.txt")
    finally:
        sys.stdout = original_stdout
        f.close()
