
import numpy as np 
import matplotlib.pyplot as plt 
import streamlit as st
from meridian_theme import apply_theme, PALETTE, kpi_row 
import yfinance as yf 
import FinanceDataReader as fdr
from datetime import datetime, timedelta
from scipy.stats import norm, skew

apply_theme("Market Overview", "Equity markets · Analytics · Risk monitoring")

index = st.selectbox("Index",["CAC 40", "Euro Stoxx 50","Nasdaq 100","Nikkei 225","Kospi 200"])
selection ={
    "CAC 40" : "^FCHI", 
    "Euro Stoxx 50" : "^STOXX50E",
    "Nasdaq 100" : "^NDX",
    "Nikkei 225" : "^N225",
    "Kospi 200" : "KS200"
}

indexes = selection[index]

today = datetime.today()

start_6m = today - timedelta(days=183)
start_1y = today - timedelta(days=365)

if index == "Kospi 200":
     data_kospi = fdr.DataReader("KS200",start_6m)
     close = data_kospi["Close"].dropna()

     data_kospi_vol = fdr.DataReader("KS200",start_1y)
     close_vol = data_kospi_vol["Close"].dropna()

else: 
     data = yf.download(indexes, period="6mo",interval="1d")
     data_vol = yf.download(indexes,period="1y",interval="1d")
     close = data["Close"][indexes].dropna()
     close_vol = data_vol["Close"][indexes].dropna()

if len(close)<66 or len(close_vol)<2: 
     st.error("Insufficient historical data for this index.")
     st.stop()
     
data1mo = close.iloc[-22]
data3mo = close.iloc[-66]
data6mo = close.iloc[0]

rend1mois = ((close.iloc[-1]/data1mo)-1)*100
rend3mois = ((close.iloc[-1]/data3mo)-1)*100
rend6mois = ((close.iloc[-1]/data6mo)-1)*100

npclose_vol = np.array(close_vol)

rend_journalier = ((npclose_vol[1:]/npclose_vol[:-1])-1)*100

mean_rend = np.mean(rend_journalier)
vol_rend = np.std(rend_journalier,ddof=1)
skewness = skew(rend_journalier)
x = np.linspace(mean_rend-4*vol_rend,mean_rend+4*vol_rend,100)
loi_gausienne = norm.pdf(x,loc=mean_rend,scale=vol_rend)

st.subheader("Equity performance")

rendements = [rend1mois,rend3mois,rend6mois]
labels = ["1M return (%)","3M return (%)","6M return (%)"]


kpi_row([(labels[i], rendements[i], "+.2f", True) for i in range(len(rendements))])
        
st.subheader("Index Price Evolution (6M)")
plt.figure(figsize=(12,3.8))

plt.plot(close,color=PALETTE["accent"],label=index,linewidth=1.6)
plt.ylabel("Index Level")
plt.legend()
st.pyplot(plt)

col4, col5 = st.columns([2,1])

with col4:
    st.subheader("Daily Returns Distribution (1Y)")
    plt.figure(figsize=(8,5))
    plt.hist(rend_journalier,30,density=True,label="Daily Returns",color=PALETTE["band"],alpha=0.55,edgecolor=PALETTE["panel"])
    plt.plot(x,loi_gausienne,c=PALETTE["accent"],label="Normal Distribution")
    plt.xlabel("Daily Returns (%)")
    plt.ylabel("Probability Density")
    plt.legend()
    st.pyplot(plt)

with col5:
    st.metric("Mean Return (1Y)",mean_rend,format="%.2f%%")
    st.metric("Annualized Volatility",vol_rend*np.sqrt(252),format="%.2f%%")
    st.metric("Skewness (1Y)",skewness,format="%.2f") 
