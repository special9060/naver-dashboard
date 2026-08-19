import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

# 1. 웹페이지 기본 설정
st.set_page_config(page_title="일일 분석 대시보드", layout="wide")

# ==========================================
# 2. 왼쪽 사이드바 (메뉴바)
# ==========================================
st.sidebar.title("📌 대시보드 메뉴")
menu = st.sidebar.radio("이동할 페이지를 선택하세요:", ["어제 매출 요약", "매출 분석"])
st.sidebar.divider()

if st.sidebar.button("🔄 데이터 새로고침"):
    st.cache_data.clear() 
    st.rerun()            

# ==========================================
# 3. 데이터 불러오기 함수
# ==========================================
@st.cache_data
def load_data():
    sheet_id = "1kVbqypnRTznf6SEeCPH8116sMD5D_ZCisB-m2r8PJFY" 
    url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:csv"
    
    try:
        df = pd.read_csv(url)
        return df
    except Exception as e:
        st.error(f"데이터를 불러오지 못했습니다. 에러 내용: {e}")
        return pd.DataFrame()

df = load_data()

# ==========================================
# 4. 선택한 메뉴에 따라 화면 다르게 보여주기
# ==========================================
if not df.empty:
    
    if menu == "어제 매출 요약":
        st.title("💡 어제 매출 요약 및 비교")
        
        # 1단계: 비교에 필요한 기준 날짜들을 정확히 계산합니다.
        today = datetime.now()
        d_1 = (today - timedelta(days=1)).strftime("%Y-%m-%d") # 어제
        d_2 = (today - timedelta(days=2)).strftime("%Y-%m-%d") # 그제 (전일 대비용)
        d_8 = (today - timedelta(days=8)).strftime("%Y-%m-%d") # 7일 전 (전주 동요일 대비용)
        
        st.write(f"기준일: **{d_1}**")
        st.divider()
        
        if '날짜' in df.columns and '판매금액(순)' in df.columns:
            
            # 2단계: 문자로 된 숫자에서 쉼표(,)를 빼고 진짜 숫자로 바꿉니다.
            df['판매금액(순)'] = pd.to_numeric(
                df['판매금액(순)'].astype(str).str.replace(',', ''), 
                errors='coerce'
            ).fillna(0)
            
            # 3단계: '날짜'별로 매출을 묶어서 싹 더해줍니다. (일별 합계)
            daily_sales = df.groupby('날짜')['판매금액(순)'].sum()
            
            # 4단계: 날짜별로 필요한 매출 금액만 쏙쏙 뽑아옵니다. (해당 날짜에 데이터가 없으면 0원)
            sales_d1 = daily_sales.get(d_1, 0)
            sales_d2 = daily_sales.get(d_2, 0)
            sales_d8 = daily_sales.get(d_8, 0)
            
            # 전체 데이터의 하루 평균 매출을 구합니다.
            sales_avg = daily_sales.mean() if not daily_sales.empty else 0
            
            # 5단계: 화면을 3칸으로 나누어 깔끔하게 띄워줍니다.
            col1, col2, col3 = st.columns(3)
            
            # delta 값에 차액을 넣어주면 증감 화살표가 자동으로 생성됩니다.
            with col1:
                st.metric(
                    label="총 판매금액(순) [전일 대비]", 
                    value=f"{int(sales_d1):,} 원", 
                    delta=f"{int(sales_d1 - sales_d2):,} 원"
                )
            with col2:
                st.metric(
                    label="총 판매금액(순) [전주 동요일 대비]", 
                    value=f"{int(sales_d1):,} 원", 
                    delta=f"{int(sales_d1 - sales_d8):,} 원"
                )
            with col3:
                st.metric(
                    label="총 판매금액(순) [전체 일평균 대비]", 
                    value=f"{int(sales_d1):,} 원", 
                    delta=f"{int(sales_d1 - sales_avg):,} 원"
                )
                
        else:
            st.warning("데이터에 '날짜' 또는 '판매금액(순)' 열이 정확히 있는지 확인해주세요.")
            
    elif menu == "매출 분석":
        st.title("💰 매출 분석")
        st.info("이곳은 매출 상세 분석을 위한 공간입니다.")

else:
    st.warning("표시할 데이터가 없습니다. 시트에 데이터가 입력되어 있는지 확인해주세요.")