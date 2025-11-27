from agents.collector import DataCollectorAgent
from agents.analyst import AnalystAgent

class Orchestrator:
    """
    Orchestrator to manage data collection and analysis workflow
    """
    
    def __init__(self):
        self.collector = DataCollectorAgent()
        self.analyzer = AnalystAgent()
    
    def run(self, companies: list) -> list:
        """
        Run complete analysis pipeline for multiple companies
        
        Args:
            companies: List of company names
            
        Returns:
            List of results with raw data and analysis
        """
        results = []
        
        for company in companies:
            print(f"Processing {company}...")
            
            # Step 1: Collect data
            raw_data = self.collector.collect_comprehensive_data(company)
            
            # Step 2: Analyze data
            analysis = self.analyzer.run(raw_data)
            
            # Compile results
            result = {
                "company": company,
                "raw_data": raw_data,
                "analysis": analysis
            }
            
            results.append(result)
            print(f"✓ Completed {company}")
        
        return results