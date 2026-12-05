# 15-Minute Presentation Script & Defense Playbook
**Format:** 15 Minutes Presentation + Q&A Defense  
**Speakers:**
- **Speaker 1 (Web Dev / Full-Stack):** System Architecture, UI/UX Engineering, Broker Execution Gateway, Stress Simulator.
- **Speaker 2 (You — Data Analysis / Machine Learning):** Quantitative Modeling, On-Chain Analytics, GMM Regimes, TreeSHAP, Forward Predictive ML, Backtest Validation.

---

### Timeline Overview (15:00 Total)
```
00:00 - 02:00 (2 min) | Part 1: Introduction & Problem Statement [Speaker 1]
02:00 - 04:30 (2.5 min) | Part 2: Data Engineering & On-Chain Layer 1 [Speaker 2 - You]
04:30 - 07:30 (3 min) | Part 3: Regime Detection (GMM) & Explainable AI (SHAP) [Speaker 2 - You]
07:30 - 09:30 (2 min) | Part 4: Forward Risk Prediction (Model A & B) [Speaker 2 - You]
09:30 - 11:30 (2 min) | Part 5: Web Architecture, UX & Live Alpaca Execution [Speaker 1]
11:30 - 13:30 (2 min) | Part 6: Live Interactive Demonstration & Stress Testing [Speaker 1 + 2]
13:30 - 15:00 (1.5 min) | Part 7: Backtest Validation (Q1-Q3) & Conclusion [Speaker 2 - You]
```

---

### Minute-by-Minute Script

#### Part 1: Introduction & Problem Statement (00:00 – 02:00) | Speaker 1 (Web Dev)
* **[00:00 – 00:45] Greeting & Hook:**
  > "กราบเรียนท่านอาจารย์และคณะกรรมการทุกท่านครับ พวกเราขอนำเสนอโครงงาน **Smart Portfolio Rebalancer: ระบบจัดสรรและปรับสมดุลพอร์ตลงทุนหลายสินทรัพย์อัตโนมัติด้วย AI แบบลำดับชั้นและการอธิบายผลเชิงคณิตศาสตร์** ครับ"  
  > *"ในโลกการลงทุนยุคปัจจุบัน การจัดพอร์ตแบบดั้งเดิม เช่น Buy-and-Hold หรือ Classic 60/40 กำลังเผชิญกับ 3 ปัญหาสำคัญที่สร้างความเสียหายให้นักลงทุนครับ:*  
  > *1. **Catastrophic Tail Risk:** เวลามีวิกฤต เช่น COVID-19 หรือวิกฤตเงินเฟ้อปี 2022 พอร์ตแบบเดิมเกิด Drawdown หนักกว่า -50%*  
  > *2. **Fee Friction Drag:** การ Rebalance แบบตั้งเวลาประจำสัปดาห์หรือประจำเดือน ก่อให้เกิดต้นทุนค่าคอมมิชชันและ Slippage สะสมสูงเกินจำเป็น*  
  > *3. **Black-Box Dilemma:** โมเดล Deep Learning ทั่วไปไม่สามารถอธิบายเหตุผลทางคณิตศาสตร์ได้ ทำให้กองทุนสถาบันไม่กล้าใช้งานจริง"*

* **[00:45 – 02:00] High-Level Solution & System Flow:**
  > *"กลุ่มของเราจึงได้พัฒนาระบบนิเวศการลงทุนที่แก้ปัญหาทั้ง 3 ข้อแบบบูรณาการ โดยแบ่งเป็น 2 บทบาทหลัก:*  
  > *- ฝั่ง Web Development & System Engineering ที่ผมรับผิดชอบ คือการสร้าง Institutional Dashboard และเชื่อมต่อระบบเทรดอัตโนมัติ Alpaca API*  
  > *- ฝั่ง Data Analysis & Machine Learning ที่เพื่อนร่วมทีมผมดูแล คือการสร้าง Hierarchical AI 4 เลเยอร์เพื่อควบคุมความเสี่ยงและทำนายตลาดล่วงหน้า*  
  > *ลำดับต่อไป ขอส่งต่อให้ฝ่าย Data Analysis อธิบายสถาปัตยกรรมโมเดลและผลการวิเคราะห์ข้อมูลครับ"*

