import os
import re
import calendar
from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px
from wordcloud import WordCloud
import matplotlib.pyplot as plt

# =========================================================
# 1. 페이지 기본 설정 및 디자인
# =========================================================
st.set_page_config(
    page_title="국방·소방·치안·안보 동향 대시보드",
    page_icon="📊",
    layout="wide",
)

st.markdown("""
<style>
    :root { color-scheme: light; }
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background: #F7F9FC !important; color: #172B4D !important;
    }
    [data-testid="stSidebar"] { background: #EEF3F8 !important; }
    .block-container {padding-top: 1.6rem; padding-bottom: 2.5rem;}
    h1, h2, h3, h4, h5, h6, p, label, [data-testid="stMarkdownContainer"],
    [data-testid="stCaptionContainer"], [data-testid="stMetricLabel"],
    [data-testid="stMetricValue"], [data-testid="stMetricDelta"] {
        color: #172B4D !important;
    }
    [data-testid="stMetric"] {
        background: #FFFFFF !important; border: 1px solid #DCE4EE;
        padding: 15px 17px; border-radius: 10px;
    }
    [data-testid="stMetricLabel"] p {font-size: 0.9rem; color: #526174 !important;}
    [data-testid="stMetricValue"] {font-size: 1.75rem; color: #172B4D !important;}
    [data-testid="stMetricDelta"] {
        color: #174A7E !important;
        background: #E8F1FA !important;
        border: 1px solid #C8D9EC !important;
        border-radius: 6px !important;
        padding: 3px 8px !important;
        width: fit-content !important;
        min-height: 25px !important;
        opacity: 1 !important;
    }
    [data-testid="stMetricDelta"] * {
        color: #174A7E !important;
        fill: #174A7E !important;
        opacity: 1 !important;
        font-weight: 700 !important;
    }
    [data-testid="stMetricDelta"] svg {width: 0.9rem !important; height: 0.9rem !important;}
    div[data-testid="stDataFrame"] {background: #FFFFFF; border: 1px solid #DCE4EE; border-radius: 8px;}
    [data-testid="stExpander"] {background: #FFFFFF; border: 1px solid #E1E8F0; border-radius: 8px;}
    .section-caption {color: #526174; font-size: 0.9rem;}

    /* [수정] 입력창: 흰 배경 + 진한 글자 */
    [data-testid="stTextInput"] input,
    [data-testid="stDateInput"] input,
    [data-testid="stSelectbox"] div[data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        color: #172B4D !important;
        -webkit-text-fill-color: #172B4D !important;
        border: 1px solid #C9D4E2 !important;
    }
    [data-testid="stSelectbox"] div[data-baseweb="select"] * {
        color: #172B4D !important;
        -webkit-text-fill-color: #172B4D !important;
    }
    [data-testid="stTextInput"] input::placeholder {
        color: #8A97A8 !important;
        -webkit-text-fill-color: #8A97A8 !important;
    }
    [data-testid="stTextInput"] input { caret-color: #172B4D !important; }
</style>
""", unsafe_allow_html=True)

st.title("📊 국방·소방·치안·안보 동향 대시보드")
st.caption("🧭 월별·분야별 주요 동향과 핵심 키워드를 직관적으로 확인하는 대시보드")

DOMAIN_ORDER = ["국방", "소방", "치안", "안보"]
DOMAIN_COLORS = {
    "국방": "#315F91",
    "소방": "#D97757",
    "치안": "#4F8A83",
    "안보": "#7773A8",
}

