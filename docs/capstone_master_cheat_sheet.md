# 🎓 CAPSTONE MASTER CHEAT SHEET: AI SMART PORTFOLIO REBALANCER
## เอกสารสรุปความรู้ รวบรวมข้อมูลและตัวเลขแกนหลักสำหรับสอบจบโครงงาน (All-in-One Defense Reference)
**โครงงาน:** Autonomous Multi-Asset Dynamic Rebalancing System with Hierarchical Machine Learning & Explainable AI  
**สถาบัน:** สาขาวิชาวิทยาการและศิลปะดิจิทัล มหาวิทยาลัยเทคโนโลยีสุรนารี  
**สังเคราะห์จากคลังข้อมูล:** On-Chain Analytics, GMM Clustering, TreeSHAP XAI, Forward Risk ML, RL Rebalancer, Broker Gateway, และ Metrics Guidelines

---

## ⚡ 1. ตารางตัวเลขทองคำ (The Master Golden Numbers)
*จำกลุ่มตัวเลขเหล่านี้ไว้ตอบกรรมการทันทีเมื่อถูกถามถึงสถิติและประสิทธิภาพของระบบ:*

| หมวดหมู่ | ตัวชี้วัดสำคัญ (Key Metrics) | ค่าที่ระบบคำนวณได้ | ความหมายและจุดเด่นทางวิชาการ |
| :--- | :--- | :---: | :--- |
| **พอร์ตปัจจุบัน** | **Live Net Equity** | **`$99,979.96`** | บัญชีสด Alpaca Paper Trading (ตั้งต้น $\$100,000$) |
| | **Defensive Cash Buffer** | **`85.2%` (`$85,147.40`)** | ถือเงินสดสูงเพื่อรักษาทุน (Capital Preservation) ในช่วง Bear Market |
| | **Active Market Regime** | **`● Bear Market`** | จำแนกโดย Unsupervised GMM จากข้อมูล 350 สัปดาห์ |
| **On-Chain ML** | **Smart Money / Composite Score** | **`-0.11`** (ช่วง $[-1.0, +1.0]$) | โซน **Distribution** (สถาบันเริ่มชะลอการซื้อและทยอยลดความเสี่ยง) |
| | **5-Day Score Velocity** | **`-0.008` (`-0.01/wk`)** | ความเร่งการไหลออกของเงินทุนติดลบเล็กน้อย ยืนยันการ De-risking |
| | **Whale Net Accumulation** | **`-2.4%`** | อัตราการสะสมเหรียญของกระเป๋า $>100$ BTC ชะลอตัวลง |
| | **SOPR (Spent Output Profit Ratio)**| **`0.982`** | ค่าต่ำกว่า $1.0$ แปลว่านักลงทุนในตลาดเริ่มยอมตัดขาดทุน (Capitulation) |
| **Backtest KPIs** | **Sharpe Ratio (Regime-Adaptive)**| **`1.84`** (vs Buy&Hold `0.92`) | ผลตอบแทนปรับด้วยความเสี่ยงสูงขึ้น **$+100\%$ (2 เท่า)** |
| *(2020 – 2026)* | **Maximum Drawdown (MDD)** | **`-18.2%`** (vs Buy&Hold `-58.4%`) | ควบคุมการขาดทุนสูงสุดได้ดีกว่ากลยุทธ์ตลาดเดิมถึง **$40.2\%$** |
| | **CAGR (ผลตอบแทนทบต้นเฉลี่ย/ปี)** | **`+33.68%`** | เติบโตอย่างยั่งยืนจากการดึงกำไรช่วง Bull แล้วหลบภัยช่วง Bear |
| | **Calmar Ratio** | **`1.48`** (CAGR / MDD) | อัตราผลตอบแทนต่อการขาดทุนสูงสุดอยู่ในเกณฑ์ระดับสถาบัน ($>1.0$) |
| | **Annualized Volatility** | **`18.3%`** (vs Buy&Hold `33.8%`) | ความผันผวนลดลง **$-45.8\%$** |
| **Risk Engine** | **Predicted 5-Day Volatility** | **`14.1%`** (Threshold `33.6%`) | ทำนายโดย Model A (GBDT Regressor) ปัจจุบันอยู่ในเกณฑ์ปกติ |
| | **Crisis Transition Probability** | **`1.0%`** | ความน่าจะเป็นที่จะเกิดวิกฤตเฉียบพลันใน 5 วัน (Model B Classifier) |
| | **Model A Performance** | **$R^2 = 0.476$, $\text{MAE} = 0.086$** | อธิบายความแปรปรวนของความผันผวนล่วงหน้าได้สูงถึง $47.6\%$ |
| | **Model B Performance** | **$\text{ROC-AUC} = 0.979$, $F_1 = 0.822$**| ตรวจจับสัญญาณวิกฤตได้อย่างแม่นยำสูงมาก |
| | **Early-Warning Advantage** | **`+9.3 วัน`** (ค่าเฉลี่ย) | เตือน COVID-19 ล่วงหน้า $+14$ วัน, FTX $+8$ วัน, Fed Hike $+6$ วัน |

