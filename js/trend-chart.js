// js/trend-chart.js (API 연동 버전)

// 서버 API 주소 설정 (Flask 기본 포트 5000)
const API_URL = 'http://127.0.0.1:5000/api/trends'; 

let skillTrendChart = null; // 차트 인스턴스를 저장할 변수

// 1. 차트 생성/갱신 함수 (API 데이터 기반)
function createOrUpdateSkillTrendChart(data) {
    const ctx = document.getElementById('skillBarChart');
    if (!ctx) return;

    // API 데이터에서 라벨과 값 추출
    const labels = data.skill_trends.map(item => item.skill);
    const dataValues = data.skill_trends.map(item => item.frequency);

    // 이미 차트 인스턴스가 존재하면 파괴 후 재생성 (갱신)
    if (skillTrendChart) {
        skillTrendChart.destroy();
    }

    skillTrendChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: '채용 수요 점수 (100점 만점)',
                data: dataValues,
                backgroundColor: '#5f2bff', 
                borderColor: '#5f2bff',
                borderWidth: 1,
                borderRadius: 6,
                borderSkipped: false,
                barPercentage: 0.8, 
                categoryPercentage: 0.8 
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            indexAxis: 'y', 
            plugins: {
                legend: { display: false },
                title: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            let label = context.dataset.label || '';
                            if (label) { label += ': '; }
                            label += context.raw + '점';
                            return label;
                        }
                    }
                }
            },
            scales: {
                x: {
                    beginAtZero: true,
                    max: 100,
                    grid: { display: true, drawBorder: false },
                    ticks: { stepSize: 20 }
                },
                y: {
                    grid: { display: false }
                }
            }
        }
    });
}

// 2. 감성 분석 및 기사 목록 업데이트 함수
function updateDashboardUI(data) {
    // 감성 분석 카드 업데이트
    const positiveScore = data.sentiment_scores.positive;
    const negativeScore = data.sentiment_scores.negative;
    
    document.getElementById('positive-score').textContent = `+${positiveScore}%`;
    document.getElementById('negative-score').textContent = `-${negativeScore}%`;

    // 뉴스 요약 목록 업데이트
    const articleList = document.getElementById('article-list');
    if (articleList) {
        articleList.innerHTML = ''; // 기존 목록 초기화
        data.article_summaries.forEach(summary => {
            const li = document.createElement('li');
            // AI 요약은 'article_summaries' 배열에 있는 텍스트를 사용
            li.innerHTML = `[AI 요약] ${summary} <a href="#">더보기</a>`;
            articleList.appendChild(li);
        });
    }
}


// 3. 서버 API로부터 데이터를 가져와 렌더링하는 핵심 함수
async function fetchDataAndRender() {
    try {
        const response = await fetch(API_URL); // API 호출
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json(); // JSON 데이터 파싱
        
        // 데이터가 성공적으로 도착하면 차트와 UI 업데이트
        createOrUpdateSkillTrendChart(data);
        updateDashboardUI(data);

    } catch (error) {
        console.error('API 데이터를 가져오는 데 실패했습니다. Flask 서버가 실행 중인지 확인하세요.', error);
        // 오류 발생 시 가상 데이터로 대체하여 표시하는 폴백 로직 추가 가능
    }
}

// 4. 페이지 로드 시 API 호출 및 렌더링 실행
document.addEventListener('DOMContentLoaded', () => {
    fetchDataAndRender();
});