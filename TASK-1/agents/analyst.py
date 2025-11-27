import os
from openai import OpenAI

class AnalystAgent:
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY","***place_your_key_here***")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable is not set.")
        self.client = OpenAI(api_key=api_key)
    def run(self, collected_data):

        # If collector returned an error → stop analyzing
        if "error" in collected_data and collected_data["error"]:
            return collected_data["error"]

        # SAFELY extract values
        company = collected_data.get("company", "Unknown")
        price = collected_data.get("stock_price", {}).get("current", "Not Available")
        news = collected_data.get("news", [])
        news_str = "\n".join([f"- {item['title']}" for item in news]) if news else "No recent news"

        prompt = f"""
Analyze this company:

Company: {company}
Stock Price: {price}
News:
{news_str}

Provide:
1. Summary
2. Impact of News
3. Risks
4. Market Outlook
"""

        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
        )

        return response.choices[0].message.content
