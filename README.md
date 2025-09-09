# Dwc-agent-py

A Python port of the Ruby dwc_agent gem for parsing Darwin Core agent strings from biodiversity data.

Built on top of namae-py - a Python port of the Ruby Namae name parser.

## Installation

```{bash}
pip install dwc-agent-py
```

This will automatically install the namae-py dependency.

## Usage

```python
from dwc_agent import parse_agent, parse_agents

# Parse a single agent string
result = parse_agent("Smith, John A. (1920-1990) [123]")
for agent in result.agents:
    print(f"Given: {agent.given}")
    print(f"Family: {agent.family}")
    print(f"Dates: {agent.dates}")
    print(f"Number: {agent.number}")

# Parse multiple agent strings
agent_strings = ["John Smith", "Jane Brown [456]"]
results = parse_agents(agent_strings)
```

## Features

- Parse Darwin Core agent strings (collector names)
- Built on namae-py for robust name parsing
- Extract family names, given names, initials
- Handle date ranges and collector numbers
- Support for multiple agents in single strings
- Organization detection (universities, museums, etc.)
- Handle various name formats and delimiters

## Dependencies

- namae-py>=0.1.0 - For core name parsing functionality

## License

MIT License - see LICENSE file for details.