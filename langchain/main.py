"""
Prompt Chaining with LangChain
===============================
Demonstrates sequential prompt chaining using LCEL (LangChain Expression Language).
Each step is a focused prompt whose output feeds into the next.
"""

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)
parser = StrOutputParser()

# Step 1: Analyze Vulnerabilities
analyze_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a senior security analyst. Identify potential vulnerabilities in system architectures."),
    ("human", "Analyze this system specification for security flaws:\n{system_spec}"),
])

# Step 2: Prioritize Risks
prioritize_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a risk assessment specialist. Prioritize security vulnerabilities based on impact."),
    ("human", "From these vulnerabilities, identify the top 3 most critical risks with severity ratings:\n{vulnerabilities}"),
])

# Step 3: Mitigation Plan
plan_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a security mitigation architect. Create concise, actionable resolution steps."),
    ("human", "Draft a mitigation plan for these 3 risks, providing 1-2 steps for each:\n{risks}"),
])

# Chain them together with LCEL
chain = (
    analyze_prompt | llm | parser |                    # Step 1 → vulnerabilities
    (lambda vulnerabilities: {"vulnerabilities": vulnerabilities}) |
    prioritize_prompt | llm | parser |                 # Step 2 → risks
    (lambda risks: {"risks": risks}) |
    plan_prompt | llm | parser                         # Step 3 → mitigation plan
)

SYSTEM_SPEC = """
Cloud Infrastructure Overview:
1. Public-facing S3 bucket 'company-backups' allows 'ListObject' for all users.
2. Web servers running on Ubuntu 18.04 (LTS expired).
3. Database access uses a shared 'admin' account across all microservices.
4. No Multi-Factor Authentication (MFA) required for SSH access to production.
5. API Gateway lacks rate limiting, exposing internal endpoints to potential brute-force.
"""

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
    f = open("langchain/output.txt", "w", encoding="utf-8")
    original_stdout = sys.stdout
    sys.stdout = Tee(sys.stdout, f)

    try:
        result = chain.invoke({"system_spec": SYSTEM_SPEC})
        
        # Print to console (and file via Tee)
        print("\n" + "=" * 60)
        print("FINAL OUTPUT (Security Mitigation Plan):")
        print("=" * 60)
        print(result)
        
        print(f"\nFull log successfully saved to langchain/output.txt")
    finally:
        sys.stdout = original_stdout
        f.close()
