import streamlit as st
import pandas as pd
import google.generativeai as genai
from dotenv import load_dotenv
import os
from memory.memory_manager import save_memory, load_memory
from duckduckgo_search import DDGS

# Load environment variables
load_dotenv()

# Configure Gemini
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# Create Gemini model
model = genai.GenerativeModel("gemini-2.5-flash")
def web_search(query):

    with DDGS() as ddgs:
        results = list(ddgs.text(query, max_results=3))

    return results

# Streamlit UI
st.title("Healthcare Pipeline AI Assistant")
st.write("Ask questions about the pipeline data")

# Load datasets
roster_data = pd.read_csv("data/roster_processing_details.csv")
metrics_data = pd.read_csv("data/aggregated_operational_metrics.csv")

# Ask AI question
question = st.text_input("Ask a question about the pipeline:")

if question:
    prompt = f"""
You are a healthcare data assistant.

Use the following data insights to answer the question.

Total roster files: {len(roster_data)}
Total failures: {roster_data['IS_FAILED'].sum() if 'IS_FAILED' in roster_data.columns else 0}

Market failure data:
{metrics_data.groupby('MARKET')['FIRST_ITER_FAIL_CNT'].sum().to_dict() if 'MARKET' in metrics_data.columns else 'No market data'}

User Question:
{question}
"""

    response = model.generate_content(prompt)
    save_memory(question, response.text)
    st.write(response.text)

# -----------------------------------
# Basic Data Insights
# -----------------------------------

st.subheader("Basic Pipeline Insights")

total_files = len(roster_data)
failed_files = roster_data["IS_FAILED"].sum() if "IS_FAILED" in roster_data.columns else 0

st.write("Total roster files processed:", total_files)
st.write("Total failed files:", failed_files)
st.subheader("🤖 AI Pipeline Analysis")

analysis_prompt = f"""
You are a healthcare operations AI agent.

Here is the pipeline data summary:

Total roster files processed: {total_files}
Total failed files: {failed_files}

Market failure counts:
{metrics_data.groupby('MARKET')['FIRST_ITER_FAIL_CNT'].sum().to_dict() if 'MARKET' in metrics_data.columns else "No market data"}

Provide:

1. Key insights from the pipeline data
2. Possible problems in the pipeline
3. Recommended actions to improve pipeline performance
"""

analysis = model.generate_content(analysis_prompt)

st.write(analysis.text)



# 🚨 AI ALERT SYSTEM (paste here)

st.subheader("🚨 AI Pipeline Alerts")
st.subheader("🧠 AI Recommended Actions")

recommendation_prompt = f"""
You are a healthcare operations AI advisor.

Pipeline statistics:
Total files processed: {total_files}
Total failed files: {failed_files}

Failure rate: {(failed_files/total_files)*100:.2f}%

Market failure counts:
{metrics_data.groupby('MARKET')['FIRST_ITER_FAIL_CNT'].sum().to_dict() if 'MARKET' in metrics_data.columns else "No market data"}

Provide 3 short actionable recommendations for healthcare pipeline managers to reduce failures and improve system performance.
"""

recommendations = model.generate_content(recommendation_prompt)

st.write(recommendations.text)

failure_rate = (failed_files / total_files) * 100

if failure_rate > 3:
    st.error(f"High pipeline failure rate detected: {failure_rate:.2f}%")

    alert_prompt = f"""
    The healthcare pipeline failure rate is {failure_rate:.2f}%.

    Explain:
    1. Why this might be happening
    2. What risks this creates
    3. What actions should be taken
    """

    alert_response = model.generate_content(alert_prompt)

    st.write(alert_response.text)

else:
    st.success(f"Pipeline is operating normally. Failure rate: {failure_rate:.2f}%")
# -----------------------------------
# Chart: Failures by Market
# -----------------------------------

st.subheader("Failures by Market")

if "MARKET" in metrics_data.columns and "FIRST_ITER_FAIL_CNT" in metrics_data.columns:

    market_failures = metrics_data.groupby("MARKET")["FIRST_ITER_FAIL_CNT"].sum()

    st.bar_chart(market_failures)
    # -----------------------------------
# Web Search Tool
# -----------------------------------

st.subheader("🌐 Web Search Tool")

search_query = st.text_input("Search healthcare pipeline issues from the web")

if st.button("Run Web Search"):

    if search_query.strip() == "":
        st.warning("Please enter a search query")

    else:
        results = web_search(search_query)

        st.write("Top Web Results:")

        if len(results) == 0:
            st.write("No results found")

        for r in results:
            st.markdown(f"**{r['title']}**")
            st.markdown(r["href"])
            st.write("---")