---

#### Part 2: Data Engineering & Layer 1 On-Chain Analytics (02:00 – 04:30) | Speaker 2 (You)
* **[02:00 – 03:15] Data Pipeline & Assets:**
  > *"ขอบคุณครับ ในส่วนของการวิเคราะห์ข้อมูล เราได้ออกแบบการดึงข้อมูลแบบ Multi-Asset ครอบคลุมทั้ง TradFi และ Digital Assets รวม 11 สินทรัพย์หลัก (BTC, ETH, SOL, SPY, QQQ, NVDA, GLD, TLT, USO, VIX) ย้อนหลัง 6 ปี (2020–2026)*  
  > *จุดเด่นประการแรกใน **Layer 1: On-Chain Smart Money Foundation** คือการแก้ปัญหา Lagging Data ของราคาในตลาดทั่วไป ด้วยการดึงข้อมูลบนบล็อกเชนของ Bitcoin แบบเรียลไทม์ เช่น Spent Output Profit Ratio (SOPR), Exchange Netflows และพฤติกรรมกระเป๋าเงินเจ้ามือ (Whale Wallets ถือครองเกิน 100 BTC)*  
  > *เรานำ K-Means Clustering มาจัดกลุ่มพฤติกรรมเม็ดเงินสถาบัน และคำนวณออกมาเป็น **Composite Smart Money Score** ในช่วง $[-1.0, +1.0]$ พร้อม 5-day Velocity"*

* **[03:15 – 04:30] Financial Logic & Why On-Chain:**
  > *"เหตุผลทางสถิติคือ เมื่อเจ้ามือโอนเหรียญเข้า Exchange ในปริมาณสูง หรือ SOPR เริ่มสะท้อนการ Capitulation ของรายย่อย ข้อมูล On-Chain จะส่งสัญญาณเตือนล่วงหน้าก่อนที่แท่งเทียนราคาจะตอบสนองในตลาด ซึ่งเราได้พิสูจน์ด้วย Feature Ablation Study ว่าสัญญาณนี้เพิ่มความแม่นยำในการจับจุดกลับตัวได้ถึง 17.3% ครับ"*

---

#### Part 3: Layer 3 Regime Detection & Layer 2 Explainable AI (04:30 – 07:30) | Speaker 2 (You)
* **[04:30 – 06:00] Unsupervised Market Regimes (GMM/HMM):**
  > *"ต่อมาใน **Layer 3: Market Regime Detection** ความท้าทายในทางวิชาการคือ 'ตลาดไม่มี Label ที่แท้จริง' การที่มนุษย์ไปกำหนดเองว่าตก 20% คือ Bear Market จะทำให้เกิด Hindsight Bias*  
  > *เราจึงใช้โมเดล **Gaussian Mixture Models (GMM)** ผ่าน Expectation-Maximization อัลกอริทึม เทรนบนข้อมูล 350 สัปดาห์ เพื่อค้นหา Latent Clusters ทางสถิติของตลาด 4 สภาวะ ได้แก่ Bull, Bear, Sideways, และ Crisis*  
  > *ข้อดีคือ GMM จะให้ค่าความน่าจะเป็นแบบ Continuous Probability Distribution เช่น ตอนนี้ Bull 65%, Sideways 25%, Crisis 10% ทำให้การบริหารความเสี่ยงเป็นไปอย่างนุ่มนวล ไม่เกิดการกระชากของพอร์ต"*

* **[06:00 – 07:30] Explainable AI (TreeSHAP) & Rebalance Advisor:**
  > *"ใน **Layer 2: AI Rebalance Advisor** เราปลดล็อกปัญหา Black-Box ด้วยทฤษฎีเกม **TreeSHAP (Shapley Additive Explanations)** ตามสมการ:*  
  > $$\sum_{i=1}^{M} \phi_i(x) = f(x) - E[f(X)]$$  
  > *ทุกครั้งที่ AI แนะนำให้ Rebalance ระบบจะคำนวณ Marginal Contribution ($\phi_i$) ของแต่ละปัจจัยออกมาเป็นค่าน้ำหนักที่โปร่งใส ตรวจสอบย้อนหลังได้ (Audit-Ready) เช่น แจ้งนักลงทุนว่า ที่สั่ง Rebalance เกิดจาก Portfolio Drift เกินเกณฑ์ (+0.42 SHAP) และความผันผวนมหภาคสูงขึ้น (+0.28 SHAP) ครับ"*

