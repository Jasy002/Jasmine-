# স্লাইড-ভিত্তিক বাংলা স্পিকার স্ক্রিপ্ট ও Key Takeaways

**জেসমিন সুলতানা · M.Tech Dissertation Defense · ১২টি স্লাইড**

প্রতিটি স্লাইডের জন্য দুটি অংশ আছে: (১) সহজ বাংলায় যা বলবেন, আর (২) স্লাইডের
মূল key takeaways — যেগুলো শ্রোতার মনে থাকা উচিত। টেকনিক্যাল শব্দগুলো
(logical qubit, lift, posterior, calibration, policy ইত্যাদি) ইংরেজিতেই রাখা
হয়েছে, কারণ স্লাইডে সেগুলোই লেখা আছে। মোট সময় আনুমানিক ১৬–১৮ মিনিট।

---

## স্লাইড ১ — Title (শিরোনাম)

**সময়:** ~০:৪৫

### যা বলবেন

> শুভ সকাল, respected members of the examination board। আমার নাম জেসমিন সুলতানা, আজ আমার M.Tech dissertation defense। আমার থিসিসের শিরোনাম: *Joint Logical Decisions in Bivariate Bicycle Blocks: Failure Bursts, Decision Rules, Calibration, and a Formally Verified F₂ Layer.* আমার supervisor ড. সোমদীপ সিংহ, Department of Computer Science, Vidyasagar University।
>
> এই কাজে আমি শুধু দেখিনি একটি quantum memory block ব্যর্থ হয় কি না — বরং দেখেছি, ব্যর্থ হলে কতগুলো logical qubit একসাথে ভুল হয়, কেন হয়, আর decoder-এর উচিত কীভাবে সিদ্ধান্ত নেওয়া। আমি চারটি research question এবং তার উত্তর উপস্থাপন করব।

### Key takeaways

- মূল বিষয়: BB block-এর **joint logical decisions** — শুধু pass/fail নয়।
- চারটি research question: failure burst, decision rule, calibration ও routing, repeated rounds + Lean verification।
- শুরুতে পরীক্ষকদের সম্মান জানিয়ে থিসিসের মূল প্রশ্নটি এক লাইনে বলা।

---

## স্লাইড ২ — I. Introduction to the Problem (সমস্যার পরিচয়)

**সময়:** ~১:৩০

### যা বলবেন

> সমস্যাটা বোঝা যাক। আমার দুটি কোড: BB72 — 72 physical, 12 logical, distance 6; আর BB144 — 144 physical, 12 logical, distance 12। এগুলো bivariate bicycle code, quantum memory-র জন্য খুব সম্ভাবনাময়। প্রতিটি block-এ ১২টি logical qubit থাকে।
>
> কিন্তু সাধারণ evaluation-এ একটি shot-কে শুধু একটি bit দিয়ে লেখা হয়: block failure, অর্থাৎ অন্তত একটি logical qubit ভুল হয়েছে কি না। বাঁ দিকের ছবিতে দেখুন, এই shot-এ ৪টি logical qubit ভুল — M = 4। তবু conventional evaluation শুধু “failure” লেখে, যেন M = 1।
>
> এই এক bit-এর পিছনে লুকিয়ে থাকে: M — কতগুলো logical ভুল; প্রতিটি logical qubit-এর failure indicator; আর pairwise lift — দুটি logical failure একসাথে হওয়ার হার, স্বাধীনতার তুলনায় কত বেশি। এই লুকানো joint structure-টা গুরুত্বপূর্ণ, কারণ এটি reliability estimate, decoder-এর posterior-এর উপর ভরসা, decoder design, আর extra effort কোথায় দেব তা ঠিক করে।
>
> তাই আমার research problem: ১২টি logical failure কীভাবে একসাথে ঘটে, কেন ঘটে, আর decoder-এর উচিত syndrome থেকে কীভাবে একটি joint logical decision নেওয়া?

### Key takeaways

