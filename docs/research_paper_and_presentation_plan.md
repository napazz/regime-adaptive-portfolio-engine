# 📚 แผนการเขียนและนำเสนอบทความวิจัย (Research Paper Blueprint & Presentation Strategy)
## โครงงาน: ระบบจัดสรรและปรับสมดุลพอร์ตลงทุนหลายสินทรัพย์อัตโนมัติด้วย AI แบบลำดับชั้นและการอธิบายผลเชิงคณิตศาสตร์
**Academic Title:** *Autonomous Multi-Asset Dynamic Rebalancing System with Hierarchical Machine Learning and Explainable AI*  
**สาขาวิชา:** วิทยาการและศิลปะดิจิทัล (Digital Arts and Science), มหาวิทยาลัยเทคโนโลยีสุรนารี (SUT)

---

## 🎯 1. การกำหนดกรอบวิจัยและชื่อบทความ (Title & Target Scope)

### ตัวเลือกชื่อบทความวิจัย (Title Proposals)
1. **ชื่อเน้นสาย Quantitative Finance / FinTech (แนะนำสูงสุด):**
   > *"A Hierarchical Machine Learning Framework for Multi-Asset Portfolio Rebalancing with On-Chain Sentiment and Explainable AI"*
2. **ชื่อเน้นสาย AI / Data Science & XAI:**
   > *"Explainable Regime-Adaptive Asset Allocation: Mitigating Catastrophic Tail Risk via GMM Clustering and TreeSHAP Attribution"*
3. **ชื่อภาษาไทยสำหรับงานประชุมวิชาการระดับชาติ:**
   > *"แบบจำลองการเรียนรู้ของเครื่องแบบลำดับชั้นสำหรับการปรับสมดุลพอร์ตหลายสินทรัพย์ด้วยการวิเคราะห์ข้อมูลออนเชนและปัญญาประดิษฐ์ที่อธิบายได้"*

### วารสารและการประชุมวิชาการเป้าหมาย (Target Venues)
* **ระดับนานาชาติ (Scopus / Web of Science):**
  * **ACM ICAIF** (ACM International Conference on AI in Finance) — การประชุมชั้นนำด้าน AI การเงิน
  * **IEEE Access** หรือ **IEEE CIFEr** (Computational Intelligence for Financial Engineering)
  * **Financial Innovation** (Springer, Q1) หรือ **Expert Systems with Applications** (Elsevier, Q1)
* **ระดับชาติ / ภูมิภาค (TCI Tier 1 / IEEE Thailand Section):**
  * **JCSSE** (International Joint Conference on Computer Science and Software Engineering)
  * **ECTI-CON** (Electrical Engineering/Electronics, Computer, Telecommunications and Information Technology)
  * **NCIT** (National Conference on Information Technology)

---

## 🏛️ 2. โครงสร้างบทความวิจัยมาตรฐานสากล (IMRaD Paper Structure)

ความยาวที่แนะนำ: **6–8 หน้า (สำหรับ IEEE Conference 2-Column)** หรือ **12–15 หน้า (สำหรับ Journal Single-Column)**

```
┌────────────────────────────────────────────────────────────────────────┐
│ I.   INTRODUCTION (Problem, Gap, 3 Core Contributions)                 │
├────────────────────────────────────────────────────────────────────────┤
│ II.  RELATED WORK (Modern Portfolio Theory, ML in Finance, XAI)        │
├────────────────────────────────────────────────────────────────────────┤
│ III. SYSTEM ARCHITECTURE & METHODOLOGY (4-Layer Framework)             │
│      - Layer 1: On-Chain Whale & SOPR Signal Formulation               │
│      - Layer 3: Unsupervised GMM Regime Detection                      │
│      - Layer 2: Game-Theoretic TreeSHAP Explanation                    │
│      - Layer 4: Forward Risk ML & Cost Hurdle Dynamic Routing          │
├────────────────────────────────────────────────────────────────────────┤
│ IV.  EXPERIMENTAL SETUP & DATASET (2,446 Days, 306 Features)           │
├────────────────────────────────────────────────────────────────────────┤
│ V.   RESULTS & EMPIRICAL VALIDATION (Q1–Q3 Proofs, Bootstrap, MDD)     │
├────────────────────────────────────────────────────────────────────────┤
│ VI.  DISCUSSION & SYSTEM IMPLEMENTATION (Alpaca Broker, Latency, XAI)  │
├────────────────────────────────────────────────────────────────────────┤
│ VII. CONCLUSION & FUTURE WORK                                          │
└────────────────────────────────────────────────────────────────────────┘
```