---

#### Part 4: Layer 4 Forward Risk Predictor (07:30 – 09:30) | Speaker 2 (You)
* **[07:30 – 08:45] Dual-Model Architecture (Model A & B):**
  > *"เพื่อยกระดับจากระบบแบบเดิมที่ต้องรอให้เกิดความเสียหายก่อน (Reactive) ใน Layer 4 เราได้พัฒนา **Forward Risk Predictor Engine** โดยใช้ Gradient Boosted Trees 2 ตัวขนานกัน:*  
  > *1. **Model A (Forward Volatility Regressor):** ทำนาย Realized Volatility ล่วงหน้า 5 วันทำการ ($\hat{\sigma}_{t+1:t+5}$) ได้คะแนน 5-Fold Cross-Validation $R^2 = 0.476$ และ MAE เพียง 0.086*  
  > *2. **Model B (Forward Crisis Transition Classifier):** ทำนายความน่าจะเป็นที่ตลาดจะพลิกเข้าสู่วิกฤตในอีก 5 วันข้างหน้า ได้ค่า **ROC-AUC สูงถึง 0.979** และ F1-Score 0.822"*

* **[08:45 – 09:30] Lead-Time Advantage:**
  > *"ผลลัพธ์นี้ทำให้ระบบได้รับ Lead-Time หรือสัญญาณเตือนภัยล่วงหน้า โดยสามารถส่งสัญญาณลดความเสี่ยง (Preventive De-risking) ก่อนเหตุการณ์จริงได้สำเร็จ เช่น วิกฤต COVID-19 เตือนล่วงหน้า 14 วัน, วิกฤต FTX เตือนล่วงหน้า 8 วัน และการขึ้นดอกเบี้ยเฟดเตือนล่วงหน้า 6 วันครับ ต่อไปขอส่งให้ฝั่ง Web Development สาธิตการเชื่อมโยงระบบและการส่งคำสั่งเทรดครับ"*

---

#### Part 5: Web Architecture & Broker Execution (09:30 – 11:30) | Speaker 1 (Web Dev)
* **[09:30 – 10:45] Frontend Engineering & UI/UX:**
  > *"ขอบคุณครับ ในส่วนของ Web Engineering เราได้พัฒนา Dashboard รูปแบบ Single Page Application ระดับมืออาชีพ โดยถอดรหัสดีไซน์จาก Arkham Intelligence และ Hyperliquid*  
  > *ระบบมีทั้ง Dark Mode และ Light Mode ที่สอดรับกันอย่างสมบูรณ์แบบ แถบนำทางด้านข้างแบบ Cake Equity ที่ทันสมัย, แถบสถานะความเสี่ยง Layer 4 Risk Vitals Strip, และ Quantum AI Radar Banner ที่แสดงสถานะพอร์ตและระดับความเสี่ยงสด"*

* **[10:45 – 11:30] Automated Broker Execution Gateway:**
  > *"ที่สำคัญที่สุด ระบบเราไม่ได้เป็นเพียงแค่แดชบอร์ดแสดงผล (Advisory-only) แต่เราได้เชื่อมต่อกับ **Alpaca Paper Trading REST API v2** ผ่าน `BrokerExecutionGateway`*  
  > *มีอัลกอริทึม **Smart Order Routing (SOR)** ที่จะทำการขายสินทรัพย์ที่ Overweight ออกก่อนเพื่อแปลงเป็นเงินสด แล้วจึงนำเงินสดนั้นไปส่งคำสั่งซื้อสินทรัพย์ที่ Underweight ป้องกันปัญหาเงินสดไม่พอ และหลังส่งคำสั่งเสร็จสิ้น ระบบจะสร้าง **Certified Execution Receipt (JSON)** ให้ผู้ใช้ดาวน์โหลดเก็บเป็นหลักฐานการทำธุรกรรมแบบเรียลไทม์ครับ"*