- BB72 ও BB144 — প্রতিটি block-এ ১২টি logical qubit; conventional evaluation শুধু ১ bit (pass/fail) রাখে।
- এই ১ bit লুকিয়ে রাখে **M, F_j এবং pairwise lift**-এর মতো joint তথ্য।
- এই তথ্য দরকার reliability estimation, posterior-এর বিশ্বাসযোগ্যতা, decoder design ও decoding effort কমানোর জন্য।

---

## স্লাইড ৩ — II. Literature Review and Research Gap (সাহিত্য পর্যালোচনা ও গবেষণার ফাঁক)

**সময়:** ~১:১০

### যা বলবেন

> আগের কাজ তিন ভাগে ভাগ করা যায়। প্রথমত, quantum LDPC কোড: Bravyi ও তাঁর দল BB72, BB144 দিয়েছেন — ভালো threshold, কম overhead; Panteleev ও Kalachev দেখিয়েছেন asymptotically good qLDPC কোড সম্ভব। এগুলো কোড দিয়েছে, কিন্তু joint logical statistics দেখেনি।
>
> দ্বিতীয়ত, বাস্তব decoder: BP with ordered-statistics decoding, soft-information decoding, `ldpc` toolkit, localized statistics decoding, Stim simulation — এগুলো দেখিয়েছে decoder কীভাবে বানাতে ও পরীক্ষা করতে হয়।
>
> তৃতীয়ত, calibration আর formal method: probabilistic calibration analysis, Lean 4, Mathlib — এগুলো দিয়ে posterior যাচাই আর finite algebra প্রমাণ করা যায়।
>
> কিন্তু এগুলো একসাথে করলে চারটি gap থেকে যায়। G1 — pass/fail bit joint failure লুকায়। G2 — Rule A, B, C-কে একই loss-এ তুলনা করা হয়নি। G3 — selective routing-এর জন্য posterior calibration পরীক্ষা হয়নি। G4 — repeated round-এ এই structure টেকে কি না, আর machine-checked checker layer নেই। এই চার gap-ই আমার চারটি research question।

### Key takeaways

- তিন স্তম্ভ: **qLDPC/BB কোড**, **practical decoder**, **calibration ও formal verification**।
- চারটি gap: G1 joint structure অজানা, G2 rules-এর loss-specific তুলনা নেই, G3 calibration দিয়ে routing অপরীক্ষিত, G4 repeated rounds ও verified checker layer অনুপস্থিত।
- প্রতিটি gap সরাসরি একটি RQ-এর সঙ্গে যুক্ত।

---

## স্লাইড ৪ — III. Motivation and Research Questions (কেন গুরুত্বপূর্ণ ও গবেষণা প্রশ্ন)

**সময়:** ~১:১০

### যা বলবেন

> এই প্রশ্নগুলো কেন দরকার? তিনটি কারণ। এক, reliability: logical failure যদি একসাথে ঘটে (correlated হয়), তবে independence ধরে হিসাব করলে block-এর ঝুঁকি কম দেখানো হতে পারে। দুই, decision quality: block loss আর expected wrong logicals দুটি আলাদা loss — এদের জন্য আলাদা decision rule দরকার। তিন, efficiency: যদি per-logical posterior ঠিক থাকে, তাহলে কঠিন shot-গুলোতেই কেবল দামি OSD-0 decoder চালাতে পারি।
>
> আমার scope: BB72 ও BB144, per-sector bit-flip noise, p = 0.03, 0.05, 0.07 ও 0.09, fixed seed-এ reproducible pipeline। এর থেকে চারটি প্রশ্ন:
> - RQ1 — ১২টি logical failure কি স্বাধীনতার চেয়ে বেশি একসাথে ঘটে, আর mechanism কী?
> - RQ2 — Rule A (physical candidate), B (marginal) আর C (joint class MAP)-এর মধ্যে কোনটি কোন loss-এ optimal?
> - RQ3 — per-logical posterior কি এতটা calibrated যে failure আগে থেকে বলে decoding effort selective-ভাবে খরচ করা যায়?
> - RQ4 — repeated syndrome round ও measurement error-এও কি এই joint structure টেকে?

### Key takeaways