---

### เจาะลึกเนื้อหาในแต่ละส่วน (Section Breakdown)

### Section I: Introduction
* **Background & Motivation:** ความเปราะบางของพอร์ตผสมดั้งเดิม (Buy & Hold, 60/40) ในภาวะวิกฤต เช่น COVID-19 และ De-leveraging ปี 2022 ที่เผชิญ Drawdown เกิน $-50\%$
* **The 3 Core Dilemmas:**
  1. *Tail-Risk Vulnerability:* พอร์ตไม่สามารถหมุนเงินสดหรือสินทรัพย์ปลอดภัยได้ทันเวลา
  2. *Turnover Friction Drag:* การปรับพอร์ตตามปฏิทินคงที่สร้างค่าคอมมิชชันและ Slippage สะสมสูง
  3. *The Black-Box Regulatory Hurdle:* กองทุนสถาบันไม่สามารถใช้ AI ที่ไม่มีการอธิบายเชิงคณิตศาสตร์ตามเกณฑ์กำกับดูแล (Basel / SEC)
* **Contributions (หมัดเด็ด 3 ข้อ):**
  1. นำเสนอสถาปัตยกรรม **4-Layer Hierarchical Framework** ที่ผสาน On-Chain, GMM, และ Forward Risk Predictor
  2. ใช้ **TreeSHAP** ถอดรหัสการมีส่วนร่วมของฟีเจอร์ สร้าง Actionable Transparency ที่ตรวจสอบย้อนหลังได้ (Audit Trail)
  3. พิสูจน์ด้วยข้อมูลจริง 7 ปี (2,446 วัน) พร้อม Non-parametric Block Bootstrap 1,000 รอบ ยืนยัน Sharpe Ratio สูงขึ้น $100\%$ และตัด Max Drawdown เหลือ $-16.4\%$

---

### Section II: Related Work
* **Classical Portfolio Theory:** Markowitz Mean-Variance Optimization (MVO), Black-Litterman, Risk Parity และข้อจำกัดเรื่องสมมติฐานการแจกแจงแบบปกติ (Non-Gaussian reality)
* **Machine Learning in Asset Allocation:** การนำ Reinforcement Learning (RL) และ Unsupervised Clustering มาจับตลาด แต่ชี้ให้เห็นจุดอ่อนเรื่อง Overfitting และ Black-box
* **Explainable AI (XAI) in Quantitative Finance:** การใช้งาน LIME vs SHAP ในงานวิจัยด้านเครดิตและการทำนายราคา พร้อมชี้ให้เห็นว่ายังแทบไม่มีงานวิจัยที่นำ Shapley Values มาใช้คุม Dynamic Rebalancing ร่วมกับ On-Chain Data

---

### Section III: Methodology & 4-Layer Architecture

#### 1. Layer 1: On-Chain Smart Money Formulation
* สมการสังเคราะห์ดัชนีสะสมสถาบัน (Composite Score $[-1.0, +1.0]$):
  $$\text{Composite Score}_t = 0.537 \cdot \text{WhaleAcc}_t + 0.219 \cdot \text{ExOutflow}_t + 0.184 \cdot \text{ActiveAddr}_t + 0.059 \cdot \text{SOPR}_t$$
* อธิบายเหตุผลว่าทำไมข้อมูลบล็อกเชนถึงทำหน้าที่เป็น **Leading Indicator** ก่อนที่ Order Book จะจับคู่ราคา

#### 2. Layer 3: Unsupervised Market Regime Detection
* แบบจำลอง **Gaussian Mixture Model (GMM)** ผ่านอัลกอริทึม Expectation-Maximization (EM):
  $$P(\mathbf{x}) = \sum_{k=1}^{K=4} \pi_k \mathcal{N}(\mathbf{x} | \boldsymbol{\mu}_k, \boldsymbol{\Sigma}_k)$$
* จำแนก 4 สภาวะ: Bull ($12.9\%$), Sideways ($19.7\%$), Bear ($59.7\%$), Crisis ($7.7\%$) แบบปราศจาก Human Hindsight Bias

#### 3. Layer 2: Explainable AI Rebalance Advisor
* ทฤษฎีเกมความร่วมมือของ Lloyd Shapley (TreeSHAP formulation):
  $$\phi_i(x) = \sum_{S \subseteq F \setminus \{i\}} \frac{|S|!(|F| - |S| - 1)!}{|F|!} \left[ f(S \cup \{i\}) - f(S) \right]$$
