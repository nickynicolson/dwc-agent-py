import re
from dataclasses import dataclass
from typing import List, Optional, Dict, Any, Union
from enum import Enum

from namae import parse_name, Name as NamaeName

class AgentType(Enum):
    PERSON = "person"
    ORGANIZATION = "organization"
    UNKNOWN = "unknown"

@dataclass
class Collector:
    family: Optional[str] = None
    given: Optional[str] = None
    initials: Optional[str] = None
    suffix: Optional[str] = None
    particle: Optional[str] = None
    dates: Optional[str] = None
    number: Optional[str] = None
    agent_type: AgentType = AgentType.UNKNOWN
    
    @classmethod
    def from_namae_name(cls, namae_name: NamaeName) -> 'Collector':
        """Create a Collector from a namae Name object"""
        collector = cls()
        collector.family = namae_name.family
        collector.given = namae_name.given
        collector.suffix = namae_name.suffix
        collector.particle = namae_name.particle
        collector.agent_type = AgentType.PERSON
        
        # Extract initials from given name
        if collector.given:
            initials = cls._extract_initials(collector.given)
            if initials:
                collector.initials = initials
                # Remove initials from given name if they were the only content
                if collector.given.strip() == initials.replace(' ', ''):
                    collector.given = None
        
        return collector
    
    @staticmethod
    def _extract_initials(given_name: str) -> Optional[str]:
        """Extract initials from given name"""
        # Match patterns like "J.", "J. R. R.", "A.B.C."
        initials_pattern = re.compile(r'\b([A-Z]\.(?:\s*[A-Z]\.)*)')
        matches = initials_pattern.findall(given_name)
        if matches:
            return ' '.join(matches[0].split())  # Normalize spacing
        return None
    
    def __str__(self) -> str:
        parts = []
        if self.given:
            parts.append(self.given)
        if self.family:
            parts.append(self.family)
        if self.dates:
            parts.append(f"({self.dates})")
        if self.number:
            parts.append(f"[{self.number}]")
        return " ".join(parts)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'family': self.family,
            'given': self.given,
            'initials': self.initials,
            'suffix': self.suffix,
            'particle': self.particle,
            'dates': self.dates,
            'number': self.number,
            'agent_type': self.agent_type.value
        }

@dataclass
class ParsingResult:
    agents: List[Collector]
    original_string: str
    confidence: float = 1.0
    
    def __str__(self) -> str:
        return f"Parsed {len(self.agents)} agents from: {self.original_string}"
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'agents': [agent.to_dict() for agent in self.agents],
            'original_string': self.original_string,
            'confidence': self.confidence
        }

class DwcAgent:
    def __init__(self):
        # Common patterns in collector names
        self.date_pattern = re.compile(r'\((\d{4}-\d{0,4}|\d{4})\)')
        self.number_pattern = re.compile(r'\[(\d+)\]')
        self.and_pattern = re.compile(r'\s+and\s+|\s*&\s*|\s*;\s*', re.IGNORECASE)
        self.comma_pattern = re.compile(r'\s*,\s*')
    
    def parse(self, agent_string: str) -> ParsingResult:
        """Parse a Darwin Core agent string into individual collectors"""
        if not agent_string or not agent_string.strip():
            return ParsingResult([], agent_string, 0.0)
        
        # Extract dates and numbers first
        dates = self._extract_dates(agent_string)
        numbers = self._extract_numbers(agent_string)
        
        # Clean the string
        clean_string = self._clean_agent_string(agent_string)
        
        # Split into potential individual agents
        agent_parts = self._split_agents(clean_string)
        
        collectors = []
        for i, agent_part in enumerate(agent_parts):
            collector = self._parse_single_agent(agent_part)
            
            # Assign dates and numbers if available
            if dates and i < len(dates):
                collector.dates = dates[i]
            if numbers and i < len(numbers):
                collector.number = numbers[i]
                
            collectors.append(collector)
        
        return ParsingResult(collectors, agent_string)
    
    def _extract_dates(self, agent_string: str) -> List[str]:
        """Extract date ranges from agent string"""
        return self.date_pattern.findall(agent_string)
    
    def _extract_numbers(self, agent_string: str) -> List[str]:
        """Extract collector numbers from agent string"""
        return self.number_pattern.findall(agent_string)
    
    def _clean_agent_string(self, agent_string: str) -> str:
        """Clean the agent string by removing extracted elements"""
        # Remove dates and numbers
        clean_string = self.date_pattern.sub('', agent_string)
        clean_string = self.number_pattern.sub('', clean_string)
        
        # Remove extra whitespace
        clean_string = re.sub(r'\s+', ' ', clean_string).strip()
        
        # Remove trailing commas and other artifacts
        clean_string = re.sub(r'[,\s]+$', '', clean_string)
        
        return clean_string
    
    def _split_agents(self, agent_string: str) -> List[str]:
        """Split agent string into individual agent components"""
        # Split on common delimiters
        parts = self.and_pattern.split(agent_string)
        
        # Further split on commas if needed
        result = []
        for part in parts:
            if ',' in part and len(part.split(',')) > 1:
                # Handle "Smith, John" vs "Smith, John, and Brown, Jane"
                comma_parts = self.comma_pattern.split(part)
                if len(comma_parts) % 2 == 0:
                    # Pair up family and given names
                    for i in range(0, len(comma_parts), 2):
                        result.append(f"{comma_parts[i]}, {comma_parts[i+1]}")
                else:
                    result.append(part)
            else:
                result.append(part)
        
        return [part.strip() for part in result if part.strip()]
    
    def _parse_single_agent(self, agent_part: str) -> Collector:
        """Parse a single agent string into a Collector object"""
        # Check if this might be an organization
        if self._is_organization(agent_part):
            collector = Collector()
            collector.agent_type = AgentType.ORGANIZATION
            collector.family = agent_part
            return collector
        
        # Use namae-py to parse the name
        namae_results = parse_name(agent_part)
        
        if not namae_results:
            # Fallback if namae can't parse it
            collector = Collector()
            collector.agent_type = AgentType.UNKNOWN
            collector.family = agent_part
            return collector
        
        # Convert namae Name objects to our Collector objects
        collectors = []
        for namae_name in namae_results:
            collector = Collector.from_namae_name(namae_name)
            collectors.append(collector)
        
        # For now, return the first collector (we'll handle multiple later)
        return collectors[0] if collectors else Collector()
    
    def _is_organization(self, agent_string: str) -> bool:
        """Check if the agent string represents an organization"""
        org_indicators = [
            'university', 'museum', 'institute', 'college', 'academy',
            'botanical', 'garden', 'survey', 'department', 'center', 'centre',
            'foundation', 'society', 'association', 'organization', 'team'
        ]
        
        lower_string = agent_string.lower()
        return any(indicator in lower_string for indicator in org_indicators)

# Convenience functions
def parse_agent(agent_string: str) -> ParsingResult:
    """Parse a single agent string"""
    return DwcAgent().parse(agent_string)

def parse_agents(agent_strings: List[str]) -> List[ParsingResult]:
    """Parse multiple agent strings"""
    parser = DwcAgent()
    return [parser.parse(agent_string) for agent_string in agent_strings]