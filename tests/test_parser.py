import unittest
import sys
import os

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from dwc_agent.parser import DwcAgent, parse_agent, Collector, AgentType

class TestDwcAgentParser(unittest.TestCase):
    def setUp(self):
        self.parser = DwcAgent()
    
    def test_basic_agent_parsing(self):
        result = self.parser.parse("John Smith")
        self.assertEqual(len(result.agents), 1)
        self.assertEqual(result.agents[0].given, "John")
        self.assertEqual(result.agents[0].family, "Smith")
        self.assertEqual(result.agents[0].agent_type, AgentType.PERSON)
    
    def test_comma_separated_format(self):
        result = self.parser.parse("Smith, John")
        self.assertEqual(len(result.agents), 1)
        self.assertEqual(result.agents[0].given, "John")
        self.assertEqual(result.agents[0].family, "Smith")
    
    def test_with_dates(self):
        result = self.parser.parse("John Smith (1920-1990)")
        self.assertEqual(len(result.agents), 1)
        self.assertEqual(result.agents[0].given, "John")
        self.assertEqual(result.agents[0].family, "Smith")
        self.assertEqual(result.agents[0].dates, "1920-1990")
    
    def test_with_numbers(self):
        result = self.parser.parse("John Smith [123]")
        self.assertEqual(len(result.agents), 1)
        self.assertEqual(result.agents[0].given, "John")
        self.assertEqual(result.agents[0].family, "Smith")
        self.assertEqual(result.agents[0].number, "123")
    
    def test_multiple_agents(self):
        result = self.parser.parse("John Smith and Jane Brown")
        self.assertEqual(len(result.agents), 2)
        self.assertEqual(result.agents[0].given, "John")
        self.assertEqual(result.agents[0].family, "Smith")
        self.assertEqual(result.agents[1].given, "Jane")
        self.assertEqual(result.agents[1].family, "Brown")
    
    def test_initials(self):
        result = self.parser.parse("J. R. R. Tolkien")
        self.assertEqual(len(result.agents), 1)
        self.assertEqual(result.agents[0].initials, "J. R. R.")
        self.assertEqual(result.agents[0].family, "Tolkien")
    
    def test_organization_detection(self):
        result = self.parser.parse("Harvard University")
        self.assertEqual(len(result.agents), 1)
        self.assertEqual(result.agents[0].agent_type, AgentType.ORGANIZATION)
        self.assertEqual(result.agents[0].family, "Harvard University")
    
    def test_complex_agent_string(self):
        result = self.parser.parse("Smith, John A. (1920-1990) [123] and Brown, Jane M. [456]")
        self.assertEqual(len(result.agents), 2)
        
        # First agent
        self.assertEqual(result.agents[0].given, "John A.")
        self.assertEqual(result.agents[0].family, "Smith")
        self.assertEqual(result.agents[0].dates, "1920-1990")
        self.assertEqual(result.agents[0].number, "123")
        
        # Second agent
        self.assertEqual(result.agents[1].given, "Jane M.")
        self.assertEqual(result.agents[1].family, "Brown")
        self.assertEqual(result.agents[1].number, "456")

if __name__ == "__main__":
    unittest.main()