GLOBAL_STOPWORDS = {
    '위해', '최근', '대비', '통해', '대한', '있는', '중이다', '관련', '기반', '따라', '달성', '참석해', '활용해야', '평가하고', '커지고', '남을', '상황의', 
    '등을', '및', '수', '등', '이', '그', '저', '있습니다', '했습니다', '하고', '있다', '이번', '밝혔다',
    '핵심', '중요', '기존', '---', '-', '--', '위한', '것으로', '어떻게', '왜', '근거가', '계속', '한',
    '무엇이', '은', '는', '가', '실제', '까지', '곳의', '사례를', '두', '새로운', '이러한', '시사점을', '시사점',
    '더', '모두', '없는', '것이다', '안', '데', '동시에', '소식을', '이를', '있었다', '갖춘','5월',
    '우리를', '포함해', '노력을', '이라고', '기능을', '그는', '지난해', '강력한', '우리의', '중심이', 
    '제품에', '신속한', '요구가', '절차', '신속하게', '보다', '아울러', '주요', '내용은', '같습니다', 
    '추진했습니다', '이에', '지원을', '것인가', '기본', '목록이', '이는', '그리고', '얻은', '있게', 
    '진정한', '큰', '여전히', '실제로', '완전히', '그러나', '것이', '있도록', '과학은', '맞으며', '우리',
    '연구', '현장에서', '없고', '필요한', '모든', '발생에', '기울여야', '말했다', '다양한', '목표', '기반을', '교수','달성', '실질적인', '기반으로', '수렴하고', '있을지', '맞서',
    '연구에서', '수준의', '덧붙였다', '기여하고', '할', '간', '받아', '관련해', '관련한', '알려주는','전략을', '무엇을', '넘어', '기회로', '둘째', '추진할', '관계의', '넘어', '넷째', '커지고',
    '경우', '종합', '이후', '따른', '의해', '때문에', '이러한', '통한', '분석', '것을', '최근의', '빠르게', '거쳐', '높이고', '또한',
    '인근', '한다', '함께', '신속히', '장시간', '이어', '이날', '바탕으로', '역량을', '특히', '추가로', '현재', '올해', '이전에', '했다', '있으며', '오전', '오후',
    '연구가', '협력해', '개발하여', '소개됐다', '가장', '있으며', '했다', '가장', '포스터', '높은', '한다', '우수한', '특성을', '특별', '매우', '상당히', '기여할', '기여', '내부에','기관의',
    '같은', '여러', '처음으로', '중요한', '많은' , '따르면', '다시', '것은', '오늘', '보인다', '이미', '발표했다', '임무를',' 한편', '추가', '지난', '크게', '이상', '가능한', '불구하고', '된다',
    '매우', '보인다', '지속적인', '하나의', '것은', '많은', '추가', '당국은', '당국의', '당국이', '진행된', '이상의', '등이', '같다', '달러의', '이들은', '사례', '드러났다', '교차', '직접', '더욱',
    '더욱', '달러의', '있다고', '판단했다', '가능성이', '얼마나', '훨씬', '없었다', '때문', '최대', '수년간' ,'등의', '공개된', '요청한', '전에', '규모의', '미치는', '월요일', '많다', '있을',
    '됐다', '관한', '것이라고', '있을', '없을', '어제', '관한', '다른', '알려졌다', '않았다', '자체', '최소', '알려졌다', '아직', '최초의', '않은', '정보', '어젯밤', '한편', '가운데', '최소', '강조한다',
    '다음과', '개발한', '포함한', '강조했다', '대해', '어떤', '외에도', '중인', '정확한', '이용해', '기대된다', '조치를', '있어', '대응을', '대응', '기간', '걸친', '일환으로', '향후', '**', '*', '최종', ' 번쨰',
    '발생했다', '또는',' 일시', '가능하게', '역할을', '계획이다', '만에', '않는다', '않을', '아니라', '가능하게', '하는', '아닌', '아니라', '기존과', '달리','예정이다', '당국', '겨냥했다' ,'예정이다', 
    '거의', '없다', '있다', '한다고', '있다는', '열린', '주도의', '고려하여', '열렸다', '맡게', '중심으로', '분야가', '절호의', '간의', '지속적으로', '영역으로', '실행해야', '문제가', '열렸다',
    '의미를', '점을', '기존의', '주목해야', '분야가', '해당', '관련된', '초래하는', '확인했습니다', '걸쳐', '점점', '성균관대학교', '내부', '사용된', '표준으로', '분야에서', '석좌교수', '교수',
    '기반을', '사용된', '활동을', '해당', '한해', '시스템을', '지역', '그들은', '사실상', '문제를', '발생했다', '문제에', '관심을', '있다면', '확인하는', '검토해', '검토하다', '시연이다', '많이', '비교적', '목표를', '목표로',
    '이용한', '계획의', '터져', '초기부터', '광범위하게', '많고', '확인하는', '자주', '거의', '드는', '뒤따랐다', '생성할', '기술을', '이내', '비싼', '않고', '대신', '확인했다', '재현하는', '시연은', '나왔다', '거대', '물러나고',
    '의존하는', '배치하고', '넘어서', '완전한', '보내', '도움이', '식으로', '보내는', '미리', '활용할', '확보했다', '최초', '받았다', '느낌', '알려줄', '줄이고', '설명했다', '이제', '가능해졌다', '들어가지', '미리', '촬영하지', '미리',
    '이제', '하나가', '때문이다', '갖는', '사람에게', '갖는', '즉시', '쓰러졌는지', '때문이다', '오랜', '있기', '느낌', '않아도', '대응에', '알아야', '전국', '설명했다', '하나가', '파악', '쓰러졌는지','본다', '그런', '어쩌면', '어려운', 
    '사람의', '누가', '크고', '으로부터', '때의', '사람이', '각자의', '갖춰졌는지', '어려운', '과의', '너무', '일에서', '조지는', '때의', '괜찮은지', '무거웠던', '그런', '본다', '어려운', '누가', '크고', '나는', '구축하고',
    '사람의', '알기도', '을',' 를' ,'의', '공유해', '각지의', '지금인가**', '**', '*', '사용해', '활용해', '일에서', '현황을', '경찰청은', '경찰청', '발전시키고', '등에서', '수집되어', '같이', '분석한', '진행하고', '최선을',
    '확보한', '체계로', '선제적으로', '국내에서', '분석하여', '비롯하여', '하지', '강력히', '상시', '구축한', '엑스', '통보한다', '수집하는', '등에서', '발전시키고', '확보되는', '선제적으로', '중대한', '라며', '*라며', '상시',
    '반대편에서', '인지하고', '제공하였다', '확인하면', '제공하였다', '앞선', '되었다', '<사례', '사례', '피어', '다하겠다', '최선을', '활용하여', '강화하며', '정황을', '제공받아', '넘는', '마지막', '향하는', '주로',
    '가까이', '보도했다', '과', '와', '주로', '마지막', '모양새다', '전에는', '주장했다', '기회를', '하루', '없다고', '며칠', '맞고', '주로', '가까이', '심각한', '상당', '최대한', '충분하지', '맞고', '사용했다고', '보도했다',
    '심각한', '전에는', '주력해야', '다음', '도출한다', '기술의', '역량', '대응하기', '부담하고', '필요하다고', '일시적인', '문제와', '관점에서', '첫끼', '셋끼', '일시적인', '다음', '도출한다', '우리는', '라고', '전면', '유일한',
    '생각한다', '앞서', '않는', '상태', '요청에', '영향을', '강하게', '일부', '불안한', '전면', '요청하는', '현재까지', '갖고', '일부', '긴밀히', '번쨰', '제공한다', '향해', '동일한', '공동', '상황을', '등록을', '통합', '효과적으로',
    '최용철', '방식과', '활동', '성과가', '높다', '추진해', '성능을', '은', '는', '이', '가', '그가', '방식을', '수행하는', '현장에',' 현장의', '효과적으로', '방식을', '고려해', '방식과', '확인하고', '주민들이', '없이', '영향을', '수준으로',
    '상황에서', '사전에', '짧은', '확인', '영향을', '하겠다', '평균', '사전에', '소요되었다', '확인', '상황을', '평균', '정밀', '수준으로', '영향을', '없이', '갖춰야', '사전에', '제공', '퍼지는', '대안으로는', '높일', '거대한', '담당자들이', 
    '방식이', '도움도', '제공할', '오랫동안', '적용될', '개발된', '상세히', '장전했다', '완료된', '보고', '적용될', '뒤에', '개가', '덜미', '토대로', '사례와', '시도조차', '특정하고', '시작되었다', '덜미', '업체로부터',
    '확보하기', '경로로', '시작되었다', '라며', '드러나면서', 'the', '양상으로', '맞춰', '상황에', '대비한', '추가적인', '분석하였다', '보도하였다', '알려져', '측면에서', '체계는', '분석되었다', '강조하였다', '인해', '상황에',
    '체계를', '한다는', 'mi', '구축해야', '이전', '모습이', '유사한', '반면', '발생한', '이들', '교훈을', '예정입니다', '수단으로', '대표하여', '반영할', '열리는', '제시해야', '내용과', '개최될', '것이라는', '측은', '여러분', '하는지가',
    '집중됐다', '통계에서', '기쁘게', '방향을', '회의에', '과정의', '나갈', '계획', '하는지가', '쟁점', '쟁점으로', '개최될', '숙련된', '열리는', '혹은', '잡을', '확보해', '초대하게',' 것인지에 대해', '것인지에',
    '여러분을', '체계의', '정확하게', '2026년', '2025년', '2025', '2026', '뵙기를', '단순', '기능하면서', '공유했다', '다뤄졌다', '바라며', '생각합니다', '고대합니다', '언제든지', '발송되었습니다', '필요하시면', '결합한', '논의로', 
    '뵙기를', '계획에', '개최했다', '여러분이', '지휘까지', '접수부터', '취임', '연락해', '논의로', '결합한', '구축을', '바라며', '단순', '활용을', '포함된', '필요하시면', '접수부터', '기술은', '출현한다', '이메일로', '연락해', 
    '열릴', '안내가', '증가하고', '되어', 'for', '축으로', '등으로', '활용한', '열릴', '점에서', '안내가', '주십시오', '속에서', '설정하고', '자리', '등으로', '전환이', '까지', '환경에서', '변화에', '규정으로', '소방', '등에', 
    '운영의', '주시기를', '강조해', '정보나', '단계로', '산하', '왔다', 'centre', '이에', '단계로', '규정으로', '중요하게', '받는다', '직후부터', '강조해', '왔다', '중심', '전환이', '대응해', '변화에', '만듭니다', '가지고',
    '기준을', '가지고', '만듭니다', '간에', '것이라고', '21043', '동안', '확보하며', '절차를', '저장된', '최초로', '정확히', '왔습니다', '표준에', '평가했다', '조치가' ,'작전에', '최초로', '복잡하게', '행위에', '경우가', '만듭니다',
    '기준을', '분야', '최초로', '첫째', '둘째', '셋째', '속의', '전략적', '카드이자', '지는', '수립하고', '재설정', '평가된다', '울려' , '실시해', '지시하면서', '사업에서', '성공적으로', '작업에는', '평가하는',' 명령에', '캠페인에',
    '달성했음을', '성공을', '했던', '검증했다', '생성하는', '가라앉은', '소모하지', '역량에서', '시험에', '작동시킨','가치를', '시사한다', '조건에서', '제시하는', '검토하고', '작동시킨', '취소된', '방식이다', '효과를', '끌어', '순서를', 
    '했던', '가라앉은', '인원이', '이동한', '우위를', '작업에는', '준비가', '전반적인', '갖추고', '기간을', '특정', '번째', '이것이', '많다', '않다', '확인하지', '장착한', '바로' ,'장면이', '언급한', '포함된다', '다만', '구체적인', '밝힌',
    '광범위한', '아니다', '전력을', '제공하는', '먼저', '역시', '바로', '전체', '필요하다', '있는가', '과거', '이것이', '전체', '대규모', '있지만', '방대한', '방식의', '전력으로', '하지만', '전망되었다', '지적하였다', '전혀', '명분으로',
    '위치한', '버전의', '다음으로', '방식으로', '시스템이', '보여주는', '명분으로', '전망되었다', '널리', '일을', '보조금을', '과정을', '의미**', '왜', '*', '**','#', '한때', '요구하는', '교육과', '들려올', '대응하는', '해결해준다', 
    '환경에', '단계였다', '그들이', '파악하도록', '돕는', '훈련**', '도구로', '기준의', '부분', '적극적으로', '파악하도록', '이라며', '대피했다', '최우선', '적용될', '김연상', '이달', '적용', '역할과', '기술적', '현장의', '우수논문상',
    '명이', '효율적으로', '만큼', '상황', '이두희', '급격히', '급격히', '이렇게', '운영되었다', '초기', '성과를', '급격히', '사항을', '가격은', '정하고', '적용할', '이하', '맡는다', '참여한다', '결정하다', '기술이', '전략의', '검토를', 
    '효율성을', '제정하는', '기반으로의', '전망이다', '수행한다', '지키는', '참여한다', '18일부터', '지속해', '연구와', '연장선이다', '수행한다', '검토를', '전략의', '포착되므로', '전달되었고', '수사하여', '확대되었다', '몰래', '관여한',
    '아래', '받고', '작전으로', '이메일', '부터', '사례가', '최신', '대상으로', '성과는', '덕분에', '나타났다', '있고', '획득한', '전반에', '증가함에', '압수했습니다', '도입하며', '빨리', '가할', '보고도', '않으면', '해당되며', '않다고', '통보했다', 
    '우려는', '우선할', '우려된다', '준비했지만', '부분을', '수밖에', '해당되며', '사라졌다', '인한', '입은', '우리가', '공개적으로', '방식에', '주장을', '따르지', '받았다고', '묶인', '양측이', '추진해왔다', '관계를', '있다*며', '주목하여', '시사점을',
    '초점이', '의존하고', '앞두고', '관리할', '있기에', '맞춘', '근본적으로', '제조업을', '예정이지만', '변수로', '15일까지', '19일부터', '은', '는', '이', '가', '주위에', '설치된', '옆에', '보여줬다', '설치했다', '멀리', '참여했다',
    '평상시', '모두가', '참석자들은', '둘러보는', '축하공연에', '기관별', '전문적이고', '비롯한', '반영한', '틈틈히', '모두가', '절차에', '공유했다', '평상시', '양질의', '체계와', '두고', '이르기까지', '원활한', '대응의', '펼쳤다', '앞으로도',
    '으로', '하면서', '당초', '과정에서', '의미가', '펼친', '협업을', '막을', '사례로', '대해서는', '야기했지만', '적극적인', '상당의', '집중', '지난달', '모두를', '계속되고', '결과는', '기록했으며', '경로를', '진행하지', '결과는', '지난주', '부여했다',
    '전했다', '담당하는', '보는', '이유로', '행동', '작전을', '지난달', '연구는', '전까지', '일시', '흔히', '있다며', '대규모로', '일시', '논의할', '계획', '늘리고', '논의했다', '의제이다', '보여준다고', '이후의', '강조하고', '촉구했다',
    '치명적인', '논의했다', '실질적', '구조적', '책임을', '과제에', '본고는', '평가할', '논의할', '내에서', '대부분의', '대부분', '반영한다', '사진을', '기지에서', '포착됐다', '사진에는', '포함됐다', '작은', '등장은', '에서',
    '임무에', '공개한', '분쟁에서', '목표물을', '적어도', '각각', '가능하다', '능력이', '충분히', '그럼에도', '우선', '것도', '관심이', '능력을', '정부는', '평가되었다', '평가하였다', '못한', '높다고', '시설을', '결정이다', '발령할',
    '평가다', '22일까지', '까지', '마무리됐다', '우선순위를', '불가피하다는', '전략', '축이', '대비해', '늘었다', '문의한', '지원한다', '최우선으로', '지정기준에', '각급', '강화할', '처지를', '혁신', '이번에', '개발에', '점검하고', '기업의', '보유한',
    '투입했다', '점검하고', '서로의', '관계기관과', '점검하고', '공유할', '그치지', '든든히', '앞으로', '수행할', '단순한', '소중한', '필요성이', '마련했다는', '제공함으로써', '제기돼', '데에도', '개최하고', '이뤄낸', '이해를',
    '철저히', '어느', '끝까지', '결과물이다', '지원하였으며', '보여준', '차린', '끝까지', '반드시', '작전에서', '기술이다', '수법을', '성과다', '보여준다', '긴밀한', '적극', '분석하고', '실시', '한층', '개시하고', '협력하여',
    '높아짐에', '위원인', '향후', '규정하고', '높이기', '협력하여', '제정한', '활동할', '작전은', '경찰은', '"것"이라고', '도구의', '극복해야', '1명이', '2010년', '272', '확보하여', '이와', '제도를', '분야의', '설치하는', '보이는', '보이며', '넓어지는',
    '따라서는', '엄청난', '확인됐다', '안에', '연습했다', '있음을', '우려가', '있다는', '비롯해', '훈련시킨다', '마련됐다', '돌아가', '배치된', '사용하도록',
    '위험에서', '위험', '체계적으로', '라며', '*라며', '별도로', '끝에', '잇따라', '포착하고', '취소했다고', '기타', '전날', '안정적으로', '주둔하고', '취소했다고', '사이에', '신규', '저렴하고', '확인됐다', '무거운', '저렴하고', '안에', '우려가', '지역의', '무거운', '확장하고', '종류의', '특수', '시설의', '안에', '시나리오는',
    '신규', '구성된', '세웠다', '역내', '우려가', '주고', '안에', '구성된', '지역의', '저렴하고', '기대를', '수립하는', '배치된', '마련됐다', '전반적으로', '사용하도록', '모여', '19개', '활용하도록', '유형', '검거하였으며', '다량의', '년간', '수년간',
    '제기됐다', '포함돼', '숨겨진', '알려진', '명목상', '활용하는', '점은', '제어될', '구조에', '비밀리에', '주목할', '사실이다', '처음', '과거에도', '수짐된', '수집해왔다는', '특성으로', '이뤄졌다', '의심되는', '특성으로', '중요하다', '길고', '확인됐다', '가까운', '연계까지', '를', '*를',
    '차이가', '길고', '연결된', '제공했다', '서로', '연계된', '전환함으로써', '따라서', '않아', '일부를', '지원하고', '주도한', '작전에는', '참여했으며', '수년에', '고려한', '받았으며', '평가한', '탄력적인', '우선적으로', 
    '이처럼', '고려한', '때까지', '내녀', '당시','겁니다', '일환이다', '갖추는', '바꾸고', '알고', '내년', '그의', '날씨', '날씨가', '결국', '시간이', '사례', '보고서는', '가능성을', '언급했다', '전력이', '현장', '반영했다', '결과를', '편성했다',
    '연구를', '자동으로', '원을', '사업이다', '사례는', '참여하는', '지키기', '결과로', '2023년', '발생하면', '것입니다', '시작하고', '것입니다','손으로', '이', '주장이', '전반을', '분석을', '위협에',
    '거뒀다', '부문', '진화하는', '참여해', '작전이', '작전의', '진화하는', '참여해', '지펴', '선고받고', '품목은', '작전', '2차', '작전의', '참여해', '조율된', '것보다', '요구하고', '합리적으로', '없다는', '제출된', '양측', '민감한', '본문에', '유리한', '없이는',
    '중에', '여부를', '이것을', '지금', '시스템은', '실전에', '시스템으로', '명명된', '없습니다', '본격', '연결하는', '안전한', '시스템', '안전문화', '14일부터', 
    '조율했다', '라고', '어렵다', '표적으로', '노력한다', "'라며", '"이번', '자체는', '포함한다', '예상보다', '제공하고', '낫다', '해야', '되지', '뛰어넘는', '은밀한', '그렇다고',
    '만든다', '그때도', '별도의', '뛰어넘는', '있어야', '그렇다고', '있어야', '문제는', '해도', '비용은', '목적에', '공격으로', '상당한', '계약은', '이 계약은', '사진은', '않았지만', '공식', '배치', '지원할', '000만', '시스템에', '인정했다', '이른바', '사용될', 
    '모양', '전투에서', '노력의', '미래', '남은', '활용하면', '나가겠다"고', '높인다', '운영에', '남성이', '발생', '떨어진', '확보하는', '중요하다"며', '상태와', '검사를', '원이', '안전을', '확보할', '높인다', '실험을', '확대를',
    '않습니다', '도보로', '감지하고', '강화해', '전달', '낡은', '도내', '예산은', '물론','소방청은', '전달되는', '심신', '전달되는', '개발을', '예방', '확산을', '것이라며', '인터폴', '한눈에', '글로벌', '이번', '해외', '중점을', '회의를',
    '공급한다', '집약적으로', '업무', '회의는', '책임집', '책임질', '"라며', "라고", '유로폴은', '인터폴은', '마련했다', '강화와', '책임진', '변화하는', '흐름을', '9월', '첨단', '안전하게', '포함할', '의회에', '공개되지', '했다면',
    '강화된', '프로그램도', '프로그램을', '남아', '부상을', '검토', '합의했다', '군이', '필요성으로', '8월', '기준', '미래의' ,'즉각적이고', '공개되지', '다룰', '검토', '본문의', '포괄적', '수요일', '취할', '작업을', '본문', '상태보다', '의무를',
    '조치', '사우디는', '사우디가', '지원하기', '조사를', '평가를', '위험이', '중단을', '가지', '권리를', '신호다', '의회가', '방송을', '명시적인', '조건', '주기', '해제를', '협상의', '조항이', '궁극적으로', '합의도', '국가에', '검증', '신뢰할',
    '이행을', '문제도', '명시적인', '아니면', '아무도', '말씀해', '속에서도', '진행됐고', '바꿨습니다', '바꿨습니다.', '기본적으로', '시스템의', '개선하는', '무엇인가요', '나와', '그래서', '모두에서', '없었습니다.', '없었습니다', '않았습니다.', '않았습니다', '방법을', '솔루션을', '번이나', '있나요', '이전에는', '어디서', '많습니다.', '많습니다',
    '이야기한다', '아니면', '방법에', '결정을', '완전', '사용하는', '노력은', '작동하는', '일정에', '측면에서도', '지켜보는', '작동하지 않는다', '작동하지', '이야기를', '시작 됐다', '시작됐다', '대변인은', '지정된', '개발하고', '여겨지던', '작동할', '강조하며', '작동하게', '어쨌든', '되는', '언제', '개발해왔다', '맞추기', '상태가', '대체로',
    '계획을', '이동하는', '도움을', '내렸다', '경험이', '노력이', '이동하는', '폭넓은', '넓은', '기여했다', '하나는', '실패한', '선정됐다', '지속해서', '실시했다', '무엇보다', '현장에서도', '2021년', '다지고', '하나로', '결집하고', '장점을', '과정에', '발견한', '공고히', '나타나게', '토대를', '방침이다', '빈틈없는', '단계부터', '현장에서도', '합동의',
    '협력할', '협업', '국민의','점검했다', '나타남에', '실시했다고', '진행됐다', '유기적', '지킬', '판단과', '10명과', '140명', '사용되는', '시작했다', '삼았다', '해당한다', '허술한', '맡은', '압수됐다', '힘입어', '탈취한', '제조의', '면에서', '그룹은', '패턴을', '지역에서', '세계적으로',
    '지역에서', '비중을', '악용해', '양이다', '지역이', '추정되는', '사이트를', '낮은', '제조에', '기록됐는데', '합치면', '압수했다고', '그룹이', '이뤄진', '이례적으로', '꾸준한', '전체의', '나머지', '수집된', '대량으로', '매일', '단일', '압수했다', '쉬운', '발송된', '전적으로', '차지했으며', '사용하고', '이뤄진',
    '보고했는데', '인물은', '변화는', '넘기는', 'idea가', '부분적으로', 'is', '지금까지', '설계됐다', '일련의', '수십', '전적인', '미국과의', '미국의', '미국은', '시점에도', '발생하는', '어떠한', '시설이', '구체적으로는', '국민에게', '수락했다', '영향력이', '프로그램에서', '기업들이', '회사는', '공통', '이런', '인터뷰에서', '충분한', '개발하는', '맞게', '되고', '구성을', 
    '꾸준히', '대응할', '중요하다며', '이번', '달하는', '설정', '연결했다', '차지했다', '가치의', '의심', '이끄는', '인물을', '발견', '임시', '규모로', '데이터를', '그룹의', '식별하는', '시장을', '중요성을', '조율한', '수사를', '수사가', '접근점을', '네트워크가', '네트워크를', '인물을', '3년간의', '속도를', '즉각',
    '드러난', '포함하며', '타격했다고', '타격됐다', '주장에', '당연하게도', '주장에', '전선에서', '포함하는', '의미한다', '수행해온', '않지만', '않았으나', '주장하며', '맞아', '공개하지', '금지하고' , '뒤흔든', '확인되는', '대부분은', '정의를', '소규모', '전선에', '조정해온', '확인되는'
    }

