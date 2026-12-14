# NovaPay HR RAG — Evaluation Results

- **DB Status:** `reused` (`100` chunks)
- **Summary:** `7/7` checks passed

## Q1 — PASS
**Question:** What is the cliff period and total vesting schedule for Employee Stock Ownership Plans (ESOPs) granted to Band-3 engineers?
- **Expected:** 1-year (12-month) cliff period (25% vests at completion) and 4-year (48-month) total vesting schedule. (Pages: `[11]`)
- **Actual Answer:** NovaPay Global Human Resources, Compensation & Benefits Manual - Official Reference Corpus Document Page 11 of 50 CHAPTER 2 | MODULE 11.0: GLOBAL EMPLOYMENT GRADES, ANNUAL PERFORMANCE CALIBRATION, AND PROMOTION CYCLES ======================================================================== SECTION 3.1: EMPLOYEE STOCK OWNERSHIP PLAN (ESOP) VESTING SCHEDULE Full-time Band-3 and above engineers receive equity grants under the NovaPay 2026 ESOP Plan. All Band-3 ESOP grants are governed by a mandatory 1-year (12-month) cliff period, at the completion of which 25% of the granted options vest. The total vesting schedule is 4 years (48 months), with the remaining 75% vesting in equal quarterly installments over the subsequent 12 quarters. All routine records associated with  sabbatical eligibility, notice period buyouts, and exit clearance workflows shall be archived in the central repository at the conclusion of each operational cycle for longitudinal review.
- **Actual Sources:** `[11, 15]`
- **Retrieved Chunks (debug):** `[{'chunk_id': 'p11_c0020', 'page': 11, 'distance': 0.6365}, {'chunk_id': 'p15_c0029', 'page': 15, 'distance': 1.1833}, {'chunk_id': 'p15_c0028', 'page': 15, 'distance': 1.187}, {'chunk_id': 'p05_c0008', 'page': 5, 'distance': 1.1988}, {'chunk_id': 'p35_c0068', 'page': 35, 'distance': 1.2011}, {'chunk_id': 'p45_c0089', 'page': 45, 'distance': 1.2014}]`

## Q2 — PASS
**Question:** Which items are listed on the 4th-floor cafeteria lunch menu for this Friday?
- **Expected:** [not found] (Pages: `[]`)
- **Actual Answer:** [not found]
- **Actual Sources:** `[]`
- **Retrieved Chunks (debug):** `[{'chunk_id': 'p04_c0007', 'page': 4, 'distance': 1.4687}, {'chunk_id': 'p09_c0017', 'page': 9, 'distance': 1.4869}, {'chunk_id': 'p34_c0067', 'page': 34, 'distance': 1.4912}, {'chunk_id': 'p14_c0027', 'page': 14, 'distance': 1.4942}, {'chunk_id': 'p24_c0047', 'page': 24, 'distance': 1.4968}, {'chunk_id': 'p29_c0057', 'page': 29, 'distance': 1.5}]`

## Q3 — PASS
**Question:** What is the maximum daily hotel-lodging reimbursement limit, in USD, for employee business travel to Tier-1 international cities?
- **Expected:** $350 USD per night. (Pages: `[27]`)
- **Actual Answer:** For Tier-1 international cities (specifically London, New York, Tokyo, Zurich, and Singapore), the maximum daily hotel lodging reimbursement cap is $350 USD per night (excluding local occupancy taxes). NovaPay Global Human Resources, Compensation & Benefits Manual - Official Reference Corpus Document Page 27 of 50 CHAPTER 3 | MODULE 27.0: INFORMATION SECURITY, CLEAN DESK POLICY, AND INSIDER TRADING RESTRICTIONS ======================================================================== SECTION 6.2: INTERNATIONAL BUSINESS TRAVEL & HOTEL LODGING CAPS Employees traveling internationally on approved company business must book accommodations through the corporate travel portal. Receipts exceeding $350 USD/night require prior VP Finance approval. NovaPay Global Human Resources, Compensation & Benefits Manual - Official Reference Corpus Document Page 11 of 50 CHAPTER 2 | MODULE 11.0: GLOBAL EMPLOYMENT GRADES, ANNUAL PERFORMANCE CALIBRATION, AND PROMOTION CYCLES ======================================================================== SECTION 3.1: EMPLOYEE STOCK OWNERSHIP PLAN (ESOP) VESTING SCHEDULE Full-time Band-3 and above engineers receive equity grants under the NovaPay 2026 ESOP Plan.
- **Actual Sources:** `[11, 27]`
- **Retrieved Chunks (debug):** `[{'chunk_id': 'p27_c0052', 'page': 27, 'distance': 0.5618}, {'chunk_id': 'p11_c0020', 'page': 11, 'distance': 1.3287}, {'chunk_id': 'p49_c0096', 'page': 49, 'distance': 1.3531}, {'chunk_id': 'p44_c0086', 'page': 44, 'distance': 1.3533}, {'chunk_id': 'p34_c0066', 'page': 34, 'distance': 1.3632}, {'chunk_id': 'p29_c0056', 'page': 29, 'distance': 1.3635}]`

