# api_server.py (Gemini 분석 로직 통합 버전)

import time
import json
from flask import Flask, jsonify
from flask_cors import CORS
import os

# --- 1. Gemini 분석 로직 통합 시작 ---
from google import genai
from google.genai import types
import requests # 크롤링 모듈이 없으므로 일단 요청 모듈만 남겨둡니다.

# Gemini API 키 확인 및 클라이언트 초기화
try:
    # 환경 변수 GEMINI_API_KEY가 설정되어 있어야 합니다.
    client = genai.Client()
except Exception as e:
    print("FATAL: Gemini API 클라이언트 초기화 오류. 환경 변수 GEMINI_API_KEY를 설정했는지 확인하세요.")
    client = None


# 가상의 크롤링 데이터 (실제 크롤러가 연결될 때까지 임시로 사용)
def mock_fetch_news():
    return [
        {'title': '클라우드와 AI 경쟁 심화: Kubernetes와 AWS 수요 폭발', 'summary': '데브옵스 엔지니어와 함께 Python, AWS 클라우드 스킬 보유자가 우대받고 있다. 투자금이 몰려들어 시장이 긍정적이다.'},
        {'title': '프런트엔드 혁신: React와 Vue.js 기반 웹 서비스 증가', 'summary': '프런트엔드 개발 시 React와 Redux 활용 능력이 핵심이다. 스타트업 채용이 활발해지고 있다.'},
        {'title': '생성형 AI 시대: LLM 모델 파인튜닝 전문가가 최고 연봉', 'summary': '최신 LLM 모델에 대한 깊은 이해가 필요하며, Python 생태계를 사용한다. 일부 기업은 인력 감축을 발표했다.'},
        {'title': '보안과 핀테크: 사이버 보안 인력 수요 증가', 'summary': '데이터 보안 규제 강화로 보안 전문가의 몸값이 치솟고 있다.'},
        {'title': '빅데이터 엔지니어링: 스케일업을 위한 Go와 Rust 도입', 'summary': '대규모 시스템 구축을 위해 Go와 Rust의 채택률이 높아지고 있다.'}
    ]


def analyze_tech_trends(news_list):
    """
    뉴스 리스트를 받아 Gemini 모델에 전달하여 JSON 형식으로 분석 결과를 반환합니다.
    """
    if not news_list or not client:
        # 클라이언트 초기화 실패 시 Mock 데이터와 동일한 형식으로 실패 반환
        return mock_fetch_analyze_fail() 

    combined_news_text = "--- 뉴스 기사 모음 ---\n"
    for i, news in enumerate(news_list):
        combined_news_text += f"{i+1}. 제목: {news.get('title', '제목 없음')}\n"
        combined_news_text += f"   텍스트: {news.get('summary', '요약 없음')}\n"
        
    prompt = f"""
    당신은 IT HR 트렌드 분석 전문가입니다. 주어진 최신 IT 뉴스 기사 모음을 분석하여 다음 세 가지 분석 결과를 **반드시 지정된 JSON 형식**으로만 출력하세요. 다른 설명이나 추가 텍스트 없이 **JSON 객체만** 출력해야 합니다.
    
    1. **skill_trends (기술 스택 트렌드):** 기사에서 언급된 가장 뜨거운 기술 스택 5개를 추출하고, 각 스킬이 언급된 빈도(frequency)를 추정하여 1~100 사이의 값으로 설정하세요.
    2. **sentiment_scores (시장 감성 분석):** 전체 뉴스 모음의 긍정적 영향 점수 (positive)와 부정적 영향 점수 (negative)를 0부터 100 사이의 값으로 설정하세요.
    3. **article_summaries (요약 목록):** 가장 중요하다고 판단되는 기사 3개의 핵심 요약 텍스트를 담은 배열을 생성하세요.
    
    --- 분석 대상 뉴스 기사 ---
    {combined_news_text}
    
    --- 출력 형식 (JSON) ---
    {{
        "skill_trends": [
            {{"skill": "기술명", "frequency": 숫자}},
            ... (총 5개)
        ],
        "sentiment_scores": {{
            "positive": 숫자,
            "negative": 숫자
        }},
        "article_summaries": [
            "기사 요약 1",
            "기사 요약 2",
            "기사 요약 3"
        ]
    }}
    """
    
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
            )
        )
        return json.loads(response.text)

    except Exception as e:
        print(f"Gemini API 호출 중 오류 발생: {e}")
        return None

# API 호출 실패 시 반환할 안전한 Mock 데이터
def mock_fetch_analyze_fail():
     return {
        "skill_trends": [
            {"skill": "데이터 오류", "frequency": 10},
            {"skill": "API 오류", "frequency": 10}
        ],
        "sentiment_scores": {
            "positive": 0,
            "negative": 0
        },
        "article_summaries": [
            "분석 데이터를 가져오지 못했습니다. Gemini API 키를 확인하세요."
        ]
    }
# --- Gemini 분석 로직 통합 끝 ---


app = Flask(__name__)
CORS(app) 

CACHE = {
    'data': None,
    'timestamp': 0
}
CACHE_DURATION = 3600 # 1시간


@app.route('/api/trends', methods=['GET'])
def get_trends_data():
    """
    IT 트렌드 분석 데이터를 JSON 형식으로 반환하는 API 엔드포인트
    """
    global CACHE

    current_time = time.time()

    # 1. 캐시 확인 및 갱신
    if CACHE['data'] is None or (current_time - CACHE['timestamp']) > CACHE_DURATION:
        
        # 2. 크롤링 (현재는 가상 뉴스 목록 사용)
        news_data = mock_fetch_news() 
        
        # 3. Gemini 분석 실행 (Mock 데이터 대신 실제 분석 함수 호출)
        analysis_result = analyze_tech_trends(news_data) 
        
        if analysis_result:
            CACHE['data'] = analysis_result
            CACHE['timestamp'] = current_time
            print(f"데이터 캐시 갱신 완료. 출처: Gemini API ({analysis_result['skill_trends'][0]['skill']} 등)")
        else:
            if CACHE['data']:
                return jsonify(CACHE['data']), 200 # 기존 캐시 반환
            return jsonify({'error': '데이터 분석에 실패했습니다.'}), 500

    return jsonify(CACHE['data']), 200

if __name__ == '__main__':
    print("--- Flask API 서버 시작 (http://127.0.0.1:5000) ---")
    app.run(debug=True)