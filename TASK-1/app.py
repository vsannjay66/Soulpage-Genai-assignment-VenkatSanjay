import streamlit as st
from orchestrator.orchestrator import Orchestrator

st.set_page_config(
    page_title="Multi-Company Intelligence", 
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("Multi-Company Financial Intelligence System")
st.caption("Comprehensive financial analysis powered by AI")

# Sidebar
with st.sidebar:
    st.header("Settings")
    st.info("Enter company names to get detailed financial analysis")
    
    st.divider()
    
    st.markdown("""
    ### Analysis Includes:
    - Company Overview
    - Financial Performance
    - Stock Metrics
    - Valuation Analysis
    - Recent News
    - Analyst Recommendations
    - Investment Outlook
    """)

# Main input
st.write("### Enter Company Names")
company_input = st.text_input(
    "Separate multiple companies with commas",
    placeholder="Example: Apple, Tesla, Microsoft, Google"
)

col1, col2 = st.columns([1, 5])
with col1:
    analyze_button = st.button("Analyze", type="primary", use_container_width=True)
with col2:
    if company_input:
        st.caption(f"Will analyze: {', '.join([c.strip() for c in company_input.split(',') if c.strip()])}")

if analyze_button:
    if not company_input.strip():
        st.error("Please enter at least one company name.")
    else:
        companies = [c.strip() for c in company_input.split(",") if c.strip()]
        
        st.info(f"Analyzing {len(companies)} {'company' if len(companies) == 1 else 'companies'}...")
        
        with st.spinner("Collecting data and generating analysis..."):
            orchestrator = Orchestrator()
            results = orchestrator.run(companies)
        
        st.success(f"Analysis complete for {len(results)} {'company' if len(results) == 1 else 'companies'}!")
        
        # Display results
        for idx, result in enumerate(results, 1):
            st.markdown("---")
            
            # Company Header
            col1, col2, col3 = st.columns([2, 1, 1])
            with col1:
                st.subheader(f"{idx}. {result['company']}")
            with col2:
                if result.get("raw_data") and "ticker" in result["raw_data"]:
                    st.metric("Ticker", result["raw_data"]["ticker"])
            with col3:
                if result.get("raw_data") and "current_price" in result["raw_data"]:
                    price = result["raw_data"]["current_price"].get("current", "N/A")
                    st.metric("Price", f"${price}")
            
            # Tabs for organized display
            tab1, tab2, tab3 = st.tabs(["Analysis", "Raw Data", "News"])
            
            with tab1:
                st.markdown("### Comprehensive Analysis")
                analysis_text = result.get("analysis", "No analysis available")
                st.markdown(analysis_text)
            
            with tab2:
                raw_data = result.get("raw_data", {})
                
                if "error" in raw_data:
                    st.error(f"Error: {raw_data['error']}")
                else:
                    # Display data in organized sections
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("#### Company Info")
                        if "info" in raw_data:
                            st.json(raw_data["info"])
                        
                        st.markdown("#### Current Price")
                        if "current_price" in raw_data:
                            st.json(raw_data["current_price"])
                        
                        st.markdown("#### Financials")
                        if "financials" in raw_data:
                            st.json(raw_data["financials"])
                    
                    with col2:
                        st.markdown("#### Price History")
                        if "price_history" in raw_data:
                            st.json(raw_data["price_history"])
                        
                        st.markdown("#### Key Metrics")
                        if "metrics" in raw_data:
                            st.json(raw_data["metrics"])
                        
                        st.markdown("#### Dividends")
                        if "dividends" in raw_data:
                            st.json(raw_data["dividends"])
                    
                    st.markdown("#### Analyst Recommendations")
                    if "recommendations" in raw_data:
                        st.json(raw_data["recommendations"])
            
            with tab3:
                st.markdown("### Recent News")
                if "news" in raw_data and raw_data["news"]:
                    for news_item in raw_data["news"]:
                        if isinstance(news_item, dict) and "title" in news_item:
                            with st.expander(f"{news_item['title']}"):
                                st.write(f"**Publisher:** {news_item.get('publisher', 'N/A')}")
                                st.write(f"**Published:** {news_item.get('published', 'N/A')}")
                                if news_item.get('link'):
                                    st.markdown(f"[Read full article]({news_item['link']})")
                else:
                    st.info("No recent news available")

# Footer
st.markdown("---")
st.caption("Tip: Enter multiple companies separated by commas for comparative analysis")