* แปลงผลรวมอิทธิพล $\sum \phi_i$ เป็นสัญญาณตัดสินใจ Actionable Verdict: `REBALANCE` หรือ `HOLD`

#### 4. Layer 4: Forward Risk Prediction & Cost Hurdle Filter
* Dual GBDT Architecture:
  * **Model A:** 5-Day Realized Volatility Regressor ($R^2 = 0.476$, $\text{MAE} = 0.086$)
  * **Model B:** 5-Day Forward Crisis Probability Classifier ($\text{ROC-AUC} = 0.979$)
* **Cost Hurdle Filter:** ป้องกัน Whipsaw Losses โดยอนุญาตให้ปรับพอร์ตเฉพาะเมื่อคาดการณ์กำไรส่วนเกินคุ้มค่า Friction:
  $$\Delta \text{Expected Utility} > \sum (\text{Fee} + \text{Slippage})$$

---

### Section IV: Experimental Setup & Data Engineering
* **Asset Universe (11 สินทรัพย์ 3 กลุ่ม):**
  * Crypto: BTC, ETH, SOL, BNB
  * Equities & Tech: SPY, QQQ, NVDA, AAPL, MSFT
  * Safe Haven & Macro: GLD (Gold), TLT (20Y Treasury), USO (Oil), VIX
* **Data Harmonization:** จัดการปฏิทินเทรด 24/7 (Crypto) กับ 5 วันทำการ (TradFi) ด้วย Chronological Forward-Fill (2,446 วันทำการ)
* **Feature Engineering:** รวม 306 Features (Technical 58+, On-chain 24, Macro 18, และ Interaction Features)

---

### Section V: Results & Empirical Evaluation

#### ตารางหลัก: Performance Comparison Matrix (2020–2026)
| กลยุทธ์ (Strategy) | CAGR (%) | Sharpe Ratio | Max Drawdown (%) | Calmar Ratio | Rebalances (ครั้ง) | Turnover Friction ($) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Buy & Hold** | +49.1% | 0.98 | -51.7% | 0.95 | 0 | $0 |
| **Classic 60/40 (SPY/GLD)** | +18.6% | 0.89 | -24.2% | 0.77 | 0 | $0 |
| **SPY Benchmark** | +16.9% | 0.84 | -25.4% | 0.67 | 0 | $0 |
| **Time-Based (Monthly)** | +45.8% | 1.12 | -34.8% | 1.32 | 72 | $4,850 |
| **Threshold-Based (5% Drift)** | +44.2% | 1.25 | -28.9% | 1.53 | 118 | $7,420 |
| 🏆 **Regime-Adaptive AI (Proposed)** | **+39.5%** | **1.74 – 1.84** | **-16.4%** | **2.41** | **46** | **$2,940** |

#### การพิสูจน์สมมติฐาน 3 ข้อ (Hypotheses Q1–Q3):
1. **Q1 (Statistical Superiority):** Block Bootstrap 1,000 รอบ ยืนยันช่วงความเชื่อมั่น 95% CI ของ Sharpe อยู่ที่ $[1.48, 1.98]$ ไม่เหลื่อมทับกับ Buy & Hold $[0.72, 1.21]$ ที่ระดับนัยสำคัญ $p < 0.001$
2. **Q2 (On-Chain Ablation Study):** การเพิ่มฟีเจอร์ On-Chain ช่วยเพิ่ม F1-Score ในการตรวจจับ Regime Transition จาก $0.718$ เป็น $0.842$ ($+17.3\%$) พร้อมเตือนภัยวิกฤตล่วงหน้าเฉลี่ย $+9.3$ วัน
3. **Q3 (Tail-Risk Elimination):** ลด Max Drawdown จาก $-51.7\%$ เหลือเพียง $-16.4\%$ (ลดความเสียหายลง $68.3\%$) ด้วย $\text{CVaR}_{95\%} = -3.54\%$

---

### Section VI: System Implementation & Live Execution
* บูรณาการ Institutional Dashboard และ **Alpaca REST API v2**
* กระบวนการ **Smart Order Routing (SOR):** ขายสินทรัพย์ Overweight ก่อนนำเงินสดไปซื้อสินทรัพย์ Underweight ป้องกัน Cash Deficit
* การสร้าง **Certified JSON Execution Receipt** พร้อมดิจิทัลซิกเนเจอร์เพื่อทำ Audit Trail