# =========================================================
# 2. 공통 데이터 및 분석 함수
# =========================================================
def clean_and_filter_tokens(text_data_list):
    """공백 기준 단어 출현 빈도를 집계한다. TF-IDF가 아닌 단순 빈도 분석."""
    if not text_data_list:
        return []

    text = " ".join(str(x) for x in text_data_list if pd.notna(x)).lower()
    # 문장부호를 공백으로 치환해 단어 경계가 붙지 않도록 처리
    text = re.sub(r"""[\[\]\(\),\.?!'"·:;_\-/\\|]+""", " ", text)
    words = text.split()

    filtered = []
    for word in words:
        token = word.strip().strip("*#")
        if len(token) >= 2 and token not in GLOBAL_STOPWORDS:
            filtered.append(token)
    return filtered


def parse_date_value(value):
    """엑셀 날짜, YYYYMMDD, YYMMDD 문자열 등을 날짜로 변환."""
    if pd.isna(value):
        return pd.NaT

    if isinstance(value, pd.Timestamp):
        return value

    raw = str(value).strip()
    if raw.endswith(".0"):
        raw = raw[:-2]

    digits = re.sub(r"\D", "", raw)

    if len(digits) == 8:
        return pd.to_datetime(digits, format="%Y%m%d", errors="coerce")
    if len(digits) == 6:
        return pd.to_datetime("20" + digits, format="%Y%m%d", errors="coerce")

    return pd.to_datetime(value, errors="coerce")


