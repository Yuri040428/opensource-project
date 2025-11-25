import requests
from bs4 import BeautifulSoup
import time, json, random
from urllib.parse import urljoin
from tqdm import tqdm

BASE_URL="https://www.catch.co.kr"
LIST_URL="https://www.catch.co.kr/Recruit/Recruit_List?page={page}"

HEADERS={"User-Agent":"Mozilla/5.0"}

def fetch(url):
    r=requests.get(url,headers=HEADERS,timeout=10)
    r.raise_for_status()
    return r.text

def parse_list_page(html):
    soup=BeautifulSoup(html,"html.parser")
    cards=soup.select("div.recruit-info > a")
    results=[]
    for c in cards:
        href=c.get("href")
        title=c.select_one("h3").get_text(strip=True) if c.select_one("h3") else ""
        company=c.select_one(".cmp-name").get_text(strip=True) if c.select_one(".cmp-name") else ""
        results.append({"title":title,"company":company,"url":urljoin(BASE_URL,href)})
    return results

def parse_detail_page(html):
    soup=BeautifulSoup(html,"html.parser")
    desc=soup.select_one("div.recruit-detail").get_text("\n",strip=True) if soup.select_one("div.recruit-detail") else ""
    skills=[s.get_text(strip=True) for s in soup.select(".tag-wrap span")]
    posted=soup.select_one(".date").get_text(strip=True) if soup.select_one(".date") else ""
    loc=soup.select_one(".work-place").get_text(strip=True) if soup.select_one(".work-place") else ""
    return {"description":desc,"skills":skills,"posted":posted,"location":loc}

def scrape(start=1,end=2,out="catch_jobs.json"):
    data=[]
    for p in tqdm(range(start,end+1)):
        html=fetch(LIST_URL.format(page=p))
        jobs=parse_list_page(html)
        for j in jobs:
            time.sleep(random.uniform(1,2))
            dhtml=fetch(j["url"])
            j.update(parse_detail_page(dhtml))
            data.append(j)
        time.sleep(random.uniform(1,2))
    with open(out,"w",encoding="utf-8") as f:
        json.dump(data,f,ensure_ascii=False,indent=2)
    print("saved",out)

if __name__=="__main__":
    scrape()