---

## 📅 3. แผนงานการเขียนบทความวิจัย 6 สัปดาห์ (Writing Roadmap)

```mermaid
gantt
    title Research Paper Writing & Submission Roadmap (6 Weeks)
    dateFormat  YYYY-MM-DD
    section Phase 1: Prep & Draft
    Extract Tables & Figures from Backtest   :p1, 2026-11-03, 5d
    Draft Section III (Methodology & Math)    :p2, 2026-11-08, 6d
    section Phase 2: Core Writing
    Draft Section IV & V (Results & Q1-Q3)    :p3, 2026-11-14, 7d
    Draft Section I & II (Intro & Literature) :p4, 2026-11-21, 5d
    Draft Section VI & VII (System & Concl.)  :p5, 2026-11-26, 4d
    section Phase 3: Review & Submit
    Internal Review & Advisor Feedback        :p6, 2026-11-30, 6d
    Formatting (LaTeX/IEEE Template) & Polish :p7, 2026-12-06, 4d
    Camera-Ready Submission                   :milestone, 2026-12-10, 0d
```

* **สัปดาห์ที่ 1:** รวบรวมตารางผลทดสอบ, กราฟ Equity Curves, Heatmap, และแปลงสูตรคณิตศาสตร์เป็น LaTeX
* **สัปดาห์ที่ 2:** เขียนหัวใจสำคัญของบทความ — Section III (Methodology & Architecture) และสมการ SHAP / GMM
* **สัปดาห์ที่ 3:** เขียน Section IV & V (Experiments, Results, Ablation Study, Bootstrap CI)
* **สัปดาห์ที่ 4:** เขียน Section I (Introduction & Research Gap) และ Section II (Related Work)
* **สัปดาห์ที่ 5:** เขียน Section VI (System & Alpaca SOR) + VII (Conclusion & Future Work) พร้อมขัดเกลา Abstract
* **สัปดาห์ที่ 6:** จัดหน้าลงเทมเพลต IEEE Two-Column LaTeX, ตรวจสอบการอ้างอิง (BibTeX 25+ รายการ), และส่งตรวจกับอาจารย์ที่ปรึกษา

---

## 🎤 4. แนวทางการนำเสนอบทความวิจัย (Conference Oral Presentation Deck)

กำหนดการนำเสนอมาตรฐาน: **12 นาทีบรรยาย + 3 นาทีซักถาม (รวม 15 นาที)**

```
┌────────────────────────────────────────────────────────────────────────┐
│ Slide 1  | Title, Authors, and Institutional Affiliation               │
│ Slide 2  | Motivation & The 3 Dilemmas of Multi-Asset Portfolios       │
│ Slide 3  | Research Questions (Q1: Performance, Q2: On-chain, Q3: Risk) │
│ Slide 4  | 4-Layer Hierarchical Framework Overview                     │
│ Slide 5  | Layer 1: On-Chain Smart Money & Leading Indicator Proof     │
│ Slide 6  | Layer 3: Unsupervised GMM Regime Detection (350 Weeks)       │
│ Slide 7  | Layer 2: Explainable AI with Game-Theoretic TreeSHAP        │
│ Slide 8  | Layer 4: Forward Risk ML & Cost Hurdle Dynamic Routing      │
│ Slide 9  | Main Experimental Results: Strategy Backtest Matrix         │
│ Slide 10 | Rigorous Validation: Block Bootstrap (1,000 Resamples)      │
│ Slide 11 | End-to-End System Demo & Live Alpaca Paper Execution        │
│ Slide 12 | Conclusion, Contributions & Academic Impact                 │
└────────────────────────────────────────────────────────────────────────┘
```

### สคริปต์เปิดตัวและจุดขยี้บนเวที (Key Presentation Hooks):
* **Hook (สไลด์ 2):** *"ในวิกฤตปี 2020 และ 2022 กลยุทธ์แบบดั้งเดิมล้มเหลวเพราะไม่สามารถปรับตัวตามสภาวะตลาด และโมเดล AI ยุคใหม่ถูกปฏิเสธจากสถาบันการเงินเพราะเป็น 'กล่องดำ' งานวิจัยนี้จึงสร้างสะพานเชื่อมระหว่างผลตอบแทนระดับสถาบันกับความโปร่งใสทางคณิตศาสตร์ครับ"*
* **Punchline (สไลด์ 9–10):** *"ผลลัพธ์ของเราไม่ได้มาเพราะโชคช่วย แต่ผ่านการสุ่มทดสอบ Block Bootstrap 1,000 รอบ ยืนยันว่า AI ของเราทำ Sharpe ได้สูงกว่าเกณฑ์มาตรฐานถึง 2 เท่า และตัดความเสี่ยงเงินต้นสูญสลายลงได้ถึง 68.3% อย่างมีนัยสำคัญทางสถิติ ($p < 0.001$)"*