@st.cache_data(ttl=3600)
def load_data(file_path):
    if not os.path.exists(file_path):
        return pd.DataFrame()

    data = pd.read_excel(file_path)
    data.columns = [str(c).strip() for c in data.columns]

    # 원본 파일의 날짜 열 이름을 최대한 유연하게 인식
    date_col = next((c for c in ["날짜", "수집일", "일자", "등록일"] if c in data.columns), None)
    if date_col:
        data["datetime"] = data[date_col].apply(parse_date_value)
    elif "datetime" in data.columns:
        data["datetime"] = pd.to_datetime(data["datetime"], errors="coerce")
    else:
        data["datetime"] = pd.NaT

    data["연월"] = data["datetime"].dt.strftime("%Y-%m")

    for col in ["분야", "제목", "원문내용", "시사점", "출처", "원문_영어"]:
        if col not in data.columns:
            data[col] = ""

    for col in ["분야", "제목", "원문내용", "시사점", "출처", "원문_영어"]:
        data[col] = data[col].fillna("").astype(str).str.strip()

    return data


def get_tokens(frame):
    if frame.empty or "원문내용" not in frame.columns:
        return []
    return clean_and_filter_tokens(frame["원문내용"].tolist())


def get_word_counts(frame):
    tokens = get_tokens(frame)
    if not tokens:
        return pd.Series(dtype="int64")
    return pd.Series(tokens).value_counts()


