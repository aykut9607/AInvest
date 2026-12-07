# Financial health frameworks, ratios and thresholds: a benchmark for AInvest "Financial IQ"

Scope note: these notes check AInvest's v1/v2 Financial IQ rules against published frameworks. Each claim is labelled as one of: **peer-reviewed** (journal study), **official** (regulator or central bank), **industry** (non-profit or industry framework), or **rule of thumb** (popular or practitioner heuristic). Items not checked in this session are marked "(not verified this session)" or listed under Gaps.

## 1. FinHealth Score (Financial Health Network): indicators, scoring and tiers

### Takeaway
The FinHealth Score is the simple average of 8 survey answers. Each answer is mapped to 0–100 points, and the tiers are Vulnerable 0–39, Coping 40–79 and Healthy 80–100. Its "Save" pillar uses the same months-of-liquid-savings ladder as AInvest's CashReserveMonths (≥6 / 3–5 / 1–2 months), so AInvest's thresholds match it. FinHealth also covers four dimensions that AInvest lacks: paying bills on time, credit score, insurance, and planning or long-term goals.

### Cited Findings
- **Structure:** 8 questions in 4 pillars. Spend = Q1 + Q2, Save = Q3 + Q4, Borrow = Q5 + Q6, Plan = Q7 + Q8. The overall FinHealth Score is the **average of the point values for Q1–Q8**, and each pillar sub-score is the average of its two questions. Every question therefore carries an equal 12.5% weight — [FinHealth Score Toolkit 2021, pp. 4–8](https://finhealthnetwork.org/wp-content/uploads/2021/11/FinHealthScoreToolkit-2021.pdf)
- **Q1 Spending vs income (last 12 months):** much less than income = 100, a little less = 75, about equal = 50, a little more = 25, much more = 0 — [Toolkit p. 6](https://finhealthnetwork.org/wp-content/uploads/2021/11/FinHealthScoreToolkit-2021.pdf)
- **Q2 Bills paid on time:** all = 100, nearly all = 60, most = 40, some = 20, very few = 0 — [Toolkit p. 6](https://finhealthnetwork.org/wp-content/uploads/2021/11/FinHealthScoreToolkit-2021.pdf)
- **Q3 Liquid savings.** The question asks how long the household could cover its expenses at the current level of spending using only money readily available, without retirement withdrawals or borrowing. Scoring: **6 months or more = 100, 3–5 months = 75, 1–2 months = 50, 1–3 weeks = 25, less than 1 week = 0** — [Toolkit p. 6](https://finhealthnetwork.org/wp-content/uploads/2021/11/FinHealthScoreToolkit-2021.pdf)
- **Q4 Confidence in long-term goals** (vacation, business, home, education, retirement): very = 100, moderately = 75, somewhat = 50, slightly = 25, not at all = 0 — [Toolkit p. 6](https://finhealthnetwork.org/wp-content/uploads/2021/11/FinHealthScoreToolkit-2021.pdf)
- **Q5 Debt manageability** (all debts, including mortgage and carried card balances): no debt = 100, manageable = **85**, a bit more than manageable = **40**, far more than manageable = 0. Holding manageable debt costs only 15 points — [Toolkit p. 7](https://finhealthnetwork.org/wp-content/uploads/2021/11/FinHealthScoreToolkit-2021.pdf)
- **Q6 Self-rated credit score:** excellent = 100, very good = 80, good = 60, fair = 40, poor = 0, don't know = 0 — [Toolkit p. 7](https://finhealthnetwork.org/wp-content/uploads/2021/11/FinHealthScoreToolkit-2021.pdf)
- **Q7 Confidence that insurance will cover an emergency:** very = 100, moderately = 75, somewhat = 50, slightly = 25, not at all = 10, no insurance = 0 — [Toolkit p. 7](https://finhealthnetwork.org/wp-content/uploads/2021/11/FinHealthScoreToolkit-2021.pdf)
- **Q8 "My household plans ahead financially":** agree strongly = 100, agree somewhat = 65, neutral = 35, disagree somewhat = 15, disagree strongly = 0 — [Toolkit p. 7](https://finhealthnetwork.org/wp-content/uploads/2021/11/FinHealthScoreToolkit-2021.pdf)
- **Tiers:** 0–39 Financially Vulnerable (healthy outcomes on few or none of the 8 indicators), 40–79 Financially Coping (on some but not all), 80–100 Financially Healthy (on all eight) — [Toolkit p. 8](https://finhealthnetwork.org/wp-content/uploads/2021/11/FinHealthScoreToolkit-2021.pdf); the same bands appear in the [2025 Pulse U.S. Trends Report](https://finhealthnetwork.org/wp-content/uploads/2025/09/Financial-Health-Pulse-2025-U.S.-Trends-Report.pdf)
- **2021 U.S. national averages:** FinHealth Score 66, Spend 75, Save 61, Borrow 69, Plan 61 (source: U.S. Financial Health Pulse) — [Toolkit p. 9](https://finhealthnetwork.org/wp-content/uploads/2021/11/FinHealthScoreToolkit-2021.pdf)
- **Licensing and updates:** the toolkit is free for research and internal use, while commercial or software use requires a license through Attune. The newest toolkit revised the wording of several questions — [FinHealth Score methodology page](https://finhealthnetwork.org/tools/financial-health-score/finhealth-score-methodology/); [Toolkit landing page](https://finhealthnetwork.org/score/)

### Inferences
- AInvest's CashReserveMonths ladder (≥6 full, ≥3 partial, ≥1 small) lines up exactly with FinHealth Q3's cut-points (6+, 3–5, 1–2 months). The difference is that FinHealth still gives 25/100 for 1–3 weeks, while AInvest gives 0 below 1 month. FinHealth's partial credits are 75% and 50% of the maximum. AInvest v1's are 60% (12/20) and 30% (6/20), so AInvest is harsher in the middle range.
- FinHealth's liquid-savings definition excludes retirement money and borrowing. AInvest's "cash + 50% of investments" is more generous than FinHealth and than Greninger's liquid-asset definition (Section 3). A haircut on investments is defensible, but it should be documented as a design choice, not a standard.
- **AInvest segments vs FinHealth tiers:** AInvest's HIGH segment (≥71) is more lenient than FinHealth's Healthy tier (≥80, which requires healthy outcomes on all indicators). AInvest's LOW cut-off (≤40) is close to FinHealth's Vulnerable cut-off (≤39). One option is HIGH ≥80, or keeping 71 while documenting the difference.
- FinHealth gives equal weights (12.5% each) to behavioural and outcome items. AInvest v2's 25/25/25/15/10 weighting puts 90% on ratios computed from self-reported amounts and nothing on payment behaviour, insurance or planning.
- Q5 shows a design pattern: "manageable debt" gets 85, not 100. AInvest's DebtToIncomeRatio already gives full points at ≤10% installments, so the two are consistent.

### Gaps
- The validation study behind FinHealth's point values (how 85/40 or 65/35/15 were derived) was not retrieved. The methodology page refers to a research article on the question updates that was not read.
- I did not check whether the newest toolkit (after 2021) changed any point values or wording. The 2021 values above come from the 2021 PDF.

## 2. CFPB Financial Well-Being Scale (10-item and 5-item), score bands and Turkish adaptation

### Takeaway
The CFPB scale is a free, IRT-scored, **subjective** well-being measure. It has a 10-item version and a 5-item version. The U.S. average is about 54–55, and the CFPB says research has not established fixed "good/bad" cut-offs, although later CFPB publications use descriptive bands. I found **no published Turkish validation of the CFPB FWB scale** this session. Only adjacent Turkish scales (financial stress, financial management behaviour) and one lead (Hayırsever-Baştürk & Oğur, 2019) turned up.

### Cited Findings
- **10 items. Part 1, "How well does this statement describe you?"** (Completely, Very well, Somewhat, Very little, Not at all): (1) I could handle a major unexpected expense; (2) I am securing my financial future; (3)* Because of my money situation, I feel like I will never have the things I want in life; (4) I can enjoy life because of the way I'm managing my money; (5)* I am just getting by financially; (6)* I am concerned that the money I have or will save won't last. **Part 2, "How often does this apply to you?"** (Always, Often, Sometimes, Rarely, Never): (7)* Giving a gift for a wedding, birthday or other occasion would put a strain on my finances for the month; (8) I have money left over at the end of the month; (9)* I am behind with my finances; (10)* My finances control my life. Items marked * are reverse-coded — [CFPB user guide 2015, Table 1, p. 9](https://files.consumerfinance.gov/f/201512_cfpb_financial-well-being-user-guide-scale.pdf)
- **Scoring:** each response is coded 0–4 (reverse items flipped) and summed to a "total response value". A lookup table then converts the total to the 0–100 scale score. The table depends on **age group (18–61 vs 62+)** and **administration mode** (self-administered vs read aloud). Scores come from an IRT model (flexMIRT), so two people with the same raw total are treated as having the same score only within the same age/mode table — [CFPB user guide, §4–5, pp. 12–20](https://files.consumerfinance.gov/f/201512_cfpb_financial-well-being-user-guide-scale.pdf)
- **Development:** cognitive interviews, factor analysis, and three rounds of psychometric testing with more than 15,000 respondents. The scale's construct has four elements: control over day-to-day finances, capacity to absorb a financial shock, being on track for financial goals, and the freedom to make choices that let one enjoy life — [CFPB user guide, pp. 7–9](https://files.consumerfinance.gov/f/201512_cfpb_financial-well-being-user-guide-scale.pdf)
- **5-item abbreviated version:** gives "reliable and adequate coverage" of the four elements, and its scores correlate highly with the 10-item scores. The 10-item version is preferred for its reliability and sensitivity to change. Item wording must not be changed — [CFPB user guide, pp. 16–17](https://files.consumerfinance.gov/f/201512_cfpb_financial-well-being-user-guide-scale.pdf). (The exact 5 items are in Appendix A, p. 29, which was not extracted this session. They are commonly reported as items 1, 3, 4, 5 and 9, but this was not verified.)
- **Link to objective indicators:** FWB scores "are strongly correlated with a number of objective financial indicators such as credit scores and experiences with financial emergencies or material hardship". The CFPB stresses that the scale is not a substitute for those indicators — [CFPB user guide, p. 11](https://files.consumerfinance.gov/f/201512_cfpb_financial-well-being-user-guide-scale.pdf)
- **No official cut-offs:** "there is not a specific cut-off for a 'good' or 'bad' financial well-being score … scores have not been around long enough for research to have established meaningful ranges". Small score changes should be interpreted carefully because of measurement error — [CFPB user guide, p. 16](https://files.consumerfinance.gov/f/201512_cfpb_financial-well-being-user-guide-scale.pdf)
- **National average:** 54 on the 0–100 scale (2016 survey, published 2017) — [CFPB, Financial well-being in America (2017)](https://files.consumerfinance.gov/f/documents/201709_cfpb_financial-well-being-in-America.pdf). It rose from 54 to 55 between 2017 and 2020 — [CFPB data spotlight 2017–2020](https://www.consumerfinance.gov/data-research/research-reports/data-spotlight-financial-well-being-in-america-2017-2020/)
- **Descriptive bands used later by the CFPB:** very low 0–29, low 30–37, medium-low 38–49, medium-high 50–57, high 58–67, very high 68–100 — [CFPB data spotlight 2017–2020](https://www.consumerfinance.gov/data-research/research-reports/data-spotlight-financial-well-being-in-america-2017-2020/). The CFPB consumer tool instead uses roughly 10-point ranges (40–50, 50–60, 60–70, >70) — [CFPB FWB tool results page](https://www.consumerfinance.gov/consumer-tools/financial-well-being/results/). The two CFPB sources are not consistent with each other.
- **Turkish adaptations of adjacent scales, not the CFPB FWB scale:** Financial Stress Scale (Heo, Cho & Lee) adapted to Turkish in 2025 in *Hacettepe Üniversitesi Eğitim Fakültesi Dergisi* 42(2), 341–356: 24 items, 3 factors, Cronbach α = .95 — [DergiPark](https://dergipark.org.tr/en/pub/huefd/article/1476722). Financial Management Behaviour Scale: 15 items / 4 dimensions in the original, 13 items / 4 dimensions in Turkish (2021) — [IDEAS/RePEc](https://ideas.repec.org/a/atj/journl/v7y2021i3p194-202.html)
- **Lead only:** Hayırsever-Baştürk & Oğur (2019), "Financial well-being scale practices in Turkey", *SSRG International Journal of Economics and Management Studies*. Seen only in a reference list; its content is unverified — via the reference list of [the 2025 HUEFD article](https://dergipark.org.tr/en/download/article-file/3898464)

### Inferences
- The FWB scale measures *subjective* well-being, while AInvest IQ measures *objective* ratios. Because the CFPB reports strong correlation between FWB and objective indicators, adding the 5-item FWB as an optional questionnaire would give a **convergent-validity check**: the correlation between IQ and FWB in a pilot sample (Section 7). This also responds to the advisor's request to compare with YÖK theses, since Turkish theses often use FWB-type scales.
- For a Turkish deployment, the items would need a translation and back-translation procedure, because the CFPB says that changing the wording invalidates the scoring tables. The team should cite the translation as "non-validated Turkish translation" unless a validated version is found.

### Gaps
- No peer-reviewed Turkish validation of the CFPB FWB (10- or 5-item) was found. Recommended next search: YÖK Tez Merkezi and DergiPark for "Finansal Refah Ölçeği", "Finansal İyi Oluş Ölçeği" and "CFPB" (theses may contain unpublished adaptations).
- The exact 5-item composition and the lookup tables were not extracted (Appendix A, pp. 25–30 of the user guide).

## 3. Standard household ratios: emergency fund, DTI, savings, liquidity/solvency, DSR (literature and practice)

### Takeaway
The best peer-reviewed anchor is the Delphi study by **Greninger, Hampton, Kitt & Achacoso (1996)**: 156 planners and educators. Its consensus benchmarks are liquid assets ≥2.5× monthly expenses (median 3×), savings ≥10% of gross income, total debt payments ≤35% of after-tax income (danger point ≥45%), non-mortgage debt payments ≤15% (danger ≥20%), and total expenses ≤80% of after-tax income (danger ≥90%). AInvest's thresholds for reserve and DTI fit these numbers. Its SavingsRate (20% for full points) is **twice** the Delphi benchmark. Its ExpenseRatio full-points level (≤40%) is much stricter than any source found. The well-known "36%" and "43%" DTI figures are US mortgage-underwriting rules, and the 43% QM cap was **replaced by a price-based test in December 2020**.

### Cited Findings
**Greninger et al. (1996), *Financial Services Review* 5(1), 57–70 (peer-reviewed, Delphi, 3 rounds, N = 156: 85 planners, 71 educators)** — [full text PDF](https://openjournals.libs.uga.edu/fsr/article/download/3790/3237); [abstract](https://ideas.repec.org/a/eee/finser/v5y1996i1p57-70.html)
- **Definitions:** liquid assets = cash, checking and savings accounts, money market funds, and CDs maturing in ≤6 months. Investment assets exclude the home. **Monthly expenses include debt/credit repayment, taxes and allocations for irregular expenses.** Current debt = obligations due within 1 year (p. 61).
- **Liquidity:** liquid assets / monthly expenses has a median of **300%**, a mean of 261% (planners 270%, educators 246%). The experts preferred this ratio to liquid assets / current debt (median 50%). Profile recommendation: **≥250% (≥2.5 months)** (pp. 61–62, 67).
- **Savings:** savings / gross income has a median of **10%**, a mean of 12% (planners 13%, educators 12%). Profile recommendation: **≥10%** of gross income. The authors suspect that widely held savings norms influenced the answers (pp. 62–64, 67).
- **Asset allocation:** liquid assets / net worth ≥15% (median 14%). Net investment assets / net worth ≥50% (median 50%, mean 56%) (pp. 62, 64, 67).
- **Inflation protection:** % change in net worth ÷ inflation rate ≥2. In other words, net worth and investment assets should grow at **twice the inflation rate**. Equity / total investments has a median of 60% (pp. 62, 64, 67).
- **Housing:** renter's expenses ≤30% of gross income, homeowner's expenses ≤35% (pp. 63, 65, 67).
- **Insolvency/credit, relative to after-tax income:**
  - Non-mortgage debt payments: "reasonable" median 10% (mean 14%, profile ≤15%); "danger point" median 20% (profile ≥20%).
  - Total debt payments: reasonable median 35% (≤35%); danger median 45% (≥45%).
  - Total expenses: reasonable median **80%**; danger median **90%** (mean 85%).
  
  (pp. 63, 65–67)
- **Which ratio experts found most useful:** 40% chose total expenses / income, 40% total debt / income, and only 20% the narrow non-mortgage "debt safety ratio" (p. 66).
- **Purpose of ratios:** the authors, quoting DeVaney & Lytton (1995), say ratios act as "red flags"/indicators. A value outside a benchmark "does not necessarily indicate a lack of financial health". The benchmarks ignore life-cycle stage, income level, risk tolerance and economic conditions (pp. 66–68).

**US mortgage-underwriting rules (official / industry practice, not household-finance research)**
- The CFPB's original General QM definition had a **43% DTI cap**. The General QM Final Rule (December 2020) **replaced the DTI-based definition with a limit based on loan pricing**. The CFPB estimated that the 43% cap would have affected about 957,000 loans (16% of 2018 first-lien originations). It called pricing "a strong indicator of a consumer's ability to repay and … more holistic and flexible than DTI" — [Federal Register 85 FR 86308 (29 Dec 2020)](https://www.govinfo.gov/content/pkg/FR-2020-12-29/html/2020-27567.htm); [CFPB rule page](https://www.consumerfinance.gov/rules-policy/final-rules/qualified-mortgage-definition-under-truth-lending-act-regulation-z-general-qm-loan-definition/)
- The 28% front-end / 36% back-end ratios are widely cited conventional underwriting heuristics (rule of thumb). No primary source was retrieved this session (see Gaps).

**Central bank vulnerability definitions (official)**
- **ECB** (Financial Stability Review, Nov 2022, special feature on HFCS micro-simulation): disposable income = gross income − taxes − debt service − basic consumption (food at home + utilities) − rent. A household is "in distress" if liquid assets cover <12 months of debt service + basic consumption once disposable income turns negative, and **"illiquid" if liquid assets cover <1 month** of debt + basic consumption — [ECB FSR Nov 2022 special feature](https://www.ecb.europa.eu/pub/financial-stability/fsr/special/html/ecb.fsrart202211_02~8c5b8be620.ga.html)

### Inferences
- **CashReserveMonths:** AInvest's ≥3-month partial and ≥6-month full thresholds are well supported. Greninger's median is 3 months (minimum profile 2.5), and FinHealth gives full points at 6+ months. AInvest's ≥1-month floor matches the ECB "illiquid" line (<1 month). **Denominator issue:** Greninger and the ECB both put debt payments into the expense base. AInvest divides by monthly expenses *excluding* installments, which overstates reserve months for indebted users. Recommendation: reserve ÷ (expenses + installments).
- **DebtToIncomeRatio (installments / income):** AInvest gives full points at ≤10%, partial at ≤20%, small at ≤36%, and 0 above. Greninger's non-mortgage benchmarks (reasonable ~10–15%, danger 20%) support the 10% and 20% cut-points *if installments are mostly non-mortgage*. For total debt payments including housing, Greninger's reasonable level is 35% and danger 45%. AInvest's 36% for zero points is therefore close to "reasonable" and stricter than "danger" for total debt. Note that AInvest uses gross "monthly income" while Greninger uses after-tax income. In Turkey, the net wage is the norm in user input, so the AInvest figures are probably after-tax already.
- **Net debt / yearly income (≤0.5, ≤1, ≤3 years):** none of the retrieved sources gives a household stock-of-debt-to-income benchmark at these cut-points. Greninger's closest ratio is liquid assets / current debt (median 50%). Treat these cut-points as an AInvest design choice and test them with sensitivity analysis (Section 7).
- **SavingsRate:** full points at ≥20% is twice Greninger's consensus of 10% and matches only the popular 50/30/20 heuristic. A peer-reviewed-aligned ladder would be ≥10% → near-full points, with 20% as a "stretch" level.
- **ExpenseRatio:** Greninger's "reasonable" total expenses are ≤80% of after-tax income and the danger point is ≥90%. AInvest gives full points only at ≤40% and minimal points at ≤80%, so users who are "reasonable" by expert consensus get only 5/15. **Collinearity:** savings rate = 1 − expense ratio − installment ratio. ExpenseRatio and SavingsRate therefore measure nearly the same quantity. In v2 they jointly hold 40 points (25 + 15), double-counting one dimension. Options: merge them, or replace ExpenseRatio with a dimension that is genuinely missing (insurance, bill payment, housing cost).
- **Inflation protection (Greninger: net worth growth ≥2× inflation)** is the only peer-reviewed ratio that speaks to high inflation. It is especially relevant for Turkey (Section 4). AInvest could compute it from score history once the profile has dated net-worth snapshots.

### Gaps
- The full texts of DeVaney (1994, *Financial Counseling and Planning* 5, 5–24, "usefulness of financial ratios as predictors of household insolvency") and Lytton, Garman & Porter (1991, household ratio benchmarks) were not retrieved, so their thresholds are not cited here. Greninger's reference list confirms that DeVaney (1994) exists — [Greninger 1996, p. 68](https://openjournals.libs.uga.edu/fsr/article/download/3790/3237)
- No primary source was retrieved for 28/36 or for the 50/30/20 rule (usually attributed to Warren & Tyagi, *All Your Worth*, 2005; not verified this session).
- The BIS household DSR methodology and the commonly cited "DSTI > 30–40% = vulnerable" convention were not verified. The ECB page found here uses a liquidity-coverage definition rather than a DSTI cut-off.

## 4. Turkish context: BDDK limits, TCMB household vulnerability, inflation

### Takeaway
Turkish regulation ties **credit card limits to income**: up to 2× average monthly income for cards held 2 years or less, up to 4× afterwards, and, per Jan 2026 press coverage, a 400,000 TL cap across all banks. Consumer-loan **maturity** is capped by loan size. TCMB reports that household debt is low relative to GDP (about 10% in Q1 2026), but the composition is short-term, with credit cards close to 50% of household financial debt. I found no TCMB household-level DSR threshold or "vulnerable household" definition this session. No Turkish source gives guidance on holding cash vs investments under high inflation, but Greninger's inflation-protection ratio offers a principled hook.

### Cited Findings
- **BDDK credit card limits:** a cardholder's total sector-wide card limit may be at most 2× average monthly income in the first year and at most 4× afterwards. The overdraft (KMH) limit is also capped at 2× average monthly income — [Bianet](https://bianet.org/haber/bddkden-kredi-karti-ihtiyac-ve-konut-kredilerine-es-zamanli-duzenleme-316212) (news, undated in the snippet)
- **Update (31 Jan 2026 Official Gazette, per press):** limit ≤2× monthly income for cards used for 2 years or less, ≤4× for cards used longer, and a total limit of **400,000 TL across all banks** — [Sözcü](https://www.sozcu.com.tr/resmi-gazete-de-yayimlandi-bu-siniri-asan-kredi-karti-limitlerinin-tamami-dusurulecek-p288813). The BDDK press release states that only monthly or yearly average income is taken into account — [Alomaliye, BDDK press release 30 Jan 2026](https://www.alomaliye.com/2026/01/31/bddk-basin-aciklamasi-30-ocak-2026/) (secondary reproductions; check against bddk.org.tr / Resmî Gazete)
- **BDDK consumer-loan maturity caps (Feb 2025):** ≤125,000 TL → max 36 months; 125,000–250,000 TL → 24 months; >250,000 TL → 12 months. Previous thresholds (June 2022) were 50k / 100k TL — [NTV](https://www.ntv.com.tr/ntvpara/kredilerde-vade-siniri-esnetildi,vx_T_G40EE6vfu_wYTNMPQ); [Para Dergi](https://www.paradergi.com.tr/finans/2025/02/18/ihtiyac-kredisi-limitleri-ve-vade-sinirlari-degisti)
- **TCMB FSR (Nov 2025):** household debt stays low relative to national income. Tight financial conditions and individual loans with maturities shorter than historical averages raise credit risk for borrowers with a debt/income mismatch — [Forbes Türkiye summary](https://www.forbes.com.tr/ekonomi/tcmb-hanehalki-borcu-dusuk-bankalar-guclu); full report: [TCMB FSR full text](https://www.tcmb.gov.tr/wps/wcm/connect/f5a27589-73fc-4a5e-b9d9-3d5f374d57dc/Tam+Metin.pdf?MOD=AJPERES)
- Credit cards' share of household financial debt approached **~50%**, and per-capita real card and personal-loan debt rose relative to per-capita income — [Dünya](https://www.dunya.com/ekonomi/hanehalki-borclulugu-artti-sirketler-dis-finansmana-yoneldi-haberi-826043) (news summary of FSR)
- Household financial debt / GDP was **10.1% in Q1 2026** (2026 FSR summary) — [BloombergHT](https://www.bloomberght.com/finansal-istikrar-raporu-yayimlandi-3778374)

### Inferences
- **Card debt treatment:** for Turkish users, a large share of "monthly debt payment" is credit card minimum or full payments, and card balances are short-term. AInvest's installment-to-income ratio should include card payments, and the UI should say so explicitly. The BDDK limit multiples (2×/4× monthly income) could serve as a *Turkey-specific sanity anchor* for "excessive revolving debt". For example, revolving card debt > 2× monthly income could become a warning (an AInvest design choice, not a regulatory threshold for households).
- **High inflation and cash reserve:** at a high inflation rate, cash held in TL loses real value quickly, so a reserve made only of cash is penalised economically even when the ratio looks healthy. The 50% investment haircut can be justified as "liquid within days, but price risk". A better approach is to distinguish *liquid TL deposits / money-market funds* (count at 100%), *FX / gold* (liquid, count partially), and *equities / long-term assets* (lower). This is an inference; no Turkish regulatory guidance was found.
- **Nominal TRY override thresholds** (income ≥1,000,000 TRY → 100; net debt ≥100,000,000 → 0; planned net wealth ≥10,000,000 → 100) have **no literature basis** and lose meaning in real terms under high inflation. Express them as multiples, for example of monthly income or of the official minimum wage, or index them annually. A wealth override ignores liquidity and cash flow, which every framework above treats as core.

### Gaps
- No TCMB household debt service ratio series or explicit "kırılgan hanehalkı" threshold was retrieved. The FSR full-text PDF (household / "Finans Dışı Kesim" sections) should be checked directly.
- No BDDK rule was found that ties *consumer loan* amounts (as opposed to card limits) directly to income. Bank-level DTI limits in Turkey appear to be internal credit policy (not verified).
- No Turkish peer-reviewed guidance on emergency-fund size under high inflation was found.

## 5. Impatience / present bias: validated short instruments vs 1–5 self-report

### Takeaway
The best-validated short measure of patience is the **Global Preferences Survey (GPS) two-item combination** (Falk et al. 2016/2018). It combines a quantitative staircase of hypothetical "money now vs more later" choices with a qualitative self-assessment of willingness to delay rewards, weighted using experimentally validated weights tied to incentivized behaviour. A single 1–5 self-report like AInvest's resembles the GPS *qualitative* item alone, so it captures only part of the construct.

### Cited Findings
- GPS patience is built from two survey items: a quantitative one (a series of binary choices between immediate and delayed payments) and a qualitative self-assessment of willingness to delay rewards. They are combined linearly with weights from an ex-ante experimental validation with real monetary stakes — [Falk et al., NBER w23943 ("Global evidence on economic preferences")](https://www.nber.org/papers/w23943.pdf); [Falk et al. 2016 validation, IZA DP 9504](https://docs.iza.org/dp9504.pdf)
- A 2026 replication tested the GPS behavioural validation on almost 2,000 students in China, Colombia, Iran, Kenya and the U.S. (full results not read) — [Kosfeld et al. 2026, SIOE](https://extranet.sioe.org/uploads/sioe2026/kosfeld-2026-01-12_121.pdf)
- Frederick's Cognitive Reflection Test (CRT; *Journal of Economic Perspectives*, 2005) is a 3-item test that correlates with time preference in the original study — [AEA, Frederick 2005](https://www.aeaweb.org/articles?id=10.1257/089533005775196732) (not verified this session; it measures cognitive reflection, not patience directly)

### Inferences
- **Recommendation:** keep Impatience at a low weight (10). Either (a) replace the 1–5 item with the GPS pair, scaled to 0–10, or (b) keep the 1–5 item but label it "self-reported impatience (unvalidated)". The GPS qualitative item uses a 0–10 scale. Its exact wording should be taken from IZA DP 9504.
- Self-reported impatience is not a financial *outcome*. FinHealth and CFPB use behaviour or outcomes instead (e.g., "plans ahead", "money left over at month end"). A behavioural proxy such as recurring negative savings or card balance carried would better fit AInvest's data-driven philosophy, which the advisor endorsed when asking for risk to be computed from data.

### Gaps
- The exact GPS item wording and weights were not extracted.
- No Turkish validation of GPS patience items was searched for. The GPS sample covered 76 countries, and Turkey is believed to be among them (not verified this session).

## 6. Risk capacity (objective) vs risk tolerance (questionnaire); MiFID II and SPK suitability

### Takeaway
The literature and regulators separate **risk capacity**, the objective ability to bear losses given one's finances, from **risk tolerance**, a psychometric trait. Removing the self-stated risk preference from the *score*, as planned for v2, is consistent with this view, since the IQ is meant to measure the financial position, i.e. capacity. Suitability regimes (MiFID II, SPK) still require *both* capacity and tolerance, plus objectives, horizon and knowledge/experience, before recommending investments. The planned "investable share % = clamp(IQ − 30, 0, 70)" therefore cannot stand alone as investment advice.

### Cited Findings
- CFA Institute Research Foundation ("New Vistas in Risk Profiling", 2017): risk capacity is the investor's ability to meet future liabilities and depends on their broader financial position. The industry puts "too much effort into spuriously precise measures of risk tolerance and far too little into understanding risk capacity, which in many cases is the more important component of a risk profile" — [CFA Institute RF](https://rpc.cfainstitute.org/en/research/foundation/2017/new-vistas-in-risk-profiling)
- The ESMA MiFID II suitability guidelines (final report 2018) strengthened the requirement for firms to consider the client's **risk tolerance and ability to bear losses** — [ESMA35-43-869 final report](https://www.esma.europa.eu/sites/default/files/library/esma35-43-869-_fr_on_guidelines_on_suitability.pdf); [2017 consultation paper](https://www.esma.europa.eu/sites/default/files/library/2017-esma35-43-748_-_cp_on_draft_guidelines_on_suitability.pdf)
- For robo-advice, the client questionnaire is likely the only suitability tool, so its quality is critical — [CMS law note](https://cms.law/en/bel/publication/do-humans-dream-of-electronic-advisors); a behavioural-finance review of MiFID II suitability for digital tools is in the *Journal of Digital Banking* 3(2), 2018 — [EconPapers](https://econpapers.repec.org/RePEc:aza:jdb000:y:2018:v:3:i:2:p:142-154)
- A vendor view (treat as opinion): risk tolerance is a psychometric trait. Adjusting it ad hoc for capacity (age, cash reserves) is inconsistent, so both should be measured separately on a common basis — [Oxford Risk](https://www.oxfordrisk.com/blog-posts/demonstrating-suitability-and-appropriateness-in-relation-to-mifid-ii)
- **Turkey (SPK):** the *yerindelik testi* (suitability, required before portfolio management or investment advice) collects information on investment objectives, including **investment horizon and risk/return preferences**. Services that contradict the result may not be provided. The *uygunluk testi* (appropriateness) covers general clients' knowledge and experience. SPK publishes model forms — [SPK "Uygunluk ve Yerindelik Testleri"](https://spk.gov.tr/kurumlar/yatirim-kuruluslari/araci-kurumlar/uygunluk-ve-yerindelik-testleri); [SPK Yatırım Hizmetleri ve Kuruluşları Rehberi](https://spk.gov.tr/data/61e496a11b41c60d1404d6b2/9%20Yat%C4%B1r%C4%B1m%20Hizmetleri%20ve%20Kurulu%C5%9Flar%C4%B1%20Rehberi%20(i-SPK.37.10)%20v3.pdf). Search results placed the rules in the Investment Services Communiqué (Art. 40, yerindelik) and the Investment Firms Communiqué (Art. 33, uygunluk). Not verified against the Resmî Gazete text.

### Inferences
- Removing RiskAlignment from the score in v2 is defensible. The IQ measures capacity, and tolerance belongs to the suitability or allocation step. The existing `riskProfile.behavioral` computation is effectively a risk-*capacity* classifier, which matches the CFA framing. It can be kept as a separate output, not as a score component.
- "Investable share = clamp(IQ − 30, 0, 70)" mixes capacity with allocation. A MiFID/SPK-style checklist would add (1) investment horizon, (2) objective, (3) knowledge and experience, and (4) stated tolerance before any allocation percentage is shown. The output should be framed as educational ("gerekçe, karar değil"), consistent with the project's AI-safety principle. No source supports the specific −30 offset or the 70% cap.

### Gaps
- No peer-reviewed study comparing data-derived capacity with questionnaire tolerance in robo-advisors was read. Grable's risk-tolerance work (e.g., Grable & Lytton 1999) is a known reference but was not retrieved.

## 7. Weighting methods and validating a rule-based score without ground truth

### Takeaway
The OECD/JRC *Handbook on Constructing Composite Indicators* (2008) is the standard reference. It lists the weighting options (equal, statistical such as PCA/factor analysis, participatory such as expert budget allocation or AHP), recommends multivariate analysis to check internal coherence, and calls for **uncertainty and sensitivity analysis** of weighting and threshold choices. FinHealth uses equal weights. CFPB uses IRT with validation against objective outcomes. Without ground truth, AInvest can combine expert review, sensitivity analysis and convergent validity (correlation with the FWB-5 or the FinHealth questions).

### Cited Findings
- The handbook (Nardo, Saisana, Saltelli, Tarantola, Hoffmann, Giovannini; OECD/JRC 2008) has dedicated steps for weighting and aggregation and for robustness and sensitivity — [OECD](https://www.oecd.org/en/publications/handbook-on-constructing-composite-indicators-methodology-and-user-guide_9789264043466-en.html); [JRC PDF](https://knowledge4policy.ec.europa.eu/sites/default/files/jrc47008_handbook_final.pdf)
- JRC 10-step guide: run an internal coherence check (multivariate analysis) before weighting. Sensitivity analysis quantifies how much each assumption contributes to output uncertainty and flags assumptions that need review — [JRC 10-step guide](https://knowledge4policy.ec.europa.eu/composite-indicators/toolkit_en/navigation-page/10-step-guide_en)
- Subjective modelling choices (weights, normalization) propagate into scores and rankings, so robustness must be tested — [KU Leuven / JRC-linked paper](https://lirias.kuleuven.be/bitstream/123456789/119295/1/Dps0603.pdf)
- FinHealth uses equal weights across 8 items (see Section 1). CFPB uses IRT and validated the scale against objective indicators such as credit scores and material hardship — [CFPB user guide](https://files.consumerfinance.gov/f/201512_cfpb_financial-well-being-user-guide-scale.pdf)
- The Greninger Delphi (expert consensus over 3 rounds) is itself an example of a participatory or expert method for setting benchmarks — [Greninger et al. 1996](https://openjournals.libs.uga.edu/fsr/article/download/3790/3237)

### Inferences
Validation plan for the capstone (feasible without ground truth):
1. **Expert review / mini-Delphi:** ask 3–5 experts (advisor, finance faculty, a bank credit analyst) to rate thresholds and weights in 2 rounds, mirroring Greninger.
2. **Sensitivity analysis:** vary each threshold ±20% and each weight across plausible alternatives (equal 20/20/20/20/20 vs 25/25/25/15/10). Report how many synthetic or real profiles change segment. The JRC calls this standard practice.
3. **Coherence check:** with pilot data, compute correlations between factor scores. A high SavingsRate–ExpenseRatio correlation would confirm the redundancy noted in Section 3.
4. **Convergent validity:** have pilot users fill in the CFPB FWB-5 (translated) and/or the 8 FinHealth questions, then report the Spearman correlation with IQ. Also check whether IQ segments separate users who report missed bills or hardship (known-groups validity).
5. **Persona tests:** document 5–10 canonical profiles (already partly done in unit tests) with the expected segment, as a "face validity" table for the jury.

### Gaps
- The handbook's specific guidance comparing equal weights, PCA and AHP was not extracted, so the section numbers are not cited.
- No literature was found that validates a household-ratio composite like AInvest's against an external criterion. A YÖK thesis search could fill this.

---

### Cross-cutting summary of missing dimensions (for the report writer)
| Dimension | Present in | AInvest IQ |
|---|---|---|
| Bills paid on time / arrears | FinHealth Q2; CFPB item 9 ("behind with finances") | Missing |
| Credit score (Turkey: KKB/Findeks; not verified) | FinHealth Q6 | Missing |
| Insurance coverage | FinHealth Q7; CFPB "cushion" element | Missing |
| Planning / long-term goal confidence | FinHealth Q4, Q8 | Missing |
| Housing cost ratio (≤30% renters, ≤35% owners) | Greninger 1996 | Missing |
| Inflation protection (net worth growth ≥2× inflation) | Greninger 1996 | Missing; highly relevant for Turkey |
| Asset allocation (liquid assets ≥15% of net worth; investments ≥50%) | Greninger 1996 | Partly (investments only in reserve/net debt) |
| Subjective well-being | CFPB FWB | Missing; usable as a validation criterion |
| Revolving/card debt specifically | TCMB (card share ~50%), BDDK limits | Not separated from installments |