- Motivations: **reliability, decision quality, efficiency**।
- Scope: BB72/BB144, p ∈ {0.03, 0.05, 0.07, 0.09}, fixed-seed reproducible pipeline।
- চারটি RQ: burst → loss-specific decision rule → calibration ও selective routing → repeated rounds।

---

## স্লাইড ৫ — IV. Proposed Framework for Solving the Questions (প্রস্তাবিত পদ্ধতি)

**সময়:** ~১:৩৫

### যা বলবেন

> এই চারটি প্রশ্নের উত্তর দেওয়ার pipeline কী? X আর Z sector আলাদাভাবে decode হয়, per-sector bit-flip noise-এ। Decoder-এ চারটি ধাপ। এক, syndrome BP — normalised min-sum, alpha = 0.875, 30 iteration। দুই, Gaussian-elimination fill — সবসময় একটি syndrome-consistent error estimate দেয়। তিন, logical readout — dual support ব্যবহার করে error estimate-কে F₂¹²-এর একটি logical class-এ রূপান্তর। চার, দরকার হলে OSD-0 — একটি শক্তিশালী re-solve; সবসময় বা শুধু BP non-converged হলে চালানো হয়।
>
> এখানে evidence-এর নিয়মটা গুরুত্বপূর্ণ। প্রতিটি দাবি তিন ধরনের একটিই: theorem — থিসিসে পূর্ণ proof; exact computation — reproducible finite certificate, Lean kernel দিয়ে যাচাই; আর empirical finding — fixed seed, হুবহু rerun করা যায়, এবং নির্দিষ্ট model ও operating point-এ সীমিত।
>
> Main runs: প্রতি sector, প্রতি point-এ 3,000 trial; decomposition-এ 2,500; converged-only analysis-এ 75,000 shot; Rule C-তে 6,000 shot/point, 21-candidate OSD list। Seed: main 20261224, holdout 777। Lean layer: `JasmineQEC`, Lean/Mathlib v4.35.0।

### Key takeaways

- Pipeline: **Min-Sum BP (α = 0.875, 30 iter) → GE fill → logical readout → optional OSD-0**।
- Claims তিন ধরনের: **theorem** (proof), **exact computation** (Lean-certified), **empirical** (fixed seed, scoped)।
- Scale ও seeds মনে রাখুন: 3,000 / 2,500 / 75,000 / 6,000 shot, 21 candidates, seeds 20261224 ও 777।

---

## স্লাইড ৬ — V. Theoretical Results and Analysis: Decision-Rule Optimality (তাত্ত্বিক ফল: কোন নিয়ম কখন সেরা)

**সময়:** ~২:২৫

### যা বলবেন

> এবার theory। প্রতিটি decoder একটি logical class c-hat দেয় F₂¹²-এ, কিন্তু decoder-এর প্রমাণ থেকে এই সিদ্ধান্ত নেওয়ার তিনটি উপায়।
>
> **Rule A — physical candidate:** GE-filled BP-র hard decision-কে logical class-এ রূপান্তর করে। এটি physical representative loss-এর জন্য optimal — অর্থাৎ error estimate-টা নিজে সঠিক কি না; কিন্তু degeneracy উপেক্ষা করে — একই logical class-এ অনেক আলাদা physical error থাকতে পারে।
>
> **Rule B — marginal:** প্রতিটি logical bit আলাদাভাবে দেখে; bit j = 1 যদি syndrome দেওয়া থাকলে Pr(c_j = 1 | s) > 1/2 হয়। expected wrong logicals হলো প্রতিটি coordinate-এর যোগফল, তাই সমস্যাটা আলাদা আলাদা ভাগে ভাগ হয়ে যায়; ফলে Rule B expected wrong logicals-এর জন্য Bayes-optimal।
>
> **Rule C — joint class MAP:** যে logical class-এর joint posterior সবচেয়ে বেশি, সেটাই বাছে। এটি block loss-এর জন্য Bayes-optimal; আমরা OSD list-এর candidate-দের posterior logical class অনুযায়ী যোগ করে এটি বাস্তবায়ন করি।
>
> Rule A আর C কেন আলাদা হতে পারে? ছোট উদাহরণ: একটি logical qubit, p = 0.3; class 0-এ একটি weight-1 error, class 1-এ তিনটি weight-2 error। class 1-এর posterior ratio = 3p/(1−p) = 1.29 > 1, তাই Rule C class 1 বাছে; physical MAP বাছে class 0-এর একমাত্র weight-1 error।
>
> দুটি সতর্কতা। এক, optimality theorem exact posterior ধরে নেয়; বাস্তবে আমরা BP/OSD approximation ব্যবহার করি, তাই approximation quality সীমাবদ্ধতা হতে পারে — Rule B-তে সেটাই দেখবেন। দুই, `JasmineQEC` Lean library শুধু algebraic স্তর যাচাই করে — GF(2), Hamming(7,4,3), sound/complete checker, CSS/Steane, BB orthogonality — কোনো `sorry` বা extra axiom ছাড়া; এটি noise, posterior, statistics, rank বা distance formalise করে না।