def get_previous_month(month_text):
    try:
        current = pd.to_datetime(month_text + "-01")
        previous = current - pd.DateOffset(months=1)
        return previous.strftime("%Y-%m")
    except Exception:
        return None


def count_global_articles(frame):
    if frame.empty or "원문_영어" not in frame.columns:
        return 0
    values = frame["원문_영어"].fillna("").astype(str).str.strip()
    invalid = {"", "nan", "영어 원문 없음", "없음"}
    return int((~values.str.lower().isin(invalid)).sum())


def show_article_list(frame, key_prefix, limit=None):
    """기사 정보를 expander로 간결하게 표시."""
    if frame.empty:
        st.info("조건에 해당하는 기사가 없습니다.")
        return

    display = frame.copy()
    if "datetime" in display.columns:
        display = display.sort_values("datetime", ascending=False, na_position="last")

    if limit:
        display = display.head(limit)

    for idx, row in display.iterrows():
        title = row.get("제목", "") or "제목 미입력"
        domain = row.get("분야", "")
        date_text = row["datetime"].strftime("%Y-%m-%d") if pd.notna(row.get("datetime")) else "날짜 미상"
        source = row.get("출처", "") or "출처 미입력"

        with st.expander(f"{title}"):
            st.caption(f"{domain}  ·  {date_text}  ·  {source}")
            original = row.get("원문내용", "")
            if original:
                st.write(original)
            insight = row.get("시사점", "")
            if insight:
                st.markdown(f"**시사점**  \n{insight}")

            # URL 형태의 출처가 있으면 클릭 가능한 링크로 제공
            if source.startswith("http://") or source.startswith("https://"):
                st.markdown(f"[원문 바로가기]({source})")


