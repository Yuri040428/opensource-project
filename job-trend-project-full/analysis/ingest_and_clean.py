import json, re, pandas as pd
from konlpy.tag import Okt

okt=Okt()

def clean(t):
    t=re.sub(r"[^가-힣a-zA-Z0-9\s]"," ",t)
    return re.sub(r"\s+"," ",t).strip()

def tokenize(t):
    stop={"채용","모집","자격","경력"}
    return [n for n in okt.nouns(t) if len(n)>1 and n not in stop]

df=None
with open("/mnt/data/job-trend-project-full/catch_jobs.json","r",encoding="utf-8") as f:
    data=json.load(f)
df=pd.DataFrame(data)
df["clean"]=df["description"].fillna("").map(clean)
df["tokens"]=df["clean"].map(tokenize)
df.to_pickle("/mnt/data/job-trend-project-full/catch_jobs_clean.pkl")
print("saved clean pkl")