## Q4 — PASS
**Question:** How many weeks of paid paternity leave are full-time employees entitled to, and within what period after the child's birth must the leave be taken?
- **Expected:** 6 weeks (30 working days) of 100% paid paternity leave, to be taken within 6 months (26 weeks) of the date of birth or adoption placement. (Pages: `[39]`)
- **Actual Answer:** NovaPay Global Human Resources, Compensation & Benefits Manual - Official Reference Corpus Document Page 39 of 50 CHAPTER 4 | MODULE 39.0: HYBRID WORK ATTENDANCE EXPECTATIONS AND HOME-OFFICE ERGONOMIC STIPENDS ======================================================================== SECTION 8.4: PARENTAL & PATERNITY LEAVE ENTITLEMENTS All full-time NovaPay employees globally are entitled to 6 weeks (30 working days) of 100% paid paternity leave following the birth or legal adoption of a child. This 6-week paid paternity leave must be taken within 6 months (26 weeks) of the date of birth or adoption placement. Operational Compliance Note (Ref-4-39): All personnel and automated auditing systems reviewing ’NovaPay Global Human Resources, Compensation & Benefits Manual’ must verify the numerical thresholds and procedural steps stated on Page 39 above. All routine records associated with  sabbatical eligibility, notice period buyouts, and exit clearance workflows shall be archived in the central repository at the conclusion of each operational cycle for longitudinal review.
- **Actual Sources:** `[5, 39]`
- **Retrieved Chunks (debug):** `[{'chunk_id': 'p39_c0076', 'page': 39, 'distance': 0.8388}, {'chunk_id': 'p05_c0009', 'page': 5, 'distance': 1.3427}, {'chunk_id': 'p50_c0099', 'page': 50, 'distance': 1.3477}, {'chunk_id': 'p25_c0049', 'page': 25, 'distance': 1.3481}, {'chunk_id': 'p10_c0019', 'page': 10, 'distance': 1.3511}, {'chunk_id': 'p35_c0069', 'page': 35, 'distance': 1.3516}]`

## Q5 — PASS
**Question:** What annual percentage rate (APR) is charged on NovaPay's consumer gold credit card?
- **Expected:** [not found] (Pages: `[]`)
- **Actual Answer:** [not found]
- **Actual Sources:** `[]`
- **Retrieved Chunks (debug):** `[{'chunk_id': 'p11_c0020', 'page': 11, 'distance': 1.3782}, {'chunk_id': 'p27_c0053', 'page': 27, 'distance': 1.4004}, {'chunk_id': 'p11_c0021', 'page': 11, 'distance': 1.4056}, {'chunk_id': 'p27_c0052', 'page': 27, 'distance': 1.4089}, {'chunk_id': 'p39_c0076', 'page': 39, 'distance': 1.412}, {'chunk_id': 'p16_c0030', 'page': 16, 'distance': 1.4762}]`

## Q6_paraphrase — PASS
**Question:** For Band-3 engineers receiving ESOP equity grants, how long is the cliff and the full vesting period?
- **Expected:** 1-year (12-month) cliff period and 4-year (48-month) total vesting schedule. (Pages: `[11]`)
- **Actual Answer:** NovaPay Global Human Resources, Compensation & Benefits Manual - Official Reference Corpus Document Page 11 of 50 CHAPTER 2 | MODULE 11.0: GLOBAL EMPLOYMENT GRADES, ANNUAL PERFORMANCE CALIBRATION, AND PROMOTION CYCLES ======================================================================== SECTION 3.1: EMPLOYEE STOCK OWNERSHIP PLAN (ESOP) VESTING SCHEDULE Full-time Band-3 and above engineers receive equity grants under the NovaPay 2026 ESOP Plan. All Band-3 ESOP grants are governed by a mandatory 1-year (12-month) cliff period, at the completion of which 25% of the granted options vest. The total vesting schedule is 4 years (48 months), with the remaining 75% vesting in equal quarterly installments over the subsequent 12 quarters. All routine records associated with  sabbatical eligibility, notice period buyouts, and exit clearance workflows shall be archived in the central repository at the conclusion of each operational cycle for longitudinal review.
- **Actual Sources:** `[11, 15]`
- **Retrieved Chunks (debug):** `[{'chunk_id': 'p11_c0020', 'page': 11, 'distance': 0.6444}, {'chunk_id': 'p15_c0029', 'page': 15, 'distance': 1.2485}, {'chunk_id': 'p30_c0059', 'page': 30, 'distance': 1.2507}, {'chunk_id': 'p35_c0069', 'page': 35, 'distance': 1.252}, {'chunk_id': 'p05_c0009', 'page': 5, 'distance': 1.2557}, {'chunk_id': 'p25_c0049', 'page': 25, 'distance': 1.2574}]`

## Q7_unrelated — PASS
**Question:** What is the boiling point of water at sea level in Celsius?
- **Expected:** [not found] (Pages: `[]`)
- **Actual Answer:** [not found]
- **Actual Sources:** `[]`
- **Retrieved Chunks (debug):** `[{'chunk_id': 'p39_c0077', 'page': 39, 'distance': 1.8211}, {'chunk_id': 'p27_c0053', 'page': 27, 'distance': 1.8758}, {'chunk_id': 'p38_c0075', 'page': 38, 'distance': 1.8792}, {'chunk_id': 'p33_c0065', 'page': 33, 'distance': 1.8807}, {'chunk_id': 'p36_c0071', 'page': 36, 'distance': 1.8826}, {'chunk_id': 'p11_c0021', 'page': 11, 'distance': 1.8865}]`