def show_keyword_chart(counts, title, chart_key):
    if counts.empty:
        st.info("분석할 키워드가 충분하지 않습니다.")
        return

    top = counts.head(10).sort_values(ascending=True)
    chart_df = pd.DataFrame({"키워드": top.index, "출현 횟수": top.values})

    fig = px.bar(
        chart_df,
        x="출현 횟수",
        y="키워드",
        orientation="h",
        text="출현 횟수",
        color="출현 횟수",
        color_continuous_scale=["#8FB3D9", "#315F91"],  # [수정] 연한 막대색을 조금 진하게
    )
    fig.update_layout(
        title=dict(text=title, font=dict(color="#172B4D", size=16)),  # [수정] 제목 글자색
        height=380,
        margin=dict(l=80, r=40, t=48, b=50),
        showlegend=False,
        coloraxis_showscale=False,
        xaxis_title="출현 횟수",
        yaxis_title="",
        font=dict(family="Malgun Gothic, sans-serif", size=12, color="#172B4D"),
        paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
        xaxis=dict(title_font=dict(color="#334155"), tickfont=dict(color="#334155"), gridcolor="#E5EAF0", zerolinecolor="#CBD5E1"),
        yaxis=dict(title_font=dict(color="#334155"), tickfont=dict(color="#172B4D", size=13), gridcolor="#E5EAF0"),
    )
    fig.update_traces(
        textposition="outside",
        cliponaxis=False,
        textfont=dict(color="#172B4D", size=13),  # [수정] 막대 옆 숫자 글자색
    )
    st.plotly_chart(
        fig, use_container_width=True, config={"displayModeBar": False},
        key=chart_key, theme=None,  # [수정] Streamlit 테마가 색을 덮어쓰지 않도록
    )


# =========================================================
# 3. 데이터 로드 및 필터
# =========================================================
DATA_FILE = Path(__file__).resolve().parent / "주간동향 이슈 기록.xlsx"
df = load_data(str(DATA_FILE))

if df.empty:
    st.error(
        "데이터 파일을 불러오지 못했습니다. "
        "대시보드 파이썬 파일과 같은 폴더에 '주간동향 이슈 기록.xlsx' 파일이 있는지 확인해 주세요."
    )
    st.stop()