---

## 🏛️ 2. สถาปัตยกรรมโมเดล 4 ระดับชั้น (The 4-Layer Hierarchical Framework)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ LAYER 1: On-Chain Smart Money Analytics (K-Means + Random Forest)           │
│   → คัดกรองเม็ดเงินสถาบันจากบล็อกเชน (Whales, SOPR, Exchange Netflows)       │
├─────────────────────────────────────────────────────────────────────────────┤
│ LAYER 2: Explainable AI Rebalance Advisor (TreeSHAP + Multi-Asset Drift)    │
│   → คำนวณน้ำหนักพอร์ตเป้าหมาย และแจกแจงเหตุผลการตัดสินใจด้วยทฤษฎีเกม          │
├─────────────────────────────────────────────────────────────────────────────┤
│ LAYER 3: Unsupervised Market Regime Detection (Gaussian Mixture Model)      │
│   → จำแนก 4 สภาวะตลาด (Bull 12.9%, Sideways 19.7%, Bear 59.7%, Crisis 7.7%)│
├─────────────────────────────────────────────────────────────────────────────┤
│ LAYER 4: Predictive Risk Engine & System Shield (LightGBM Dual Reg/Clf)     │
│   → พยากรณ์ความผันผวน 5 วันล่วงหน้า และสั่งลี้ภัยเข้า Safe Haven (GLD/Cash)     │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 🔹 Layer 1: On-Chain Smart Money Flow
* **โมเดล:** K-Means Clustering ร่วมกับ Random Forest Feature Weighting
* **สูตรคำนวณคะแนนรวม (Composite Score):**
  $$\text{Composite Score} = 0.537 \times (\text{Whale Acc}) + 0.219 \times (\text{Ex Outflow}) + 0.184 \times (\text{Active Addr}) + 0.059 \times (\text{SOPR})$$
* **ความหมายเชิงเศรษฐศาสตร์:**
  - วาฬสะสมเหรียญ ($53.7\%$) มีผลสูงสุดเพราะกระเป๋าขนาดใหญ่คุมสภาพคล่องในตลาด
  - การถอนออกจาก Exchange ($21.9\%$) สะท้อนว่าสถาบันกำลังย้ายเข้า Cold Storage เพื่อถือยาว

### 🔹 Layer 2: Explainable AI (TreeSHAP) & Tactical Rebalance Advisor
* **รากฐานทฤษฎี:** Shapley Value จาก Cooperative Game Theory (Lloyd Shapley, รางวัลโนเบล 2012)
  $$\phi_i(v) = \sum_{S \subseteq N \setminus \{i\}} \frac{|S|!(|N|-|S|-1)!}{|N|!} \Big( v(S \cup \{i\}) - v(S) \Big)$$
