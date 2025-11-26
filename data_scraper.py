# data_scraper.py (크롤러 모듈)

import requests
from bs4 import BeautifulSoup

# 크롤링 대상 URL 설정 (실제 한국 IT 뉴스 페이지 URL로 변경 필요!)
TARGET_URL = "https://www.example.com/tech-news-korea"

def fetch_and_parse_news(url=TARGET_URL):
    """
    지정된 URL에서 HTML을 가져와 IT 뉴스 기사 데이터를 추출합니다.
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    # Mock 데이터 (실제 크롤링 실패 시 폴백으로 사용하거나, 테스트 시 사용)
    # 실제로는 이 부분을 지우고 requests.get을 사용해야 하지만, 지금은 구조 파악을 위해 임시로 Mock을 반환합니다.
    if 'example.com' in url:
        return [
            {'title': '가상 뉴스: Python과 AI, 클라우드 수요 폭발', 'summary': 'GPT와 같은 LLM 개발로 Python 생태계와 AWS 클라우드 인프라 엔지니어링 수요가 급증하고 있다.'},
            {'title': '가상 뉴스: React와 프런트엔드 혁신', 'summary': 'UX/UI 혁신을 위한 React, TypeScript 전문가 채용이 활발하며, 긍정적인 시장 분위기를 조성한다.'},
            {'title': '가상 뉴스: 일부 기업의 인력 감축 소식', 'summary': '시장 침체로 일부 기업이 인력 감축을 발표했지만, 핵심 AI 인력에 대한 투자는 오히려 증가하고 있다.'}
        ]
    
    # --- 실제 크롤링 로직 (현재는 임시로 주석 처리하거나, 주소 변경 시 활성화) ---
    """
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        articles = []
        
        # 실제 웹사이트의 CSS 선택자로 변경 필요!
        article_elements = soup.select('.news-list-item') 
        
        for element in article_elements[:10]:
            title_tag = element.select_one('.article-title a')
            summary_tag = element.select_one('.article-summary')
            
            articles.append({
                'title': title_tag.get_text(strip=True) if title_tag else "제목 없음",
                'summary': summary_tag.get_text(strip=True) if summary_tag else "텍스트 없음",
                'link': title_tag.get('href') if title_tag else "#"
            })
        return articles

    except requests.exceptions.RequestException as e:
        print(f"웹 요청 중 오류 발생: {e}. 임시 Mock 데이터를 사용합니다.")
        return [
            {'title': 'Error: 웹 크롤링 실패', 'summary': f'오류 상세: {e}. 서버 구조가 변경되었거나 URL이 잘못되었습니다.'}
        ]
    """
    return [] # 임시로 빈 리스트 반환 (실제 크롤링 주소로 바꾸지 않으면)

# if __name__ == "__main__":
#     data = fetch_and_parse_news()
#     print(data)