available_months = sorted(df["연월"].dropna().unique().tolist(), reverse=True)
if not available_months:
    st.error("날짜를 인식할 수 있는 데이터가 없습니다. 엑셀의 날짜 열 형식을 확인해 주세요.")
    st.stop()

# =========================================================
# 4. 사이드바
# =========================================================
st.sidebar.title("🧭 대시보드 메뉴")
page = st.sidebar.radio(
    "화면 선택",
    ["🏠 전체 요약", "🪖 국방", "🚒 소방", "🚔 치안", "🛡️ 안보"],
)

selected_month = st.sidebar.selectbox("분석 월", available_months)
selected_data = df[df["연월"] == selected_month].copy()
previous_month = get_previous_month(selected_month)
previous_data = df[df["연월"] == previous_month].copy() if previous_month else pd.DataFrame()

# 화면 분기와 관계없이 미리 계산해 빈 데이터/분기별 NameError를 방지
current_counts = get_word_counts(selected_data)
previous_counts_all = get_word_counts(previous_data)

st.sidebar.divider()
st.sidebar.caption("🔎 키워드는 원문내용의 단어 출현 빈도를 기준으로 집계합니다.")
st.sidebar.caption("💡 유사어·동의어가 자동으로 통합되는 방식은 아니므로 해석 시 참고해 주세요.")

# =========================================================
# 5. 전체 요약 화면
# =========================================================
if page == "🏠 전체 요약":
    st.subheader(f"📈 {selected_month} 월간 동향 요약")
    st.caption("수집 규모와 분야별 분포를 먼저 확인한 뒤, 주요 키워드와 개별 기사를 살펴볼 수 있습니다.")

    total_count = len(selected_data)
    previous_count = len(previous_data)
    count_delta = total_count - previous_count
    global_count = count_global_articles(selected_data)
    global_ratio = (global_count / total_count * 100) if total_count else 0

    if not selected_data.empty:
        most_common_domain = selected_data["분야"].replace("", pd.NA).dropna().value_counts()
        top_domain = most_common_domain.index[0] if not most_common_domain.empty else "자료 없음"
    else:
        top_domain = "자료 없음"

    metric1, metric2, metric3, metric4 = st.columns(4)
    metric1.metric("📰 월간 수집 기사", f"{total_count:,}건", f"{count_delta:+,}건 전월 대비", delta_color="off")
    metric2.metric("🏆 최다 수집 분야", top_domain)
    metric3.metric("🌐 글로벌 기사", f"{global_count:,}건", f"전체의 {global_ratio:.1f}%", delta_color="off")
    metric4.metric("📂 분석 대상 분야", f"{selected_data['분야'].nunique()}개")

    st.divider()

    left, right = st.columns([1.05, 1.35], gap="large")

    with left:
        st.markdown("#### 📊 분야별 수집 현황")
        domain_counts = (
            selected_data["분야"].value_counts()
            .reindex(DOMAIN_ORDER, fill_value=0)
            .rename_axis("분야")
            .reset_index(name="기사 수")
        )
        if domain_counts["기사 수"].sum() > 0:
            fig = px.bar(
                domain_counts,
                x="분야",
                y="기사 수",
                color="분야",
                color_discrete_map=DOMAIN_COLORS,
                text="기사 수",
            )
            fig.update_layout(
                height=300, showlegend=False,
                margin=dict(l=20, r=8, t=20, b=20),
                xaxis_title="", yaxis_title="기사 수",
                paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
                font=dict(family="Malgun Gothic, sans-serif", size=12, color="#172B4D"),
                xaxis=dict(tickfont=dict(color="#172B4D", size=13), gridcolor="#E5EAF0"),
                yaxis=dict(title_font=dict(color="#334155"), tickfont=dict(color="#334155"), gridcolor="#E5EAF0"),
            )
            fig.update_traces(textposition="outside", textfont=dict(color="#172B4D", size=13))  # [수정]
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False}, theme=None)  # [수정]
        else:
            st.info("선택한 월에 수집된 데이터가 없습니다.")

    with right:
        st.markdown("#### 🔑 월간 핵심 키워드 Top 10")
        show_keyword_chart(current_counts, "", "home_top_keywords")

    st.divider()

    st.markdown("#### 🔄 전월 대비 주목 키워드")
    # [수정] 정의되지 않은 previous_counts 대신, 위에서 미리 계산한 previous_counts_all 사용
    if not current_counts.empty and not previous_counts_all.empty:
        comparison = pd.concat(
            [current_counts.rename("이번 달"), previous_counts_all.rename("전월")],
            axis=1
        ).fillna(0)
        comparison["증감"] = comparison["이번 달"] - comparison["전월"]
        comparison = comparison.sort_values("증감", ascending=False)
        increases = comparison[comparison["증감"] > 0].head(5).copy()

        if not increases.empty:
            increases["이번 달"] = increases["이번 달"].astype(int)
            increases["전월"] = increases["전월"].astype(int)
            increases["증감"] = increases["증감"].astype(int).map(lambda x: f"+{x}")
            increases.index.name = "키워드"
            st.dataframe(increases.reset_index(), use_container_width=True, hide_index=True)
            st.caption("단어 출현 횟수의 단순 차이입니다. 기사 수 변화의 영향도 함께 고려해 해석해 주세요.")
        else:
            st.info("전월보다 출현 횟수가 증가한 키워드가 없습니다.")
    elif not current_counts.empty:
        st.info("전월 데이터가 없어 이번 달과 비교할 수 없습니다.")
    else:
        st.info("키워드 분석에 사용할 데이터가 없습니다.")

    st.divider()

    st.markdown("#### 📰 분야별 주요 기사")
    for domain in DOMAIN_ORDER:
        domain_articles = selected_data[selected_data["분야"] == domain]
        if not domain_articles.empty:
            with st.expander(f"{domain} 분야 · {len(domain_articles)}건", expanded=(domain == top_domain)):
                show_article_list(domain_articles, f"home_{domain}", limit=2)

    with st.expander("📚 전체 수집 기사 목록"):
        search_col, domain_col = st.columns([2, 1])
        all_query = search_col.text_input("제목·원문·시사점 검색", key="home_all_search")
        all_domain = domain_col.selectbox("분야 필터", ["전체"] + DOMAIN_ORDER, key="home_all_domain")

        filtered = selected_data.copy()
        if all_domain != "전체":
            filtered = filtered[filtered["분야"] == all_domain]
        if all_query:
            mask = (
                filtered["제목"].str.contains(all_query, case=False, na=False)
                | filtered["원문내용"].str.contains(all_query, case=False, na=False)
                | filtered["시사점"].str.contains(all_query, case=False, na=False)
            )
            filtered = filtered[mask]
        show_article_list(filtered, "home_all")