### Key takeaways

- **Rule A = physical candidate**; physical loss-এর জন্য, degeneracy দেখে না।
- **Rule B = marginal**; expected wrong logicals-এর জন্য Bayes-optimal (exact posterior হলে)।
- **Rule C = joint class MAP**; block loss-এর জন্য Bayes-optimal; degeneracy-র কারণেই A ≠ C হতে পারে।
- Theorem exact posterior-এর উপর নির্ভরশীল; বাস্তবে BP/OSD approximation-ই সীমাবদ্ধ; JasmineQEC শুধু algebraic layer যাচাই করে।

---

## স্লাইড ৭ — V-A. Experimental Results and Analysis: Failure Bursts (একসাথে অনেক logical ভুল)

**সময়:** ~২:০০

### যা বলবেন

> RQ1: failure কি burst আকারে ঘটে? মূল ফল BB144, p = 0.03-এ। Mean pairwise lift 78.6 — স্বাধীন হলে এটি 1 হতো। দুটি বা তার বেশি logical ভুল হওয়ার সম্ভাবনা 1.28%, independence null-এ যা 0.21% — প্রায় ছয় গুণ বেশি। একটি failed sector-এ গড়ে প্রায় 4.7টি logical ভুল, আর observed tail নয়টি পর্যন্ত যায়।
>
> প্রথম চিত্রে burst distribution independence null-এর সাথে তুলনা করা হয়েছে। দ্বিতীয় চিত্রে decomposition — এটাই mechanism বলে দেয়: 96.9% double failure আসে সেই 1.9% shot থেকে যেখানে BP converge করে না। p = 0.05-এও একই: 95.2% double আসে 10.4% unconverged shot থেকে। বড় 75,000-shot run — 30টি converged double event জমাতে যে পরিমাণ shot দরকার — সেখানে unconverged share 96.7%।
>
> সতর্কতা: converged shot-ও একসাথে ব্যর্থ হতে পারে — ওই 75,000-shot run-এ p = 0.03-এ 35টি converged failure-এর 32টিই multi-logical — কিন্তু failure কত ঘন ঘন ঘটবে তা মূলত unconvergence-ই ঠিক করে।
>
> ফলটি মজবুত: GL(12,F) দিয়ে label মিশিয়ে দিলেও mean lift 71.4, double-failure rate 1.40%; আরেকটি held-out seed-ও একই বলে। overlap-ভিত্তিক geometry predictor held-out transfer-এ ব্যর্থ (R² = −16.6 ও −70.6), তাই বাদ দিয়েছি। OSD rescue p = 0.03-এ 50.7% ও p = 0.05-এ 33.8% GE-failed unconverged shot বাঁচায়; তবু 92–100% double-ই unconverged-origin। অর্থাৎ escalation ক্ষতি কমায়, কিন্তু burst mechanism মুছে ফেলে না।

### Key takeaways