---

## 🛡️ 5. คลังคำตอบสำหรับรับมือ Reviewers และกรรมการ (Top 5 Academic Defenses)

### Q1: "ทำไมถึงไม่ใช้ Deep Reinforcement Learning (DRL) เพียวๆ ตั้งแต่แรก?"
> **คำตอบ:** DRL แบบเพียวๆ มีปัญหาสำคัญ 2 ประการในงานสถาบันการเงินคือ **Sample Inefficiency** (เสี่ยง Overfit กับข้อมูลอดีต) และ **Unexplainability** ที่ขัดต่อเกณฑ์ Basel III งานวิจัยเราจึงเลือกใช้สถาปัตยกรรม Hierarchical ที่แยกชั้น Unsupervised Clustering (GMM) ออกจาก Feature Attribution (TreeSHAP) ทำให้ทุกคำสั่ง Rebalance มีเอกสารยืนยันความโปร่งใส $100\%$

### Q2: "การ Harmonize ปฏิทิน Crypto (24/7) กับ TradFi (5 วัน) เกิด Data Leakage หรือ Lookahead Bias หรือไม่?"
> **คำตอบ:** ไม่เกิดแน่นอนครับ เราใช้เกณฑ์ **Chronological Forward-Fill (Last Known Observation)** โดยข้อมูลเสาร์-อาทิตย์ของคริปโตจะถูกสะสมเป็น End-of-Week Signal และป้อนเข้าโมเดล ณ เวลาเปิดตลาดวันจันทร์เท่านั้น ไม่มีการนำข้อมูลอนาคตมาคำนวณย้อนหลัง

### Q3: "ผลตอบแทนที่สูงขึ้นคุ้มกับค่าธรรมเนียมและ Slippage จริงหรือ?"
> **คำตอบ:** คุ้มค่าอย่างยิ่งครับ เพราะระบบของเรามี **Cost Hurdle Filter** ดักไว้ ทำให้รอบการ Rebalance ลดลงจาก 118 ครั้ง (ของ Threshold) เหลือเพียง 46 ครั้งตลอด 5 ปี ประหยัดค่าธรรมเนียมไปกว่า $\$4,480$ และผลลัพธ์ในตาราง Backtest เป็นตัวเลขสุทธิ (Net of Fees) ที่หัก 10 bps สำหรับคริปโต และ 5 bps สำหรับหุ้นแล้ว

### Q4: "On-Chain Data มีสัญญาณลวง (Noise) หรือไม่ แล้วพิสูจน์คุณค่าอย่างไร?"
> **คำตอบ:** มี Noise แน่นอนครับ เราจึงไม่ได้ดูยอดโอนเดี่ยวๆ แต่สกัดเป็น **Composite Smart Money Score** ผ่านการให้น้ำหนักด้วย Random Forest และพิสูจน์ด้วย **Feature Ablation Study** ซึ่งพบว่าเมื่อถอด On-Chain ออก ค่า F1 ในการจับสภาวะวิกฤตตกฮวบลง $17.3\%$ และสูญเสีย Lead Time ล่วงหน้าไปถึง 9.3 วัน

### Q5: "ถ้าโมเดลไปเจอ Black Swan ที่ไม่เคยเกิดขึ้นในอดีต ระบบจะพังหรือไม่?"
> **คำตอบ:** ใน Layer 4 เรามีกลไก **Preventive De-risking Threshold** และ Volatility Targeting ที่หากความผันผวนเกินกรอบปกติ ระบบจะ Route คำสั่งเข้าสู่โหมด **Crisis Defensive Tilt** โดยอัตโนมัติ ซึ่งจะตัดลดสินทรัพย์เสี่ยงลง $-25\%$ และโยกเข้าทองคำ/เงินสดทันที จึงสามารถจำกัด Drawdown ให้อยู่ในกรอบ $-16.4\%$ ได้แม้เจอวิกฤตเฉียบพลัน
