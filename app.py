import streamlit as st
import google.generativeai as genai

# --------------------------------------------------------------------------
# 1. 페이지 설정
# --------------------------------------------------------------------------
st.set_page_config(layout="wide", page_title="ZeroDeadline", page_icon="🚨")

# 👇 [필수] API 키 입력
API_KEY = "AIzaSyCeUFYUM72LanRVlVXrcZp3orjq57CNwkg"

# --------------------------------------------------------------------------
# 🎨 CSS: 디자인 유지 (90px 버튼 + 디자인 복구)
# --------------------------------------------------------------------------
st.markdown(
    """
    <style>
    /* 1. 사이드바 넓이 고정 */
    [data-testid="stSidebar"] {
        min-width: 450px !important;
        max-width: 450px !important;
    }

    /* 2. 챗봇 버튼 위치 고정 (우측 하단) */
    div[data-testid="stPopover"] {
        position: fixed !important;
        bottom: 40px !important;
        right: 40px !important;
        width: auto !important;
        height: auto !important;
        z-index: 9999999 !important;
    }

    /* 3. 버튼 모양 (90px) */
    div[data-testid="stPopover"] button {
        width: 90px !important;
        height: 90px !important;
        border-radius: 50% !important;
        background: radial-gradient(circle at 30% 30%, #8E2DE2, #4A00E0) !important;
        box-shadow: 0 6px 20px rgba(0,0,0,0.5) !important;
        color: white !important;
        border: 3px solid white !important;
        
        font-size: 45px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        padding: 0 !important;
        margin: 0 !important;
    }
    
    div[data-testid="stPopover"] button p,
    div[data-testid="stPopover"] button div {
        font-size: 45px !important;
    }
    
    /* 4. 호버 효과 */
    div[data-testid="stPopover"] button:hover {
        transform: scale(1.1) !important;
        box-shadow: 0 10px 30px rgba(0,0,0,0.6) !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

try:
    genai.configure(api_key=API_KEY)
except Exception as e:
    pass

# 세션 상태 초기화
if "risk_analysis" not in st.session_state:
    st.session_state.risk_analysis = "👈 왼쪽 사이드바에서 데이터를 입력하고 버튼을 눌러주세요."
if "chat_history" not in st.session_state:
    st.session_state.chat_history = [{"role": "assistant", "text": "안녕! 난 네 인생을 구해줄 AI야. 궁금한 걸 물어봐! 🤖"}]

# --------------------------------------------------------------------------
# 2. 사이드바
# --------------------------------------------------------------------------
with st.sidebar:
    st.title("ZeroDeadline ⚠️")
    st.write("") 
    
    input_class = st.number_input("학업 위험: 미참여 수업 수 (0~10개)", 0, 10, 0)
    input_assignment = st.number_input("학업 위험: 미완료 과제 수 (0~10개)", 0, 10, 0)
    input_sleep = st.number_input("건강 위험: 평균 수면 시간 (0~15시간)", 0, 15, 6)
    input_finance = st.number_input("재정 위험: 주간 소비 속도 (%)", 0, 200, 50)
    
    st.write("") 
    analyze_btn = st.button("인생 위험 탐지 시작", type="primary", use_container_width=True)

# --------------------------------------------------------------------------
# 3. 로직 처리
# --------------------------------------------------------------------------
risk_score = 0

if analyze_btn:
    score_study = ((input_class * 5) + (input_assignment * 5)) 
    score_study = min(score_study, 50)
    
    if input_sleep >= 8: score_health = 0
    else: score_health = (8 - input_sleep) * 6
    score_health = max(0, min(score_health, 30))
    
    score_finance = 0
    if input_finance > 80: score_finance = 10
    if input_finance > 100: score_finance = 20
    
    risk_score = score_study + score_health + score_finance
    
    if API_KEY and API_KEY != "":
        # 모델명: gemini-1.5-flash (라이브러리 업데이트 필수)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        prompt = f"""
        당신은 'ZeroDeadline' AI입니다. 
        사용자의 위험 점수는 {risk_score}점입니다.
        (학업위험요소: 수업빠짐 {input_class}개, 과제안함 {input_assignment}개 / 수면 {input_sleep}시간)
        
        "째깍, 째깍..." 같은 의성어를 쓰고,
        매우 비극적이고 문학적인 표현으로 사용자를 혼내주세요. (3문장 이내)
        """
        with st.spinner("분석 중..."):
            try:
                response = model.generate_content(prompt)
                st.session_state.risk_analysis = response.text
            except Exception as e:
                st.session_state.risk_analysis = f"⛔ 오류 발생: {e}"
    else:
        st.session_state.risk_analysis = "⚠️ 코드 11번째 줄에 API 키를 입력해주세요!"

# --------------------------------------------------------------------------
# 4. 메인 화면
# --------------------------------------------------------------------------

st.subheader("📊 위험 탐지 결과")
st.write("")

st.write("#### 위험 지도 (Risk Map)")
st.progress(risk_score / 100)
st.caption(f"현재 위험 지수: {risk_score}% (학업, 건강, 재정 데이터 기반)")

st.divider()

st.write("#### AI 경고 브리핑 📢")
st.markdown(f"""
<div style="
    border: 1px solid #FFD700; 
    padding: 30px; 
    border-radius: 10px; 
    background-color: #262730; 
    font-size: 18px; 
    line-height: 1.6;">
    {st.session_state.risk_analysis}
</div>
""", unsafe_allow_html=True)

# --------------------------------------------------------------------------
# 5. 플로팅 챗봇
# --------------------------------------------------------------------------
with st.popover("🤖"):
    st.markdown("### 💬 무엇이든 물어보세요")
    
    messages = st.container(height=300)
    for msg in st.session_state.chat_history:
        messages.chat_message(msg["role"]).write(msg["text"])
    
    if prompt := st.chat_input("질문 입력..."):
        st.session_state.chat_history.append({"role": "user", "text": prompt})
        messages.chat_message("user").write(prompt)
        
        if API_KEY and API_KEY != "여기에_본인의_API_KEY를_넣으세요":
            chat_model = genai.GenerativeModel('gemini-1.5-flash')
            full_prompt = f"현재상황: {st.session_state.risk_analysis}. 질문: {prompt}. 재치있게 답변해."
            
            try:
                response = chat_model.generate_content(full_prompt)
                ai_msg = response.text
            except Exception as e:
                ai_msg = f"⛔ 에러 내용: {e}"
                
            st.session_state.chat_history.append({"role": "assistant", "text": ai_msg})
            messages.chat_message("assistant").write(ai_msg)