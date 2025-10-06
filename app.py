import streamlit as st
import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

st.set_page_config(page_title="Network Job Dashboard", layout="wide")
st.title("🌐 Network & Security Engineer Job Dashboard")
st.caption("Shows latest jobs from Indeed and Dice every hour. Excludes cyber security & clearance roles.")

# Refresh interval (1 hour)
REFRESH_INTERVAL = 3600
if "last_refresh" not in st.session_state or time.time() - st.session_state.last_refresh > REFRESH_INTERVAL:
    st.session_state.last_refresh = time.time()

# Keywords for filtering
NETWORK_KEYWORDS = [
    "Network Engineer",
    "Network Security Engineer",
    "Network Administrator",
    "Network Operations Engineer",
    "Network Infrastructure Engineer",
    "Network Support Engineer"
]

EXCLUDE_TERMS = ["cyber", "clearance", "TS/SCI", "DoD"]

def job_matches_filters(title, summary=""):
    text = (title + " " + summary).lower()
    return not any(term in text for term in EXCLUDE_TERMS)

def fetch_indeed_jobs(location="United States", limit=10):
    jobs = []
    for keyword in NETWORK_KEYWORDS:
        url = f"https://www.indeed.com/jobs?q={keyword.replace(' ', '+')}&l={location}&limit={limit}"
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(r.text, "html.parser")
        for card in soup.select("a.tapItem"):
            title = card.select_one("h2.jobTitle span")
            company = card.select_one("span.companyName")
            summary = card.select_one("div.job-snippet")
            link = "https://www.indeed.com" + card.get("href")
            if title and job_matches_filters(title.text, summary.text if summary else ""):
                jobs.append({
                    "Platform": "Indeed",
                    "Title": f"[{title.text.strip()}]({link})",
                    "Company": company.text.strip() if company else "N/A",
                    "Keyword": keyword
                })
    return pd.DataFrame(jobs)

def fetch_dice_jobs(location="United States", limit=10):
    jobs = []
    for keyword in NETWORK_KEYWORDS:
        url = f"https://www.dice.com/jobs?q={keyword.replace(' ', '+')}&countryCode=US&radius=30&limit={limit}"
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(r.text, "html.parser")
        for card in soup.select("a.card-title-link"):
            title = card.text.strip()
            link = card.get("href")
            if job_matches_filters(title):
                jobs.append({
                    "Platform": "Dice",
                    "Title": f"[{title}]({link})",
                    "Company": "N/A",
                    "Keyword": keyword
                })
    return pd.DataFrame(jobs)

st.sidebar.header("Filters")
location = st.sidebar.text_input("Location", "United States")
limit = st.sidebar.slider("Jobs per site per keyword", 5, 50, 10)

tab1, tab2, tab3 = st.tabs(["All Jobs", "Indeed Only", "Dice Only"])

# Fetch data
indeed_df = fetch_indeed_jobs(location=location, limit=limit)
dice_df = fetch_dice_jobs(location=location, limit=limit)
combined_df = pd.concat([indeed_df, dice_df], ignore_index=True)

with tab1:
    st.subheader("All Combined Jobs (Network-related only)")
    st.write(combined_df.to_markdown(index=False), unsafe_allow_html=True)

with tab2:
    st.subheader("Indeed Jobs")
    st.write(indeed_df.to_markdown(index=False), unsafe_allow_html=True)

with tab3:
    st.subheader("Dice Jobs")
    st.write(dice_df.to_markdown(index=False), unsafe_allow_html=True)

# LinkedIn search link
st.markdown("---")
linkedin_search_url = f"https://www.linkedin.com/jobs/search/?keywords=Network%20Engineer%20OR%20Network%20Security%20Engineer&location={location.replace(' ', '%20')}"
st.markdown(f"[🔗 Open LinkedIn Search (Network & Network Security)]({linkedin_search_url})")

st.markdown(f"**Last updated:** {time.strftime('%Y-%m-%d %H:%M:%S')}")
st.info("⏳ Auto-refreshes every hour to show fresh results.")
