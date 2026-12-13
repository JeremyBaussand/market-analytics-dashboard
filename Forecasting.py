import numpy as np 
import pandas as pd 
import matplotlib.pyplot as plt
import yfinance as yf
import streamlit as st
from meridian_theme import apply_theme, PALETTE, kpi_row
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, log_loss 
import FinanceDataReader as fdr
from datetime import datetime, timedelta
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import TimeSeriesSplit

apply_theme("Forecasting", "Monte Carlo simulation · Volatility regime classifier")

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

start_5y = today - timedelta(days=1825)

if index == "Kospi 200":
     data_kospi_vol = fdr.DataReader("KS200",start_5y)
     close_vol = data_kospi_vol["Close"].dropna()

else: 
     data_vol = yf.download(indexes,period="5y",interval="1d")
     close_vol = data_vol["Close"][indexes].dropna()

if len(close_vol)<2: 
     st.error("Insufficient historical data for this index.")
     st.stop()

npclose_vol = np.array(close_vol)

log_rend_journalier = np.log((npclose_vol[1:])/(npclose_vol[:-1]))
mu_log = np.mean(log_rend_journalier)
sigma_log = np.std(log_rend_journalier,ddof=1)

H = 30
N = 100000

Z = np.random.default_rng(42).standard_normal((H,N))

dt = 1
log_rend_sim = mu_log*dt + sigma_log*np.sqrt(dt)*Z

somme_log = np.cumsum(log_rend_sim,axis=0)

S0 = npclose_vol[-1]
S_t = S0*np.exp(somme_log)

end_sim = np.mean(S_t,axis=1)
lower_bound = np.percentile(S_t,15,axis=1)
upper_bound = np.percentile(S_t,85,axis=1)

future_dates = pd.bdate_range(start=close_vol.index[-1]+pd.Timedelta(days=1),periods=H)

st.subheader("Price & 30-day Monte Carlo projection")
plt.figure(figsize=(12,4.2))
plt.plot(close_vol,color=PALETTE["accent"],label="Historical Price (5 years)")
plt.plot(future_dates,end_sim,color=PALETTE["band"],label="Prediction Price",linewidth=1.8)
plt.fill_between(future_dates,lower_bound,upper_bound,color=PALETTE["band"],alpha=0.18,label="70% Simulation Interval")
plt.xlabel("Time")
plt.ylabel("Index Level")
plt.legend()
st.pyplot(plt)


#Logistic Regression 

today = datetime.today()

start_10y = today - timedelta(days=3650)

if index == "Kospi 200":
     data_kospi_vol = fdr.DataReader("KS200",start_10y)
     close_vol = data_kospi_vol["Close"].dropna()
else: 
     data_vol = yf.download(indexes,period="10y",interval="1d")
     close_vol = data_vol["Close"][indexes].dropna()

if len(close_vol)<2: 
     st.error("Insufficient historical data for this index.")
     st.stop()

log_ret = np.log(close_vol).diff()

#1ère variable seule
vol_5j = log_ret.rolling(5).std()

vol_20j = log_ret.rolling(20).std()
rend_5j = log_ret.rolling(5).sum()
data_vix = yf.download("^VIX",period="10y",interval="1d")
close_vix = data_vix["Close"]["^VIX"].dropna()
vix = close_vix.reindex(close_vol.index).ffill()
vix = vix.shift(1)  

vol_future_5j = vol_5j.shift(-5)

data = pd.DataFrame({"Volatilité 5 jours" : vol_5j,"Volatilité 20 jours" : vol_20j, "Rendement 5 jours" : rend_5j,"VIX" : vix,"Volatilité future" : vol_future_5j}).dropna()
split = int(len(data)*0.8)
train = data.iloc[:split-5]
test = data.iloc[split:]

mediane = train["Volatilité future"].median()

X_train = train[["Volatilité 5 jours","Volatilité 20 jours","Rendement 5 jours","VIX"]]
X_test = test[["Volatilité 5 jours","Volatilité 20 jours","Rendement 5 jours","VIX"]]
y_train = (train["Volatilité future"]>mediane).astype(int)
y_test = (test["Volatilité future"]>mediane).astype(int)

model = make_pipeline(StandardScaler(),LogisticRegression()).fit(X_train,y_train)
prediction = model.predict_proba(X_test)[:,1]
p_naif = np.full(len(y_test),y_train.mean())

auc = roc_auc_score(y_test,prediction)
ll = log_loss(y_test,prediction)

st.subheader("Volatility regime classifier (out-of-sample)")
m1, m2, m3 = st.columns(3)
m1.metric("AUC", auc, format="%.3f")
m2.metric("Log loss", ll, format="%.4f")
m3.metric("Log loss naive", log_loss(y_test,p_naif), format="%.4f")

fig, ax = plt.subplots(figsize=(12,4.2))

ax.plot(test.index,prediction,label="Prediction",color=PALETTE["band"],linewidth=1.4)
ax2 = ax.twinx()
ax2.plot(test.index,test["Volatilité future"],color=PALETTE["accent"],alpha=0.6,linewidth=1,label="Future Volatility")
ax2.axhline(mediane,ls="--",lw=1,color=PALETTE["accent"],label="Mediane (train)")
fig.legend(loc="upper left", ncol=3)
ax.axhline(y=0.5,ls=":",lw=1,color=PALETTE["muted"])
ax.set_ylabel("Probability (high vol)")
ax2.set_ylabel("Future Volatility Realised")
st.pyplot(fig)

features = ["Volatilité 5 jours", "Volatilité 20 jours", "Rendement 5 jours", "VIX"]

features_live = pd.DataFrame({"Volatilité 5 jours" : vol_5j,"Volatilité 20 jours" : vol_20j, "Rendement 5 jours" : rend_5j,"VIX" : vix}).dropna()
derniere_ligne = features_live.iloc[[-1]]
mediane_full = data["Volatilité future"].median()
y_full = (data["Volatilité future"] > mediane_full).astype(int)
model_final = make_pipeline(StandardScaler(), LogisticRegression())
model_final.fit(data[features], y_full)

proba = model_final.predict_proba(derniere_ligne)[:, 1][0]
mediane_annualisee = mediane_full * np.sqrt(252)

if proba < 0.35:
    regime = "🟢 Calme"
elif proba <= 0.65:
    regime = "🟡 Neutre"
else:
    regime = "🔴 Agité"

st.subheader("Next-week volatility regime")
st.write(f"La semaine prochaine, il y a **{proba:.0%}** de chances que la volatilité "f"soit plus élevée que la médiane sur 10 ans de **{mediane_annualisee:.1%}** (annualisée).")

