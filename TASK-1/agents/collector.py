import yfinance as yf
from yahooquery import search
from datetime import datetime


# ----------------------------
# Data Collector Agent
# ----------------------------
class DataCollectorAgent:
    """Robust agent to collect comprehensive financial data"""

    def __init__(self):
        self.name = "DataCollectorAgent"

    def search_company(self, company_name: str):
        """Search for company ticker symbol"""
        try:
            results = search(company_name)
            if results and "quotes" in results and len(results["quotes"]) > 0:
                return results["quotes"][0]["symbol"]
            return None
        except Exception as e:
            print(f"Search error for {company_name}: {e}")
            return None

    def collect_comprehensive_data(self, company_name: str) -> dict:
        """Collect comprehensive financial data about a company"""
        try:
            ticker = self.search_company(company_name)
            if not ticker:
                return {
                    "company": company_name,
                    "ticker": "Not Available",
                    "stock_price": {"current": "Not Available"},
                    "news": [],
                    "error": f"Company '{company_name}' not found"
                }

            stock = yf.Ticker(ticker)

            return {
                "company": company_name,
                "ticker": ticker,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "stock_price": self._get_current_price(stock),
                "price_history": self._get_price_history(stock),
                "financials": self._get_financials(stock),
                "metrics": self._get_key_metrics(stock),
                "news": self._get_recent_news(stock),
                "recommendations": self._get_recommendations(stock),
                "dividends": self._get_dividends(stock),
            }

        except Exception as e:
            return {
                "company": company_name,
                "ticker": ticker if 'ticker' in locals() else "Not Available",
                "stock_price": {"current": "Not Available"},
                "news": [],
                "error": str(e)
            }

    # ----------------------------
    # Internal Methods
    # ----------------------------
    def _get_current_price(self, stock) -> dict:
        """Get current stock price and changes"""
        try:
            info = stock.info
            price = info.get("currentPrice") or info.get("regularMarketPrice") or "Not Available"
            return {
                "current": price,
                "previous_close": info.get("previousClose", "Not Available"),
                "open": info.get("open", "Not Available"),
                "day_high": info.get("dayHigh", "Not Available"),
                "day_low": info.get("dayLow", "Not Available"),
                "52_week_high": info.get("fiftyTwoWeekHigh", "Not Available"),
                "52_week_low": info.get("fiftyTwoWeekLow", "Not Available"),
                "volume": info.get("volume", "Not Available"),
                "market_cap": info.get("marketCap", "Not Available"),
            }
        except Exception as e:
            return {"current": "Not Available", "error": str(e)}

    def _get_price_history(self, stock) -> dict:
        """Get historical price data"""
        try:
            hist = stock.history(period="6mo")
            if hist.empty:
                return {"error": "No historical data"}

            close = hist['Close']
            vol = hist['Volume']

            return {
                "6_month_return": f"{((close[-1] / close[0] - 1) * 100):.2f}%" if len(close) > 0 else "N/A",
                "1_month_return": f"{((close[-1] / close[-22] - 1) * 100):.2f}%" if len(close) > 22 else "N/A",
                "avg_volume_6m": f"{vol.mean():.0f}" if len(vol) > 0 else "N/A",
                "price_volatility": f"{close.std():.2f}" if len(close) > 0 else "N/A",
                "highest_price_6m": f"{hist['High'].max():.2f}" if not hist.empty else "N/A",
                "lowest_price_6m": f"{hist['Low'].min():.2f}" if not hist.empty else "N/A",
            }
        except Exception as e:
            return {"error": str(e)}

    def _get_financials(self, stock) -> dict:
        """Get financial statements"""
        try:
            info = stock.info
            return {
                "revenue": info.get("totalRevenue", "N/A"),
                "revenue_growth": f"{info.get('revenueGrowth', 0) * 100:.2f}%" if info.get('revenueGrowth') else "N/A",
                "gross_profit": info.get("grossProfits", "N/A"),
                "ebitda": info.get("ebitda", "N/A"),
                "net_income": info.get("netIncomeToCommon", "N/A"),
                "earnings_per_share": info.get("trailingEps", "N/A"),
                "profit_margin": f"{info.get('profitMargins', 0) * 100:.2f}%" if info.get('profitMargins') else "N/A",
                "operating_margin": f"{info.get('operatingMargins', 0) * 100:.2f}%" if info.get('operatingMargins') else "N/A",
            }
        except Exception as e:
            return {"error": str(e)}

    def _get_key_metrics(self, stock) -> dict:
        """Get key valuation and performance metrics"""
        try:
            info = stock.info
            return {
                "pe_ratio": info.get("trailingPE", "N/A"),
                "forward_pe": info.get("forwardPE", "N/A"),
                "peg_ratio": info.get("pegRatio", "N/A"),
                "price_to_book": info.get("priceToBook", "N/A"),
                "debt_to_equity": info.get("debtToEquity", "N/A"),
                "current_ratio": info.get("currentRatio", "N/A"),
                "roe": f"{info.get('returnOnEquity', 0) * 100:.2f}%" if info.get('returnOnEquity') else "N/A",
                "roa": f"{info.get('returnOnAssets', 0) * 100:.2f}%" if info.get('returnOnAssets') else "N/A",
                "beta": info.get("beta", "N/A"),
            }
        except Exception as e:
            return {"error": str(e)}

    def _get_recent_news(self, stock) -> list:
        """Get recent news articles"""
        try:
            news = stock.news
            if not news:
                return []

            recent_news = []
            for item in news[:5]:
                timestamp = item.get("providerPublishTime")
                published = datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M") if timestamp else "N/A"
                recent_news.append({
                    "title": item.get("title", "N/A"),
                    "publisher": item.get("publisher", "N/A"),
                    "link": item.get("link", "N/A"),
                    "published": published
                })
            return recent_news
        except Exception as e:
            return [{"error": str(e)}]

    def _get_recommendations(self, stock) -> dict:
        """Get analyst recommendations"""
        try:
            recs = stock.recommendations
            if recs is None or recs.empty:
                return {"error": "No recommendations available"}

            latest = recs.tail(10)
            return {
                "buy_count": len(latest[latest['To Grade'].str.contains('Buy', case=False, na=False)]),
                "hold_count": len(latest[latest['To Grade'].str.contains('Hold', case=False, na=False)]),
                "sell_count": len(latest[latest['To Grade'].str.contains('Sell', case=False, na=False)]),
                "latest_action": latest.iloc[-1]['To Grade'] if not latest.empty else "N/A",
                "latest_firm": latest.iloc[-1]['Firm'] if not latest.empty else "N/A",
            }
        except Exception as e:
            return {"error": str(e)}

    def _get_dividends(self, stock) -> dict:
        """Get dividend information"""
        try:
            info = stock.info
            dividends = stock.dividends
            return {
                "dividend_yield": f"{info.get('dividendYield', 0) * 100:.2f}%" if info.get('dividendYield') else "N/A",
                "dividend_rate": info.get("dividendRate", "N/A"),
                "payout_ratio": f"{info.get('payoutRatio', 0) * 100:.2f}%" if info.get('payoutRatio') else "N/A",
                "ex_dividend_date": info.get("exDividendDate", "N/A"),
                "last_dividend": dividends.iloc[-1] if not dividends.empty else "N/A",
            }
        except Exception as e:
            return {"error": str(e)}


# ----------------------------
# Analyst Agent
# ----------------------------
class AnalystAgent:
    """Simple Analyst Agent that safely reads stock data"""

    def run(self, collected_data: dict) -> str:
        # Handle error from collector
        if "error" in collected_data and collected_data["error"]:
            return f"Error: {collected_data['error']}"

        # Safely get keys
        company = collected_data.get("company", "Unknown")
        price = collected_data.get("stock_price", {}).get("current", "Not Available")
        news = collected_data.get("news", [])

        analysis = f"""
        Company: {company}
        Current Stock Price: {price}
        Recent News: {news if news else 'No recent news'}

        Summary:
        - Provide insights on company performance
        - Analyze impact of news
        - Identify risks
        - Market outlook
        """
        return analysis


# ----------------------------
# Example Usage
# ----------------------------
if __name__ == "__main__":
    collector = DataCollectorAgent()
    analyst = AnalystAgent()

    company_name = "Apple"
    data = collector.collect_comprehensive_data(company_name)
    print("Collected Data:", data)

    analysis = analyst.run(data)
    print("\nAnalysis:\n", analysis)