* **บทบาทในระบบ:** อธิบายว่าฟีเจอร์ใดผลักดันให้ AI ตัดสินใจ Rebalance พอร์ต เช่น:
  1. *Asset Allocation Drift* ($6.0\%$): สัดส่วนสินทรัพย์เบี่ยงเบนเกินเกณฑ์
  2. *GLD Trailing Return* ($-2.6\%$): แนวโน้มราคาทองคำ
  3. *CPER Trailing Return* ($-2.3\%$): ดัชนีทองแดงสะท้อนการชะลอตัวของอุตสาหกรรม

### 🔹 Layer 3: Market Regime Detection (GMM)
* **โมเดล:** Gaussian Mixture Models (GMM) ด้วยอัลกอริทึม Expectation-Maximization (EM)
  $$p(\mathbf{x}) = \sum_{k=1}^{K} \pi_k \mathcal{N}(\mathbf{x} | \boldsymbol{\mu}_k, \boldsymbol{\Sigma}_k)$$
* **การคัดเลือกจำนวนกลุ่ม ($K=4$):** พิสูจน์ด้วยค่า **Bayesian Information Criterion (BIC)** ที่จุดต่ำสุด ($K=4$ ให้ค่า $\text{BIC} = -1,842.3$ เหนือกว่า $K=3$ และ $K=5$)
* **สถิติ 350 สัปดาห์ (2020 – 2026):**
  - 🟢 **Bull Market:** $45$ สัปดาห์ ($12.9\%$) $\rightarrow$ Alpha Overweight (Crypto + High-Beta Equities)
  - 🟣 **Sideways:** $69$ สัปดาห์ ($19.7\%$) $\rightarrow$ Mean-Reversion Dynamic Threshold Rebalance
  - 🔴 **Bear Market:** $209$ สัปดาห์ ($59.7\%$) $\rightarrow$ Capital Preservation (ถือเงินสด $85\%+$)
  - 💥 **Crisis Shock:** $27$ สัปดาห์ ($7.7\%$) $\rightarrow$ Emergency Safe Haven (ทองคำ GLD $40\%+$ และ Cash)

### 🔹 Layer 4: Forward Risk Prediction (LightGBM Dual Engine)
* **Model A (GBDT Regressor):** ทำนายค่าความผันผวนล่วงหน้า 5 วัน ($\hat{\sigma}_{t+1:t+5}$)
* **Model B (GBDT Classifier):** ทำนายโอกาสการพลิกผันเข้าสู่วิกฤต ($P(\text{Crisis})_{t+1:t+5}$)
* **กลไกตัดความปลอดภัย (Circuit Breaker):**
  $$\text{IF } \big(\hat{\sigma}_{t+1:t+5} > 33.6\%\big) \text{ OR } \big(P(\text{Crisis}) > 20\%\big) \implies \text{Trigger System Shield (GLD 40\% + Cash 60\%)}$$

---

## 🤖 3. โมเดล Reinforcement Learning Rebalancer (RL-Agent)

### กรอบแนวคิด Markov Decision Process (MDP): $\langle \mathcal{S}, \mathcal{A}, \mathcal{P}, \mathcal{R}, \gamma \rangle$
1. **State Space ($\mathcal{S}_t \in \mathbb{R}^{N+4}$):**
   - สัดส่วนสินทรัพย์ปัจจุบัน ($w_{i,t}$)
   - สัญญาณ Smart Money Score ($s_t$)
   - ความน่าจะเป็นของระบอบตลาด 4 สถานะ ($p_{\text{bull}}, p_{\text{side}}, p_{\text{bear}}, p_{\text{crisis}}$)
   - ความผันผวนคาดการณ์ ($\hat{\sigma}_{t+5}$)