# =========================================================
# 6. 분야별 상세 화면 - 모든 분야 동일한 구성
# =========================================================
else:
    current_domain = page.split(" ", 1)[1]
    domain_data = selected_data[selected_data["분야"] == current_domain].copy()
    domain_previous = previous_data[previous_data["분야"] == current_domain].copy() if not previous_data.empty else pd.DataFrame()

    st.subheader(f"{ {'국방': '🪖', '소방': '🚒', '치안': '🚔', '안보': '🛡️'}[current_domain] } {current_domain} 분야 동향")
    st.caption(f"{selected_month} 기준 · 총 {len(domain_data):,}건 수집")

    current_counts = get_word_counts(domain_data)
    previous_counts = get_word_counts(domain_previous)

    article_count = len(domain_data)
    global_count = count_global_articles(domain_data)
    top_keyword = current_counts.index[0] if not current_counts.empty else "자료 없음"
    top_frequency = int(current_counts.iloc[0]) if not current_counts.empty else 0

    c1, c2, c3 = st.columns(3)
    c1.metric("📰 수집 기사", f"{article_count:,}건")
    c2.metric("🔑 최다 출현 키워드", top_keyword)
    c3.metric("🌐 글로벌 기사", f"{global_count:,}건")

    st.divider()

    left, right = st.columns([1, 1.15], gap="large")

    with left:
        st.markdown("#### ☁️ 핵심 키워드 분포")
        if not current_counts.empty:
            current_dir = Path(__file__).resolve().parent
            font_candidates = [
                current_dir / "font.ttf",
                Path("C:/Windows/Fonts/malgun.ttf"),
                Path("/usr/share/fonts/truetype/nanum/NanumGothic.ttf"),
            ]
            font_path = next((str(p) for p in font_candidates if p.exists()), None)

            if font_path:
                cloud = WordCloud(
                    font_path=font_path,
                    background_color="white",
                    width=700,
                    height=520,
                    max_words=60,
                    collocations=False,
                    colormap="Blues",
                    prefer_horizontal=0.9,
                ).generate_from_frequencies(current_counts.to_dict())
                fig, ax = plt.subplots(figsize=(7, 4.3), dpi=150)
                ax.imshow(cloud, interpolation="bilinear")
                ax.axis("off")
                st.pyplot(fig, use_container_width=True)
                plt.close(fig)
            else:
                st.warning("한글 폰트 파일을 찾지 못해 워드클라우드를 표시할 수 없습니다. font.ttf를 파이썬 파일과 같은 폴더에 두면 표시됩니다.")
        else:
            st.info("해당 월에 분석할 키워드가 없습니다.")

    with right:
        show_keyword_chart(current_counts, "주요 키워드 출현 빈도 Top 10", f"{current_domain}_top_keywords")

    st.divider()

    st.markdown("#### 🔄 전월 대비 키워드 변화")
    if not current_counts.empty and not previous_counts.empty:
        comparison = pd.concat(
            [current_counts.rename("이번 달"), previous_counts.rename("전월")],
            axis=1
        ).fillna(0)
        comparison["증감"] = comparison["이번 달"] - comparison["전월"]
        comparison = comparison.sort_values("증감", ascending=False).head(10)
        comparison["이번 달"] = comparison["이번 달"].astype(int)
        comparison["전월"] = comparison["전월"].astype(int)
        comparison["증감"] = comparison["증감"].astype(int).map(lambda x: f"{x:+d}")
        comparison.index.name = "키워드"
        st.dataframe(comparison.reset_index(), use_container_width=True, hide_index=True)
        st.caption("출현 횟수의 차이를 나타내며, 수집 기사 수가 달라질 경우 절대 빈도도 함께 확인해 주세요.")
    else:
        st.info("전월 또는 당월 데이터가 부족해 비교할 수 없습니다.")

    st.divider()

    st.markdown("#### 🔍 기사 검색 및 원문 확인")
    filter1, filter2, filter3 = st.columns([1.5, 1, 1])
    keyword_query = filter1.text_input("키워드 검색", key=f"{current_domain}_query")
    source_options = ["전체"] + sorted([x for x in domain_data["출처"].dropna().unique() if x])
    selected_source = filter2.selectbox("출처", source_options, key=f"{current_domain}_source")

    date_values = domain_data["datetime"].dropna()
    if not date_values.empty:
        min_date = date_values.min().date()
        max_date = date_values.max().date()
        date_range = filter3.date_input(
            "수집 기간",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
            key=f"{current_domain}_dates",
        )
    else:
        date_range = None

    result = domain_data.copy()

    if keyword_query:
        mask = (
            result["제목"].str.contains(keyword_query, case=False, na=False)
            | result["원문내용"].str.contains(keyword_query, case=False, na=False)
            | result["시사점"].str.contains(keyword_query, case=False, na=False)
        )
        result = result[mask]

    if selected_source != "전체":
        result = result[result["출처"] == selected_source]

    if date_range and isinstance(date_range, (tuple, list)) and len(date_range) == 2:
        start_date, end_date = date_range
        result = result[
            result["datetime"].dt.date.between(start_date, end_date)
            | result["datetime"].isna()
        ]

    st.caption(f"검색 결과: {len(result):,}건")
    show_article_list(result, f"{current_domain}_results")