- BB144 p = 0.03: **lift 78.6**, P(M ≥ 2) **1.28% vs 0.21%** (~৬ গুণ), গড়ে ~4.7টি wrong logicals।
- **96.9% ডাবল আসে ১.৯% unconverged shot থেকে**; 75k-shot-এ 96.7%; p = 0.05-এ 95.2%/10.4%।
- Converged failure-ও multi-logical হতে পারে; unconvergence মূলত failure-এর frequency ঠিক করে।
- GL mixing ও holdout-এ ফল টেকে; overlap predictor ব্যর্থ; OSD rescue 50.7%/33.8%, তবু 92–100% double unconverged-origin।

---

## স্লাইড ৮ — V-B. Experimental Results and Analysis: Rule C Evaluation (Rule C-র মূল্যায়ন)

**সময়:** ~১:৪০

### যা বলবেন

> RQ2: Rule A-র চেয়ে ভালো করা যায় কি? চিত্রে BB144-এ block failure দেখা যাচ্ছে main scale-এর দশ গুণে — 6,000 shot/point, 21-candidate OSD list। Rule A থেকে joint-class Rule C-তে গেলে block failure: p = 0.03-এ 0.0165 → 0.0137; p = 0.05-এ 0.0990 → 0.0877; p = 0.07-এ 0.3462 → 0.3332।
>
> McNemar test-এ প্রতিটি point-এই significant, সবচেয়ে ছোট p-value প্রায় 1.5 × 10⁻⁵। সব point একসাথে করলে C-এর পক্ষে 169টি discordant pair, A-র পক্ষে মাত্র 6টি; pooled p ≈ 1.6 × 10⁻⁴²।
>
> ডান দিকের curve-এ p = 0.05-এ candidate budget: 1 candidate-এ 0.0990, 4-এ 0.0942, 6-এ 0.0922, 11-এ 0.0895, 21-এ 0.0877 — একটানা কমছে। 1-candidate point Rule A-কে হুবহু reproduce করে — ভালো implementation check।
>
> দুটি সৎ কথা: এক, absolute gain ছোট; সবচেয়ে বড় সুবিধা তবু hard shot-এর posterior থেকে আসে। দুই, Rule B expected wrong logicals-এ Rule A-কে হারাতে পারেনি। এটা Theorem B-র বিপরীত নয়: theorem exact posterior নিয়ে, আর এখানে factorised BP marginal approximation-ই বাধা, theorem নয়।

### Key takeaways

- Rule C ছোট কিন্তু ধারাবাহিক block-failure gain দেয়: **0.0165→0.0137, 0.0990→0.0877, 0.3462→0.3332**।
- McNemar প্রতিটি point-এ significant; pooled **b = 169 vs c = 6, p ≈ 1.6 × 10⁻⁴²**।
- Candidate budget বাড়ালে ফল monotone ভালো হয়; 1 candidate = Rule A (sanity check)।
- Absolute gain ছোট; Rule B-র সীমা theorem-এ নয়, BP marginal approximation-এ।

---

## স্লাইড ৯ — V-C. Experimental Results and Analysis: Calibration and Escalation (posterior-এর নির্ভরযোগ্যতা ও বাছাই করে OSD চালানো)

**সময়:** ~১:৪০

### যা বলবেন

> RQ3: posterior-কে ভরসা করা যায় কি না, যাতে decoding effort selective-ভাবে খরচ করা যায়? BB144-এ Rule B-র per-logical posterior ভালোভাবে calibrated এবং failure সম্পর্কে খুব ভালো predictor। ECE/AUC: p = 0.03-এ 0.002/0.993; p = 0.05-এ 0.004/0.966; p = 0.07-এ 0.009/0.900। মানে এই routing regime-এ predicted 90% probability আসলে প্রায় 10% ক্ষেত্রে ভুল — reliability diagram-এ সেটাই দেখা যায়। BB72-তে p = 0.03-এ calibration দুর্বল, 0.011/0.795 — যেমন আছে তেমনই রিপোর্ট করেছি।
>
> টেবিলে তিনটি policy: P0 — সবসময় GE; P1 — সবসময় OSD-0; P2 — OSD-0 শুধু BP-unconverged shot-এ। P2 প্রতিটি point-এ block failure ও expected wrong logicals দুটোতেই P1-এর সমান, অথচ escalation লাগে মাত্র: p = 0.03-এ 1.8%, p = 0.05-এ 10.1%, p = 0.07-এ 33.1% shot-এ। logical-level policy P3 p = 0.05-এ expected wrong-এ সমান (0.307 বনাম 0.333), কিন্তু তার subproblem-এর আকার গড়ে 144-এর মধ্যে প্রায় 95 variable — তাই এটি এখনও সত্যিকারের local solver নয়।
>
> শেষে remedy bound: OSD p = 0.03 ও 0.05-এ 50.7% ও 33.8% GE failure বাঁচায়, তবু 92–100% double unconverged-origin; escalation ক্ষতি কমায়, burst মুছে ফেলে না।

