import streamlit as st
import pandas as pd
import plotly.express as px
from collections import Counter

st.title("채용 트렌드 분석 대시보드")

df=pd.read_pickle("/mnt/data/job-trend-project-full/catch_jobs_clean.pkl")

all_tokens=[]
for toks in df["tokens"]:
    all_tokens+=toks

count=Counter(all_tokens)
top=pd.DataFrame(count.most_common(20),columns=["keyword","freq"])
st.subheader("Top Keywords")
st.bar_chart(top.set_index("keyword"))
