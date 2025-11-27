# Task 1 — Multi-Agent System (LangChain)

## Overview
This system uses 2 collaborating agents:
1. Data Collector Agent – fetches company data
2. Analyst Agent – generates insights using LLM
3. Orchestrator – controls multi-step workflow

## Architecture
User → Orchestrator → Agent 1 → Agent 2 → Final Response

## How to Run
pip install -r requirements.txt
streamlit run app.py

## Example
Input: Apple
Output: Market summary + risks + insights

## important:
place open_ai_key or create .env file