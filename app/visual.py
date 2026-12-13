import streamlit as st

def aplicar_estilo_metricas():
    st.markdown("""
    <style>
    div[data-testid="stMetric"]{min-width:0!important;overflow:visible!important}
    div[data-testid="stMetricLabel"]{font-size:.78rem!important}
    div[data-testid="stMetricLabel"],div[data-testid="stMetricLabel"] *{
      color:#26344F!important;font-weight:600!important}
    div[data-testid="stMetricValue"],div[data-testid="stMetricValue"]>div{
      font-size:clamp(1.05rem,1.25vw,1.28rem)!important;line-height:1.25!important;
      white-space:normal!important;overflow-wrap:anywhere!important;word-break:break-word!important;
      text-overflow:clip!important;overflow:visible!important}
    .insight-box{background:#fff;border:1px solid #DCE5F2;border-left:4px solid #1765F5;
      border-radius:9px;padding:13px 16px;margin:8px 0 14px;color:#26344F;line-height:1.55}
    </style>""",unsafe_allow_html=True)