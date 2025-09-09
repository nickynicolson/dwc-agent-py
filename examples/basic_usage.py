#!/usr/bin/env python3
"""
Basic usage example for dwc-agent-py library
"""

import sys
import os

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from dwc_agent import parse_agent, parse_agents

# Example agent strings from biodiversity data
agent_strings = [
    "John Smith",
    "Smith, John A. (1920-1990) [123]",
    "J. R. R. Tolkien",
    "Harvard University",
    "Smith, John and Brown, Jane [456]",
    "van der Berg, Pieter C. [789]"
]

print("Darwin Core Agent Parser Examples:")
print("=" * 50)

for i, agent_string in enumerate(agent_strings, 1):
    result = parse_agent(agent_string)
    print(f"\nExample {i}: '{agent_string}'")
    print(f"Parsed {len(result.agents)} agents:")
    
    for j, agent in enumerate(result.agents, 1):
        print(f"  Agent {j}: {agent}")
        print(f"  Details: {agent.to_dict()}")