### Key takeaways

- BB144 posterior calibration খুব ভালো (**ECE ≤ 0.009, AUC ≥ 0.90**); BB72 দুর্বল (0.011/0.795) — সৎভাবে রিপোর্ট করা হয়েছে।
- **P2 (OSD শুধু BP non-converged shot-এ) = always-OSD P1**, খরচ মাত্র **1.8% / 10.1% / 33.1%** (p = 0.03 / 0.05 / 0.07)।
- P3 এখনও truly local নয় (~95/144 variable)।
- Escalation damage কমায়, কিন্তু burst mechanism চলে যায় না (92–100% double unconverged-origin)।

---

## স্লাইড ১০ — V-D. Experimental Results and Analysis: Repeated Rounds (একাধিক syndrome round)

**সময়:** ~১:১৫

### যা বলবেন

> RQ4: repeated round-এ এই structure টেকে? আমরা সচেতনভাবে একটি space–time phenomenological proxy ব্যবহার করেছি: BB144-এ 4 round, BB72-তে 6 round; প্রতি round-এ নতুন data error rate p_d, measurement flip rate p_m; আর consecutive measurement difference থেকে detector বানানো।
>
> ফল প্রত্যাশিতভাবেই খারাপের দিকে যায়। BB144-এ 4 round: p_d = p_m 0.01 থেকে 0.02 হলে accumulated block failure 0.0775 → 0.2683, আর BP convergence 0.917 → 0.720। lower point-এ mean lift 13.8। BB72-তে 6 round: block failure 0.0437 → 0.1956, convergence 0.954 → 0.821, mean lift 24.0। অর্থাৎ joint failure structure থেকে যায়, আর BP কম নির্ভরযোগ্য হয়ে পড়ে।
>
> Scope-টা স্পষ্ট বলা দরকার: এটি circuit-level result নয়। hook error বা correlated circuit fault আমরা simulate করিনি; Stim detector error model দিয়ে সেগুলো future work — এই সংখ্যা থেকে কোনো circuit-level দাবি করা হয় না।

### Key takeaways

- Repeated noisy round-এর proxy: **BB144 R = 4, BB72 R = 6**; p_d, p_m ও detector differences।
- BB144: block **0.0775→0.2683**, convergence **0.917→0.720**, lift 13.8।
- BB72: block **0.0437→0.1956**, convergence **0.954→0.821**, lift 24.0।
- এটি phenomenological proxy, **circuit-level নয়**; Stim DEM ও hook error future work।

---

## স্লাইড ১১ — VI. Conclusion and Future Work (উপসংহার ও ভবিষ্যৎ কাজ)

**সময়:** ~১:৪৫

### যা বলবেন

