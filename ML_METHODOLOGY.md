# TriVestIQ Machine Learning Methodology

This document details the mathematical, algorithmic, and engineering architecture powering the TriVestIQ stock forecasting engine.

---

## 📐 Mathematical Formulation

### 1. Data Stationarity and Preprocessing
Raw financial price series are non-stationary and exhibit random walk behavior. Training deep neural networks directly on raw prices leads to poor convergence and high generalizability error. 

To achieve stationarity, TriVestIQ calculates daily log returns (percentage changes) for the close prices:
$$R_t = \ln\left(\frac{P_t}{P_{t-1}}\right) \approx \frac{P_t - P_{t-1}}{P_{t-1}}$$

These returns are scaled into $[0, 1]$ using a `MinMaxScaler` prior to model input:
$$x'_t = \frac{x_t - \min(x)}{\max(x) - \min(x)}$$

### 2. Stacked LSTM Sequence Architecture
Long Short-Term Memory (LSTM) networks address the vanishing gradient problem of standard recurrent neural networks by introducing cell states ($C_t$) regulated by three gates: input ($i_t$), forget ($f_t$), and output ($o_t$).

The mathematical updates at step $t$ are:
$$f_t = \sigma(W_f \cdot [h_{t-1}, x_t] + b_f)$$
$$i_t = \sigma(W_i \cdot [h_{t-1}, x_t] + b_i)$$
$$\tilde{C}_t = \tanh(W_c \cdot [h_{t-1}, x_t] + b_c)$$
$$C_t = f_t * C_{t-1} + i_t * \tilde{C}_t$$
$$o_t = \sigma(W_o \cdot [h_{t-1}, x_t] + b_o)$$
$$h_t = o_t * \tanh(C_t)$$

TriVestIQ constructs sliding temporal windows of length $T = 60$ days:
$$\mathbf{X}_i = \{x'_{i}, x'_{i+1}, \dots, x'_{i+T-1}\}$$
The network maps this window to predict the vector of next $N = 10$ days of returns:
$$\mathbf{y}_i = \{x'_{i+T}, \dots, x'_{i+T+N-1}\}$$

---

## 🧠 Core Algorithmic Architecture

```text
       +------------------------------------+
       |   Daily OHLCV Data Ingestion       |
       +-----------------+------------------+
                         |
                         v
       +-----------------+------------------+
       |   Sequence return conversion       |
       +-----------------+------------------+
                         |
                         v
       +-----------------+------------------+
       |    Stacked LSTM Neural Network     |
       |  LSTM(64) -> Dropout -> LSTM(32)   |
       +-----------------+------------------+
                         |
                         v
       +-----------------+------------------+
       |  Base Price Curve Forecast (Close)  |
       +-----------------+------------------+
                         |
                         v
       +-----------------+------------------+
       |   Multi-Factor Hybrid Adjustment   |
       |  - Options Put-Call Ratio (PCR)    |
       |  - Implied Volatility & Skew       |
       |  - FinBERT / VADER Ecosystem News  |
       +-----------------+------------------+
                         |
                         v
       +-----------------+------------------+
       |   Random Forest Meta-Classifier    |
       |  Computes directional buy/sell     |
       |  confidence & feature importances  |
       +------------------------------------+
```

---

## 📰 Sentiment Engine Pipeline

The sentiment engine utilizes a dual-model NLP approach:
1. **FinBERT**: A domain-specific transformer model based on Google's BERT, pre-trained on financial corpora. It resolves complex financial jargon and classifies sentiment contextually.
2. **VADER**: A lexicon and rule-based sentiment analysis tool optimized for social text and headline sentiment.

### Corporate Ecosystem Weighting
Instead of analyzing the target stock in isolation, TriVestIQ crawls news for related entities. Sentiment is aggregated as a composite daily vector:

$$\text{Sentiment Score} = 0.7 \cdot \text{VADER}_{\text{compound}} + 0.3 \cdot \text{FinBERT}_{\text{score}}$$

The influence of sentiment on the predicted price returns decays linearly over the prediction horizon to reflect the short-term impact of media announcements:
$$\text{Sentiment Boost}_d = \text{Score} \times \text{MAX\_BOOST} \times \left(1 - \frac{d}{N}\right)$$

---

## 📈 Derivatives Analytics

To capture institutional positioning ("smart money"), the Derivatives Engine calculates features from live options chains and futures:

* **Put-Call Ratio (PCR)**:
  $$\text{PCR} = \frac{\sum \text{Open Interest (Puts)}}{\sum \text{Open Interest (Calls)}}$$
  High PCR indicates hedging/bearish sentiment, while low PCR represents speculation/bullish sentiment.
* **Implied Volatility (IV)**:
  Calculated as the mean implied volatility of At-The-Money (ATM) options (within $\pm2\%$ of spot price) to quantify expected market risk.
* **Volatility Skew**:
  $$\text{Skew} = \text{IV}_{\text{puts}} - \text{IV}_{\text{calls}}$$
  A positive skew denotes increased demand for downside protection.