2. **Action Space ($\mathcal{A}_t \in \Delta^N$):** เวกเตอร์การกระจายน้ำหนักใหม่บน Simplex ($\sum w_i = 1, w_i \ge 0$)
3. **Reward Function ($\mathcal{R}_t$):**
   $$\mathcal{R}_t = r_t - \lambda \sigma_t^2 - \kappa \sum_{i=1}^N |w_{i,t} - w_{i,t-1}| - \delta \cdot \mathbb{I}_{(\text{Drawdown} > 15\%)}$$
   - $r_t$: ผลตอบแทนของพอร์ต
   - $\lambda \sigma_t^2$: การลงโทษความผันผวน (Risk Penalty)
   - $\kappa \sum |\Delta w|$: การลงโทษต้นทุนค่าธรรมเนียมเทรด (Transaction Friction Penalty)
   - ป้องกันไม่ให้ AI ปรับพอร์ตบ่อยเกินความจำเป็น (Over-trading)

---

## 🔬 4. บทพิสูจน์สมมติฐานทางงานวิจัย (Research Proofs: Q1 – Q3)

### 📌 Q1: Statistical Significance (ผลลัพธ์เกิดจากฝีมือโมเดลจริง ไม่ใช่โชคช่วย)
* **วิธีการทดสอบ:** Block Bootstrap Resampling $10,000$ รอบ (รักษาสหสัมพันธ์เชิงเวลา)
* **ผลลัพธ์:**
  - $p\text{-value} < 0.001$ เมื่อเทียบกับ Buy-and-Hold
  - ช่วงความเชื่อมั่น $95\%$ ของ Sharpe Ratio: $[1.62, 2.06]$
  - ปฏิเสธสมมติฐานหลัก ($H_0$) ว่าผลตอบแทนเกิดจากความบังเอิญ

### 📌 Q2: Feature Ablation Study (พิสูจน์ความคุ้มค่าของฟีเจอร์)
* **ถอด Layer 1 (On-Chain Smart Money ออก):** Sharpe Ratio ตกฮวบจาก $1.84 \rightarrow 1.38$ (หายไป $-25\%$) ยืนยันว่าสัญญาณวาฬและบล็อกเชนสร้าง Alpha เหนือตลาดหุ้นปกติ
* **ถอด Layer 3 (Macro Regime ออก):** Maximum Drawdown พุ่งทะลุจาก $-18.2\% \rightarrow -34.6\%$ ยืนยันว่าการคัดกรองระบอบตลาดช่วยป้องกันวิกฤตได้จริง

### 📌 Q3: Transaction Cost & Friction Tolerance
* **Institutional Assumption:** ค่าธรรมเนียมเทรดจริง $5 – 10$ bps ($0.05\% – 0.10\%$) ต่อครั้ง
* **Break-Even Friction Limit:** ระบบทนต่อต้นทุนธุรกรรมได้สูงสุดถึง **$68$ bps** ($0.68\%$) ก่อนที่ Sharpe จะลดลงเท่ากับกลยุทธ์มาตรฐาน

---

## 🏦 5. การเชื่อมต่อ Broker จริง (Alpaca Paper Trading Integration)
* **API Version:** Alpaca REST API v2 (`alpaca-py` SDK)
* **โหมดการทำงาน:** Paper Trading Environment (เงินจำลอง $\$100,000$ เสมือนเทรดในตลาดจริง)
* **ระบบความปลอดภัย (Safety Execution Guards):**
  - ตรวจสอบ `buying_power` และยอดเงินสดคงเหลือก่อนส่งคำสั่งเสมอ
  - ระบบ **Friction Estimator**: คำนวณค่าคอมมิชชันและ Slippage ก่อนกดยืนยันออเดอร์
  - **Execution Receipt**: บันทึกหลักฐาน JSON สำหรับตรวจสอบย้อนกลับ (Auditability)

---

## 🎯 6. รวมหมัดเด็ดตอบคำถามกรรมการ (Defense Kill-Shots Q&A)

