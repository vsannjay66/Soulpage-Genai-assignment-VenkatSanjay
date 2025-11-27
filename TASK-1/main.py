from orchestrator.orchestrator import Orchestrator

if __name__ == "__main__":
    print("Multi-Company Intelligence System ")
    company_input = input("Enter company names (comma separated): ")

    companies = [c.strip() for c in company_input.split(",")]

    orchestrator = Orchestrator()
    results = orchestrator.run(companies)

    for result in results:
        print("\n")
        print(f"COMPANY: {result['company']}")
        print("RAW DATA ")
        print(result["raw_data"])
        print("\nANALYSIS")
        print(result["analysis"])
        print("==============================")
