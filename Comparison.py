import streamlit as st
from meridian_theme import apply_theme, PALETTE, kpi_row 
import yfinance as yf 
import numpy as np 
import pandas as pd
import matplotlib.pyplot as plt 
import FinanceDataReader as fdr
from datetime import datetime, timedelta

apply_theme("Comparison", "Cross-index correlation · Relative performance · Volatility")

c_sel1, c_sel2 = st.columns(2)
index = c_sel1.selectbox("Index",["CAC 40", "Euro Stoxx 50","Nasdaq 100","Nikkei 225","Kospi 200"])
selection ={
    "CAC 40" : "^FCHI", 
    "Euro Stoxx 50" : "^STOXX50E",
    "Nasdaq 100" : "^NDX",
    "Nikkei 225" : "^N225",
    "Kospi 200" : "KS200"
}

today = datetime.today()

start_1y = today - timedelta(days=365)

indexes = selection[index]
if index == "Kospi 200":
     data_kospi_vol = fdr.DataReader("KS200",start_1y)
     close_vol = data_kospi_vol["Close"].dropna()

else: 
     data_vol = yf.download(indexes,period="1y",interval="1d")
     close_vol = data_vol["Close"][indexes].dropna()

index2nd = c_sel2.selectbox("Index Correlation Comparison",["CAC 40", "Euro Stoxx 50","Nasdaq 100","Nikkei 225","Kospi 200"])

indexes2nd = selection[index2nd]

if indexes == indexes2nd:
    st.warning("Select two different indexes")
    st.stop()

elif index2nd == "Kospi 200":
    data_kospi_vol2ndindex = fdr.DataReader("KS200",start_1y)
    close2ndindex = data_kospi_vol2ndindex["Close"].dropna()
else: 
    data_2ndindex = yf.download(indexes2nd,period="1y",interval="1d")
    close2ndindex = data_2ndindex["Close"][indexes2nd].dropna()

frame_close2ndindex = close2ndindex.to_frame()
frame_close_vol = close_vol.to_frame()
df_comparison = frame_close_vol.join(frame_close2ndindex,on=None,how="inner")

if len(df_comparison) < 133:
    st.error("Insufficient common historical data for comparison.")
    st.stop()

npdf_comparison = np.array(df_comparison)

base100_index1 = (npdf_comparison[-133:,0]/npdf_comparison[-133,0])*100
base100_index2 = (npdf_comparison[-133:,1]/npdf_comparison[-133,1])*100

rend_journalier1nd = ((npdf_comparison[1:,0]/npdf_comparison[:-1,0])-1)*100
rend_journalier2nd = ((npdf_comparison[1:,1]/npdf_comparison[:-1,1])-1)*100

correlation = np.corrcoef([rend_journalier1nd,rend_journalier2nd],rowvar=True)*100
correlation6mo = np.corrcoef([rend_journalier1nd[-132:],rend_journalier2nd[-132:]],rowvar=True)*100

st.subheader("6-Months Daily Returns Correlation")

col1, col2 = st.columns(2)

with col1:
    st.metric("Correlation (6 months)",correlation6mo[1,0],format="%.2f%%")
with col2:
    st.metric("Correlation (1 year)",correlation[1,0],format="%.2f%%")
plt.figure(figsize=(12,3.8))
plt.scatter(rend_journalier1nd,rend_journalier2nd,label="Daily Returns",alpha=0.45,s=12,color=PALETTE["band"],edgecolors="none")
plt.xlabel("Daily Returns "+index+" (%)")
plt.ylabel("Daily Returns "+index2nd+" (%)")
a, b = np.polyfit(rend_journalier1nd,rend_journalier2nd,1)
x = np.linspace(min(rend_journalier1nd),max(rend_journalier1nd),100)
y = a*x + b
plt.text(0.03,0.95,f"y={a:.2f}x {b:.2f}",transform=plt.gca().transAxes)
plt.plot(x,y,color=PALETTE["accent"],label="Linear Regression")
plt.legend()
st.pyplot(plt)

dates_base100 = df_comparison.index[:]

st.subheader("6-Months Relative Performance")
plt.figure(figsize=(12,3.8))

plt.plot(dates_base100[-133:],base100_index1[-133:],label=index)
plt.plot(dates_base100[-133:],base100_index2[-133:],label=index2nd)
plt.ylabel("Evolution (base 100)")
plt.axhline(y=100,c=PALETTE["muted"],ls="--",lw=1,label="Base 100")
plt.legend()
st.pyplot(plt)

volatilities1nd = []
list_volatilities1nd = []

for i in range(0,len(rend_journalier1nd)):
    volatilities1nd.append(rend_journalier1nd[i])
    if len(volatilities1nd) >= 132:
        vol_glissante1nd = np.std(volatilities1nd,ddof=1)*np.sqrt(252)
        list_volatilities1nd.append(vol_glissante1nd)
        volatilities1nd.pop(0)
    else:
        continue 

volatilities2nd = []
list_volatilities2nd = []

for i in range(0,len(rend_journalier2nd)):
    volatilities2nd.append(rend_journalier2nd[i])
    if len(volatilities2nd) >= 132:
        vol_glissante2nd = np.std(volatilities2nd,ddof=1)*np.sqrt(252)
        list_volatilities2nd.append(vol_glissante2nd)
        volatilities2nd.pop(0)
    else:
        continue 

dates_vol = df_comparison.index[132:]

st.subheader("6-Months Rolling Annualized Volatility")
plt.figure(figsize=(12,3.8))
plt.plot(dates_vol[-132:],list_volatilities1nd[-132:],label=index)
plt.plot(dates_vol[-132:],list_volatilities2nd[-132:],label=index2nd)
plt.ylabel("Volatility (%)")
plt.legend()
st.pyplot(plt)
