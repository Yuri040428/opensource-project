import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np

df=pd.read_pickle("/mnt/data/job-trend-project-full/catch_jobs_clean.pkl")
texts=df["clean"].fillna("")

tf=TfidfVectorizer(max_features=500)
X=tf.fit_transform(texts)
scores=np.asarray(X.sum(axis=0)).ravel()
terms=tf.get_feature_names_out()
top_idx=np.argsort(scores)[::-1][:30]

for t,s in zip(terms[top_idx],scores[top_idx]):
    print(t,int(s))