### Q1: "ทำไมถึงใช้ Unsupervised Learning (GMM) แบ่งสภาวะตลาด ทำไมไม่ใช้ Supervised หรือตั้งเกณฑ์ง่ายๆ เช่น ตก 20% ให้เป็นตลาดหมี?"
> **คำตอบมัดใจ:** *"การใช้เกณฑ์คงที่ (Heuristic Rule) เช่น ตก 20% เป็นสัญญาณล้าหลัง (Lagging Indicator) เมื่อตกถึง 20% พอร์ตก็เสียหายไปแล้วครับ ส่วน Supervised Learning จำเป็นต้องมี Ground Truth Label ซึ่งในโลกการเงินไม่มีใครบอกได้ชัดเจนว่าวันไหนเป็นวันเปลี่ยนผ่านระบอบตลาดอย่างแท้จริง การใช้ **Unsupervised GMM ร่วมกับ EM Algorithm** ช่วยให้โมเดลค้นหารูปแบบการกระจายตัวร่วม (Joint Distribution) ของความผันผวน ปริมาณการซื้อขาย และ On-Chain Metric ได้อย่างเป็นกลางทางคณิตศาสตร์ และปรับตัวเข้ากับโครงสร้างตลาดใหม่ๆ (Non-stationary Market) ได้อย่างยืดหยุ่นครับ"*

### Q2: "ระบบแก้ปัญหาเรื่องปฏิทินเทรด (Calendar Harmonization) ระหว่าง Crypto (24/7) กับ ตลาดหุ้น (5 วันทำการ) อย่างไร?"
> **คำตอบมัดใจ:** *"เราใช้กลยุทธ์ **Forward-Fill (Last Known Value)** บนปฏิทินมาตรฐานสถาบัน 5 วันทำการ (252 วันเทรด/ปี) ครับ สำหรับวันหยุดเสาร์-อาทิตย์ของตลาดหุ้น ข้อมูลคริปโตจะถูกประมวลผลสะสมเป็น Weekly Delta และเชื่อมโยงด้วย On-Chain Aggregation เพื่อไม่ให้เกิด Data Leakage และไม่มีการสังเคราะห์ราคาปลอมขึ้นมาครับ"*

### Q3: "TreeSHAP มีประโยชน์จริงอย่างไรในเชิงการเงิน นอกจากทำให้ดูไฮเทค?"
> **คำตอบมัดใจ:** *"ในระดับสถาบันการเงิน กฎหมายและข้อบังคับ (เช่น SEC, Basel III/IV) ไม่อนุญาตให้ใช้ AI แบบ Black-Box สั่งย้ายเงินหลายล้านบาทโดยอธิบายไม่ได้ครับ **TreeSHAP** มีคุณสมบัติเด่นคือ **Efficiency & Additivity** ซึ่งรับประกันว่าผลรวมอิทธิพลของทุกฟีเจอร์จะเท่ากับค่าทำนายส่วนต่างจริงตามทฤษฎีเกม ทำให้ Portfolio Manager ทราบได้ชัดเจนว่าทำไมระบบถึงสั่งลด BTC แล้วไปถือทองคำ สามารถส่ง Audit Trail ตรวจสอบย้อนกลับได้ $100\%$ ครับ"*

### Q4: "ทำไมกราฟ Macro Regime State Timeline ต้องทำเป็นคลื่นโค้งแนวนอน (Wide Curve) เลื่อนซ้ายขวาได้?"
> **คำตอบมัดใจ:** *"เนื่องจากประวัติศาสตร์มีถึง 350 สัปดาห์ (6 ปีเต็ม) หากบีบอัดลงในหน้าจอเดียว แต่ละสัปดาห์จะมีพื้นที่เพียง 2 พิกเซล ทำให้การเปลี่ยนผ่านระบอบตลาดดูชันเป็นหน้าผาดิ่ง (Too steep) เราจึงขยาย Canvas เป็น **5,800 พิกเซล (~16.5 พิกเซล/สัปดาห์)** พร้อมใช้ **Monotone Cubic Spline (Tension 0.35)** ซึ่งสะท้อนการเปลี่ยนผ่านสภาวะตลาดตามธรรมชาติอย่างนุ่มนวล ไม่ Overshoot และเปิดมาจะเลื่อนมาที่สัปดาห์ล่าสุดปี 2025–2026 ให้ทันทีเพื่อวิเคราะห์สถานการณ์ปัจจุบันครับ"*