> শেষ কথা: থিসিসের চারটি উত্তর।
>
> এক, burst বাস্তব, এবং বেশিরভাগই decoder-made: BB144-এ p = 0.03-এ 96.9% double failure আসে 1.9% unconverged shot থেকে; তাই independence ধরে হিসাব নিরাপদ নয়।
>
> দুই, কোন rule optimal তা loss-এর উপর নির্ভর করে: Rule B expected wrong logicals-এ Bayes-optimal, Rule C block loss-এ; Rule C-র gain ছোট কিন্তু পরিসংখ্যানগতভাবে প্রতিষ্ঠিত — 10× scale-এ pooled p ≈ 1.6 × 10⁻⁴²।
>
> তিন, calibration সস্তা shot-level routing সমর্থন করে: BP non-convergence-এ escalate করলে always-OSD-র সমান ফল মেলে, শুধু 1.8% ও 10.1% (p = 0.03 ও 0.05) এবং 33.1% (p = 0.07) shot-এ।
>
> চার, noisy-round proxy-তেও burst থেকে যায়, আর `JasmineQEC` GF(2), Hamming, checker, CSS আর BB algebra machine-check করে — কোনো `sorry` বা extra axiom ছাড়া; তবে noise, rank বা distance নয়।
>
> এর থেকে পরবর্তী কাজ: Stim detector error model দিয়ে circuit-level validation, hook error ও correlated fault সহ; canonical basis এবং reference `ldpc` BP+OSD/LSD-র সাথে matched budget ও latency-এ তুলনা; সত্যিকারের local selective solver — সর্বোচ্চ 40% subproblem size-এ 90% OSD gain, নয়তো সৎভাবে negative ফল; আর Lean-এ rank/k, logical quotient/dual ও small-k decoding specification যোগ করা।

### Key takeaways

- **RQ1:** bursts বাস্তব, মূলত decoder-made — 96.9% double আসে 1.9% unconverged shot থেকে।
- **RQ2:** loss-অনুযায়ী rule — B for expected wrong, C for block loss (gain ছোট, pooled p ≈ 1.6 × 10⁻⁴²)।
- **RQ3:** calibration দিয়ে সস্তা routing — P2 = P1, escalation 1.8% / 10.1% / 33.1%।
- **RQ4 ও Lean:** proxy-তে burst টেকে; JasmineQEC algebraic layer যাচাই করে (noise, rank, distance নয়)।
- **Future work:** circuit-level validation, canonical/reference decoder comparison, truly local solver (≤40% size, ≥90% gain বা honest negative), Lean extension।

---

## স্লাইড ১২ — References and Acknowledgements (তথ্যসূত্র ও কৃতজ্ঞতা)

**সময়:** ~০:৩০

### যা বলবেন

> এই দশটি নির্বাচিত reference-ই আমার কাজের ভিত্তি — qLDPC কোড, practical decoder, আর calibration ও formal method-এর টুল। সম্পূর্ণ bibliography থিসিসে আছে। আমি আন্তরিকভাবে ধন্যবাদ জানাই আমার supervisor ড. সোমদীপ সিংহকে, Vidyasagar University-র Department of Computer Science-কে, এবং examination board-কে তাঁদের সময়ের জন্য।
>
> ধন্যবাদ — আপনার প্রশ্ন থাকলে শুনতে পেরে ভালো লাগবে।

### Key takeaways

- ১০টি selected reference; পূর্ণ তালিকা থিসিসে।
- supervisor, department ও board-কে ধন্যবাদ; তারপর প্রশ্নোত্তর (Q&A)।

---

## উপস্থাপনের আগে তিনটি ছোট সতর্কতা

1. **স্লাইড ৮:** স্লাইডে `p ≤ 1.5 × 10⁻⁵` লেখা; আসলে সবচেয়ে ছোট McNemar p-value প্রায় `1.53 × 10⁻⁵`। বলার সময় “প্রায় 1.5 × 10⁻⁵” বলুন; চাইলে স্লাইডে `p ≤ 1.6 × 10⁻⁵` করে নিন।
2. **স্লাইড ৯ ও ১১:** “1.8–10.1%” শুধু p = 0.03 ও 0.05-এর জন্য; p = 0.07-এ escalation 33.1%। বাংলা স্ক্রিপ্টে তিনটিই বলা আছে। স্লাইডেও “(33.1% at p = 0.07)” যোগ করলে ভালো।
3. **স্লাইড ১০:** স্লাইডে mean lift 13.8; ডেটায় 13.745, যা এক দশমিকে 13.7 হয়। বলার সময় 13.8 বললেই চলবে, বা স্লাইড ঠিক করে 13.7 করে নিতে পারেন।
