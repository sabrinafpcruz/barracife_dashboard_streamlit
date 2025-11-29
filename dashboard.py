import streamlit as st
import requests
import pandas as pd
import plotly.express as px
from streamlit_autorefresh import st_autorefresh

# =============================
# CONFIG
# =============================
CHANNEL_ID = "3186483"
READ_API_KEY = "8L0N30GVXERKOQ94"

URL = f"https://api.thingspeak.com/channels/{CHANNEL_ID}/feeds.json?api_key={READ_API_KEY}&results=200"

st.set_page_config(page_title="Monitoramento de Encostas", layout="wide")

st.title("Monitoramento Inteligente de Encostas - BARRACIFE")
st.markdown("Painel de monitoramento em tempo real dos sensores instalados na barreira.")

# Campos:
# field1: Energia / Vibração
# field2: Umidade do Solo (ADC)
# field3: Umidade do ar
# field4: Temperatura

# ===========================================
#   FUNÇÃO PARA COLETAR DADOS
# ===========================================
@st.cache_data(ttl=15)
def get_data():
    try:
        r = requests.get(URL, timeout=5)
        feeds = r.json()["feeds"]
        df = pd.DataFrame(feeds)

        df["created_at"] = pd.to_datetime(df["created_at"])
        df["vibracao"] = pd.to_numeric(df["field1"])
        df["solo"] = pd.to_numeric(df["field2"])
        df["umidade_ar"] = pd.to_numeric(df["field3"])
        df["temperatura"] = pd.to_numeric(df["field4"])

        return df

    except Exception as e:
        st.error(f"Erro ao acessar ThingSpeak: {e}")
        return pd.DataFrame()

# ===========================================
#   CONFIG DE ATUALIZAÇÃO
# ===========================================
st.sidebar.header("Configurações")
refresh_rate = st.sidebar.slider("Taxa de atualização (segundos):", 5, 60, 15)

# Atualiza automaticamente sem loop infinito
st_autorefresh(interval=refresh_rate * 1000, key="refresh")

# ===========================================
#   CARREGAR DADOS
# ===========================================
df = get_data()

if df.empty:
    st.warning("Nenhum dado disponível...")
    st.stop()

latest = df.iloc[-1]

# ===========================================
#   CARDS SUPERIORES
# ===========================================
st.markdown("## Dados Atuais")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Umidade do Ar (%)", latest["umidade_ar"])
col2.metric("Temperatura (°C)", latest["temperatura"])
col3.metric("Umidade do Solo (ADC)", latest["solo"])
col4.metric("Energia / Vibração", latest["vibracao"])

# ===========================================
#   ALERTAS
# ===========================================
st.markdown("## Sistema de Alertas")

alertas = []

if latest["solo"] < 1200:
    alertas.append("Solo extremamente úmido / encharcado — risco elevado.")
elif latest["solo"] < 1700:
    alertas.append("Solo muito úmido — risco moderado.")

if latest["vibracao"] > 8:
    alertas.append("Vibração intensa detectada.")
elif latest["vibracao"] > 4:
    alertas.append("Vibração moderada detectada.")

if latest["umidade_ar"] > 85:
    alertas.append("Umidade do ar muito alta — ambiente instável.")

if latest["temperatura"] > 40:
    alertas.append("Temperatura muito alta — risco de ressecamento superficial seguido de colapso.")

if alertas:
    st.error(" | ".join(alertas))
else:
    st.success("Nenhum alerta detectado. Sistema estável.")

# ===========================================
#   GRÁFICOS
# ===========================================
st.markdown("## Gráficos em Tempo Real")

fig1 = px.line(df,  y="vibracao", title="Nível de Vibração")
fig2 = px.line(df,  y="solo", title="Umidade do Solo (ADC)")
fig3 = px.line(df,  y="umidade_ar", title="Umidade do Ar (%)")
fig4 = px.line(df,  y="temperatura", title="Temperatura (°C)")

st.plotly_chart(fig1, width="stretch")
st.plotly_chart(fig2, width="stretch")
st.plotly_chart(fig3, width="stretch")
st.plotly_chart(fig4, width="stretch")