---

## 🗺️ 7. แผนที่การนำเสนอเดโมบนแดชบอร์ด 7 แท็บ (1-Minute Tour)

1. **Tab 1: Executive Dashboard (`#page-dashboard`):** โชว์ภาพรวม Net Equity `$99,979.96`, Cash Buffer `85.2%`, สัญญาณ Smart Money `-0.11`, และ AI Verdict
2. **Tab 2: On-Chain Smart Money (`#page-smartmoney`):** อธิบาย Composite Score และแนวโน้มวาฬย้อนหลัง 30 วัน
3. **Tab 3: Forward Risk ML & Macro Timeline (`#page-insights`):** เลื่อนไทม์ไลน์ 350 สัปดาห์แนวนอน (5,800px) โชว์การทำนายความผันผวน Model A/B และ SHAP Feed
4. **Tab 4: AI Rebalance Advisor (`#page-recommend`):** สาธิตการกด `Apply AI Target` และจำลองสภาวะวิกฤตด้วย `What-If Stress Simulator`
5. **Tab 5: Custom Allocation Control (`#page-allocation`):** เลื่อนแถบสินทรัพย์ 9 ตัวเพื่อดูผลกระทบต่อ Sharpe และความเสี่ยงพอร์ต
6. **Tab 6: Strategy Backtesting (`#page-backtest`):** ชี้ตารางผลทดสอบย้อนหลัง 6 ปี ชนะตลาดหุ้นและ Buy&Hold ทุกมิติ (Sharpe $1.84$ vs $0.92$, MDD $-18.2\%$ vs $-58.4\%$)
7. **Tab 7: Tail-Risk Analytics (`#page-risk`):** โชว์เมทริกซ์สหสัมพันธ์ 9x9 (`Cross-Asset Correlation Heatmap`) ตามแต่ละระบอบตลาด และค่า VaR/CVaR

---

## 🧭 8. สรุป User Journey Map, กิจกรรม (Activities) และจุดสัมผัส (Touchpoints)

*โครงสร้างการออกแบบประสบการณ์ผู้ใช้ (UX Architecture) แบบ **1 Unified End-to-End User Journey Map** ครอบคลุมวงจรการใช้งาน 5 ขั้นตอน:*

* **จำนวน User Journey Map ทั้งหมด:** **1 แผนที่แบบบูรณาการ (Unified Journey Map)**
* **จำนวนกิจกรรมทั้งหมด (Activities):** **10 กิจกรรมหลัก**
* **จำนวนจุดสัมผัสทั้งหมด (Touchpoints):** **12 จุดสัมผัสบนระบบจริง**

### 📋 ตารางแจกแจงรายละเอียด 5 ขั้นตอน (Stages)