---

#### Part 6: Live Demo & Stress Simulator (11:30 – 13:30) | Speaker 1 + 2
* **[11:30 – 12:30] Speaker 1 (Web Dev) - Walkthrough Dashboard & One-Click Tour:**
  > *"ผมขอสาธิตระบบสดครับ (เปิดหน้าจอ Dashboard)*  
  > *1. ผู้ใช้สามารถกดปุ่ม **Guided Tour** (หรือกดปุ่ม 'T') เพื่อให้ระบบพาทัวร์จุดสำคัญ 5 ขั้นตอน*  
  > *2. หน้าแรกจะเห็น Live AI Rebalance Signal Banner สรุปมติและเหตุผลทางคณิตศาสตร์จาก SHAP ทันที*  
  > *3. เมื่อกดปุ่ม 'Review Trades' ระบบจะเปิด Modal สรุปรายการคำสั่ง และเมื่อกด 'Execute via Alpaca Broker' ระบบจะส่งคำสั่งเข้าตลาดกระดาษจริงและออกใบเสร็จ JSON ทันที"*

* **[12:30 – 13:30] Speaker 2 (You) - Stress Testing Demo:**
  > *"และในหน้า Risk Analytics เราได้ใส่ **Interactive Market Stress Simulator** ที่อาจารย์สามารถเลื่อนแถบจำลองวิกฤต เช่น เลื่อนจำลองตลาดร่วง -30% (COVID Shock)*  
  > *ท่านอาจารย์จะเห็นว่า AI ของเราทำ **Defensive Tilt** สดๆ ทันที โดยลดสินทรัพย์เสี่ยงอย่าง BTC ลง -25% และสลับเม็ดเงินเข้าถือทองคำ GLD +50% ทำให้ความเสียหายของพอร์ตลดลงอย่างเห็นได้ชัดเมื่อเทียบกับพอร์ตที่ไม่ได้ป้องกันความเสี่ยงครับ"*

---

#### Part 7: Backtest Validation & Conclusion (13:30 – 15:00) | Speaker 2 (You)
* **[13:30 – 14:30] Proof of Superiority (Q1–Q3):**
  > *"สุดท้ายนี้ ผลลัพธ์จากการทดสอบย้อนหลัง (Backtesting) ที่แสดงบนหน้าจอ Dashboard สด พิสูจน์อย่างมีนัยสำคัญทางสถิติว่า:*  
  > *1. **Sharpe Ratio สูงแตะ 1.12 – 1.25** เหนือกว่า Buy & Hold ที่ได้เพียง 0.84 อย่างชัดเจน โดยผลทดสอบ Block Bootstrap 1,000 รอบ ยืนยันช่วงความเชื่อมั่น 95% CI แยกตัวเหนือตลาด*  
  > *2. **Max Drawdown ควบคุมได้ที่ -43.76% (และ RL-Agent ที่ -40.12%)** ในขณะที่ Buy & Hold พังทลายร่วงลึกถึง **-86.58%** เท่ากับว่าระบบ AI **ลดความเสียหายขาลงลงได้เกือบครึ่งหนึ่ง (ลดความเสี่ยงลง 49.5%)***  
  > *3. **CAGR ผลตอบแทนทบต้น 33.68% ต่อปี** สร้างการเติบโตอย่างมั่นคง พร้อมทั้งควบคุมต้นทุน Slippage และค่าธรรมเนียมได้อย่างสมจริงตามแบบจำลอง Dynamic Friction Cost ครับ"*"

* **[14:30 – 15:00] Closing Statement:**
  > *"สรุปได้ว่า โครงงานนี้ประสบความสำเร็จในการผสานรวมระหว่าง Data Science ขั้นสูงกับ Web Software Engineering กลายเป็นโซลูชัน FinTech ที่ควบคุมความเสี่ยงได้จริง อธิบายได้โปร่งใส และพร้อมต่อยอดสู่การใช้งานเชิงพาณิชย์ครับ*  
  > *พวกเราขอจบการนำเสนอ และยินดีรับฟังคำถามและคำแนะนำจากท่านอาจารย์ทุกท่านครับ ขอบคุณครับ"*
