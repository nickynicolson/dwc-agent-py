"""
dwc-agent-py: A Python port of the Ruby dwc_agent gem for parsing Darwin Core agent strings.
Parse collector names from biodiversity specimen data.
"""

from .parser import DwcAgent, parse_agent, parse_agents

__version__ = "0.1.0"
__all__ = ["DwcAgent", "parse_agent", "parse_agents"]