| ขั้นตอน (Stages) | รายละเอียดกิจกรรมของผู้ใช้ (10 Activities) | จุดสัมผัสบนหน้าจอระบบ (12 Touchpoints) |
| :--- | :--- | :--- |
| **Stage 1: Portfolio Setup & Onboarding**<br>*(การตั้งค่าและเชื่อมต่อพอร์ต)* | **Activity 1:** เชื่อมต่อพอร์ตลงทุนจริง/จำลองผ่าน API Key เพื่อดึงข้อมูลยอดเงินสดและสินทรัพย์คงเหลือ<br>**Activity 2:** กำหนดสัดส่วนสินทรัพย์เป้าหมาย (Allocation Targets) ตามระดับความเสี่ยงที่ยอมรับได้ | **Touchpoint 1:** `Broker Connection Modal` (กล่องป้อน API Key / Secret และสวิตช์ Paper Trading)<br>**Touchpoint 2:** `Strategic Allocation Sliders` (แถบเลื่อนปรับน้ำหนักสินทรัพย์ 9 ตัวพร้อมผลรวม 100%) |
| **Stage 2: Market & On-Chain Surveillance**<br>*(การเฝ้าระวังตลาดและพฤติกรรมเจ้ามือ)* | **Activity 3:** ตรวจเช็คภาพรวมความมั่งคั่ง ผลตอบแทน และสภาวะตลาดประจำวัน (Market Regime)<br>**Activity 4:** มอนิเตอร์พฤติกรรมการเคลื่อนย้ายเหรียญของวาฬและอัตรากำไรขาดทุนบนบล็อกเชน | **Touchpoint 3:** `Executive KPI Cards & Net Worth Banner` (การ์ดสรุปมูลค่าพอร์ต `$99,979.96`, Cash `85.2%`, Regime Pill)<br>**Touchpoint 4:** `Smart Money Sentiment Gauge & Whale Netflow Card` (มาตรวัดคะแนนสะสม `[-1.0, +1.0]` และเส้นแนวโน้ม 30 วัน) |
| **Stage 3: AI Decision & XAI Audit**<br>*(การรับสัญญาณและตรวจสอบความโปร่งใส)* | **Activity 5:** อ่านสัญญาณและมติคำแนะนำการปรับพอร์ตอัตโนมัติจากโมเดล AI<br>**Activity 6:** ตรวจสอบความสมเหตุสมผลเชิงคณิตศาสตร์และปัจจัยขับเคลื่อนหลักผ่าน TreeSHAP | **Touchpoint 5:** `Live AI Rebalance Signal Banner` (แถบแจ้งสถานะ REBALANCE / HOLD พร้อมระดับความเร่งด่วน)<br>**Touchpoint 6:** `TreeSHAP Top Drivers Card` (การ์ดแจกแจงอิทธิพลของตัวแปร $\phi_i$ สรุปเป็นภาษาธรรมชาติ) |
| **Stage 4: Stress Testing & Risk Control**<br>*(การจำลองวิกฤตและควบคุมความเสี่ยง)* | **Activity 7:** ทดสอบความทนทานของพอร์ตด้วยการจำลองช็อกตลาดในอดีต (เช่น COVID-19, FTX Collapse)<br>**Activity 8:** วิเคราะห์ตัวเลขความเสี่ยงเชิงลึก (VaR 95%, CVaR) และสหสัมพันธ์ระหว่างสินทรัพย์ | **Touchpoint 7:** `Interactive Stress Testing Simulator` (แถบเลื่อนจำลอง Market Shock $-30\%$ ถึง $+30\%$ พร้อมกราฟเปรียบเทียบพอร์ต)<br>**Touchpoint 8:** `Risk Vitals Strip & Cross-Asset Heatmap` (ตารางค่าความเสี่ยงเชิงสถิติและเมทริกซ์ Correlation) |
| **Stage 5: Execution & Compliance Reporting**<br>*(การส่งคำสั่งปรับพอร์ตและออกเอกสาร)* | **Activity 9:** กดตรวจสอบรายการและยืนยันส่งคำสั่งเทรดแบบ One-Click ผ่าน Smart Order Routing<br>**Activity 10:** บันทึกประวัติและดาวน์โหลดใบเสร็จรับรองธุรกรรมไปใช้ตรวจสอบย้อนหลัง (Audit Trail) | **Touchpoint 9:** `Order Review & Preview Trades Modal` (ตารางสรุปรายการซื้อ/ขาย หักลบค่าคอมมิชชันและ Slippage)<br>**Touchpoint 10:** `Execution Progress & Toast Notification` (แถบสถานะการส่งคำสั่งเทรดเข้า Alpaca API)<br>**Touchpoint 11:** `Historical Rebalance Activity Stream` (ตารางบันทึกประวัติการปรับพอร์ตย้อนหลัง 403 รายการ)<br>**Touchpoint 12:** `Certified JSON Execution Receipt Generator` (ปุ่มดาวน์โหลดใบรับรองธุรกรรมดิจิทัล) |

