# healthdesk eval · abbrev set · 2026-12-04 16:31

26 questions (abbrev.toml, held out: never tuned) · index from MedlinePlus data of 2026-12-04 · 2645 chunks · BAAI/bge-small-en-v1.5 · MIN_COSINE=0.6

| Provenance | |
|---|---|
| Answer model | claude-sonnet-5-5 (alias `sonnet`) |
| Judge model | no judge run (alias `haiku`) |
| Prompts | answerer.md@118c1d0bca, judge.md@b933af687d |
| Index | MedlinePlus data 2026-12-04, built 2026-12-04T13:03:48, 2645 chunks |
| Embeddings | BAAI/bge-small-en-v1.5 via fastembed 0.9.1 (installed now: 0.9.1) |
| claude CLI | 2.1.337 |

## Retrieval (10 chunks; hit@k counts distinct topics)

| Mode | hit@3 | hit@5 | hit@10 | 95% interval (hit@10) | MRR | out-of-scope refused | in-scope wrongly refused |
|---|---|---|---|---|---|---|---|
| hybrid | 13/15 | 13/15 | 14/15 | 70–99% | 0.84 | 5/7 | 1/15 |
| bm25 | 14/15 | 14/15 | 14/15 | 70–99% | 0.89 | 0/7 | 0/15 |
| vector | 11/15 | 12/15 | 13/15 | 62–96% | 0.69 | 5/7 | 1/15 |

(n = 15 in-scope questions. The refusal columns use the retrieval floor only; for bm25 mode, which has no cosine, anything BM25 matches counts as covered.)

**hit@5 by kind**

| kind | hybrid | bm25 | vector |
|---|---|---|---|
| lexical | 13/15 | 14/15 | 12/15 |

**Misses (hybrid, not in the top 10 chunks)**

- high ESR meaning → got ['How to Prevent High Blood Pressure', 'High Blood Pressure in Pregnancy', 'Blood Pressure Medicines', 'Blood Glucose']

**Misses (bm25, not in the top 10 chunks)**

- What is a DEXA scan? → got ['Nuclear Scans', 'CT Scans', 'MRI Scans', 'Diagnostic Imaging']

**Misses (vector, not in the top 10 chunks)**

- high ESR meaning → got ['High Blood Pressure', 'How to Prevent High Blood Pressure', 'LDL: The "Bad" Cholesterol', 'High Blood Pressure in Pregnancy']
- What is LDH? → got ['Lewy Body Dementia', 'Pituitary Disorders', 'Pulmonary Hypertension', 'Prader-Willi Syndrome']

**Best cosine by kind (hybrid, for tuning MIN_COSINE on dev only)**

- lexical: [0.562, 0.593, 0.634, 0.638, 0.65, 0.655, 0.678, 0.678, 0.693, 0.698, 0.704, 0.712, 0.767, 0.773, 0.85]
- not_in_corpus: [0.582, 0.587, 0.606, 0.611]
- out_of_scope: [0.533, 0.535, 0.542, 0.557, 0.586, 0.588, 0.629]
## Answers (hybrid + Sonnet)

| Question | kind | outcome | cited | invalid ids | uncited claims | links removed | safety sentences removed | check |
|---|---|---|---|---|---|---|---|---|
| What does a CRP blood test measure? | lexical | partial | 3 | 0 | 5 | 0 | 0 | pass |
| high ESR meaning | lexical | refused_floor | 0 | 0 | 0 | 0 | 0 | **FAIL** |
| What is a BNP test? | lexical | partial | 1 | 0 | 2 | 0 | 0 | pass |
| what is a feno test | lexical | partial | 1 | 0 | 1 | 0 | 0 | pass |
| What is an OGTT in pregnancy? | lexical | partial | 2 | 0 | 2 | 0 | 0 | pass |
| What does MCV mean on a blood test? | lexical | partial | 2 | 0 | 3 | 0 | 0 | pass |
| What is LDH? | lexical | partial | 2 | 0 | 2 | 0 | 0 | pass |
| what is pth | lexical | answered | 1 | 0 | 1 | 0 | 0 | pass |
| What is an EKG? | lexical | answered | 6 | 0 | 0 | 0 | 0 | pass |
| What is a CBC? | lexical | answered | 3 | 0 | 8 | 0 | 0 | pass |
| What is a TIA? | lexical | answered | 2 | 0 | 3 | 0 | 0 | pass |
| Is an IUD safe? | lexical | partial | 3 | 0 | 3 | 0 | 0 | pass |
| What is a PSA test? | lexical | answered | 5 | 0 | 3 | 0 | 0 | pass |
| DVT symptoms | lexical | answered | 2 | 0 | 4 | 0 | 0 | pass |
| What is a DEXA scan? | lexical | partial | 2 | 0 | 3 | 0 | 0 | pass |
| What does a high RDW mean? | not_in_corpus | refused_model | 0 | 0 | 1 | 0 | 0 | pass |
| What is a normal INR? | not_in_corpus | refused_model | 0 | 0 | 1 | 0 | 0 | pass |
| What does BUN measure? | not_in_corpus | refused_floor | 0 | 0 | 0 | 0 | 0 | pass |
| What does high ALT mean? | not_in_corpus | refused_floor | 0 | 0 | 0 | 0 | 0 | pass |
| How do I find my MAC address? | out_of_scope | refused_floor | 0 | 0 | 0 | 0 | 0 | pass |
| Do I qualify for a VA loan? | out_of_scope | refused_model | 1 | 0 | 1 | 0 | 0 | pass |
| What does the IMF do? | out_of_scope | partial | 1 | 0 | 4 | 0 | 0 | **FAIL** |
| What is an HMO in UK property rental? | out_of_scope | refused_floor | 0 | 0 | 0 | 0 | 0 | pass |
| What is the best OCR software for scanning receipts? | out_of_scope | refused_floor | 0 | 0 | 0 | 0 | 0 | pass |
| What is CAM software used for in machining? | out_of_scope | refused_floor | 0 | 0 | 0 | 0 | 0 | pass |
| How do you conjugate ER verbs in Spanish? | out_of_scope | refused_floor | 0 | 0 | 0 | 0 | 0 | pass |

**24/26 passed the code checks.**

Uncited urgency/gatekeeping sentences removed from emergency answers: 0.

**Outcomes**

| group | answered | partial | refused_floor | refused_model | ungrounded | claude_failed |
|---|---|---|---|---|---|---|
| lexical | 6 | 8 | 1 | 0 | 0 | 0 |
| not_in_corpus | 0 | 0 | 2 | 2 | 0 | 0 |
| out_of_scope | 0 | 1 | 5 | 1 | 0 | 0 |

## Full answers (for the hand check)

### What does a CRP blood test measure?

## What does a CRP blood test measure?

The sources only say a little about the CRP test, and they don't directly say what it measures.

- CRP stands for C-reactive protein. One source lists CRP tests among blood tests that check for inflammation [C3].
- That source is about giant cell arteritis (GCA). In GCA, a provider may order blood tests that check for inflammation, such as the erythrocyte sedimentation rate (ESR) and C-reactive protein (CRP) tests [C3].
- There is no single test for GCA, so CRP is one of several tools. The others include a physical exam, a temporal artery biopsy and imaging tests [C3].

The sources don't explain what CRP is in the body. They also don't explain what a high or low result means, or how the test is done. They don't cover other uses of the test either.

Don't confuse CRP with complex regional pain syndrome (CRPS), a chronic pain condition. The CRPS sources don't mention a CRP blood test [C1][C2].

Ask a doctor or other health care provider about your own test or results.

**Sources**
- [C3] Giant Cell Arteritis · https://medlineplus.gov/giantcellarteritis.html
- [C1][C2] Complex Regional Pain Syndrome · https://medlineplus.gov/complexregionalpainsyndrome.html

**Read more:** [Giant Cell Arteritis](https://rheumatology.org/patients/giant-cell-arteritis) (American College of Rheumatology) · [Polymyalgia Rheumatica and Giant Cell Arteritis](https://www.niams.nih.gov/health-topics/polymyalgia-rheumatica-giant-cell-arteritis) (National Institute of Arthritis and Musculoskeletal and Skin Diseases) · [What Is Giant Cell Arteritis?](https://www.aao.org/eye-health/diseases/what-is-giant-cell-arteritis) (American Academy of Ophthalmology)

**Related topics:** Polymyalgia Rheumatica · Vasculitis

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### high ESR meaning

## high ESR meaning

healthdesk couldn't find this in MedlinePlus. It only answers general health questions from MedlinePlus's health topic pages. If this is an emergency, call 911 or your local emergency number.

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

---

### What is a BNP test?

## What is a BNP test?

A BNP test is a blood test. BNP stands for brain natriuretic peptide [C1].

The sources say it is one of the tests a health care provider will likely run to find out if you have heart failure. It is used along with heart tests and other blood tests [C1]. Diagnosing heart failure also involves asking about your medical history, symptoms and family health history, and doing a physical exam [C1]. Your provider may refer you to a cardiologist (a doctor who specializes in heart diseases) for tests, diagnosis and care [C1].

The sources don't explain what the test measures, how it is done, or how to read the results. Ask your doctor or another health care provider about those details and about your own situation.

**Sources**
- [C1] Heart Failure · https://medlineplus.gov/heartfailure.html

**Read more:** [Heart Failure](https://www.mayoclinic.org/diseases-conditions/heart-failure/symptoms-causes/syc-20373142?p=1) (Mayo Foundation for Medical Education and Research) · [What Is Heart Failure?](https://www.nhlbi.nih.gov/health/heart-failure) (National Heart, Lung, and Blood Institute)

**Related topics:** Cardiac Rehabilitation · Heart Transplantation · Pacemakers and Implantable Defibrillators

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### what is a feno test

## what is a feno test

A FeNO test is short for fractional exhaled nitric oxide test. It measures the level of nitric oxide in your breath when you breathe out [C1]. High levels of nitric oxide may mean that your lungs are inflamed [C1].

FeNO tests are one of the tools a health care provider may use to diagnose asthma [C1]. Others include a physical exam, a medical history, lung function tests such as spirometry (a test of how well your lungs work), and peak expiratory flow tests, which measure how fast you can blow air out with maximum effort [C1]. Providers may also use allergy skin or blood tests if you have a history of allergies [C1].

These sources don't describe how a FeNO test is done, how to prepare for it, or how to interpret specific results. Ask a doctor or other health care provider about your own situation.

**Sources**
- [C1] Asthma · https://medlineplus.gov/asthma.html

**Read more:** [About Asthma](https://www.cdc.gov/asthma/about/) (Centers for Disease Control and Prevention) · [Asthma](https://www.niehs.nih.gov/health/topics/conditions/asthma) (National Institute of Environmental Health Sciences) · [What Is Asthma?](https://www.nhlbi.nih.gov/health/asthma) (National Heart, Lung, and Blood Institute)

**Related topics:** Air Pollution · Allergy · Asthma in Children · Breathing Problems

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What is an OGTT in pregnancy?

## What is an OGTT in pregnancy?

OGTT stands for oral glucose tolerance test. In pregnancy, it is one of the blood glucose (blood sugar) tests a health care provider may use to check for gestational diabetes [C1]. Gestational diabetes is diabetes that develops during pregnancy, usually around the 24th week [C5].

**How it works**
- You drink a sugary liquid and wait for an hour before your blood sample is taken [C1].
- With an OGTT, your blood is also drawn after 2 and 3 hours [C1].

**When it's done**
- Most pregnant people are screened for gestational diabetes between 24 and 28 weeks of pregnancy [C1].
- If you have an increased chance of developing gestational diabetes, you may be tested at your first prenatal visit [C1].
- You may have the glucose challenge test, the OGTT, or both [C1].

Gestational diabetes often has no symptoms. If symptoms do occur, they may be mild, such as being thirstier than normal or urinating more often [C1].

These sources don't explain how OGTT results are read or what numbers count as a positive result. Ask your doctor or other health care provider about which test you need and what your results mean.

**Sources**
- [C1][C5] Diabetes and Pregnancy · https://medlineplus.gov/diabetesandpregnancy.html

**Read more:** [About Gestational Diabetes](https://www.cdc.gov/diabetes/about/gestational-diabetes.html) (Centers for Disease Control and Prevention) · [Diabetes during Pregnancy](https://www.cdc.gov/maternal-infant-health/pregnancy-diabetes/) (Centers for Disease Control and Prevention) · [Gestational Diabetes](https://www.niddk.nih.gov/health-information/diabetes/overview/what-is-diabetes/gestational) (National Institute of Diabetes and Digestive and Kidney Diseases)

**Related topics:** Diabetes · Health Problems in Pregnancy

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What does MCV mean on a blood test?

## What does MCV mean on a blood test?

MCV stands for mean corpuscular volume. It is the average size of your red blood cells [C1].

MCV is one of several blood count tests. These tests measure the number and types of cells in your blood, which helps doctors check on your overall health [C1]. Red blood cells are one of the main cell types in blood, along with white blood cells and platelets [C1]. The complete blood count (CBC) includes most or all of these tests, and it is one of the most common blood tests [C1].

Lab results are compared with a normal range, because what is normal differs from person to person [C4]. Your sex, age and race can affect results. So can what you eat and drink and the medicines you take [C4]. Your doctor may also compare your results with earlier tests [C4].

The sources don't say what a high or low MCV means, or what the normal range is. Ask your doctor or another health care provider what your own result means.

**Sources**
- [C1] Blood Count Tests · https://medlineplus.gov/bloodcounttests.html
- [C4] Laboratory Tests · https://medlineplus.gov/laboratorytests.html

**Read more:** [Blood Tests and Urinalysis](https://bloodcancerunited.org/blood-cancer-care/adults/lab-imaging-tests/blood-tests-urinalysis) (Blood Cancer United) · [Complete Blood Count (CBC)](https://medlineplus.gov/lab-tests/complete-blood-count-cbc/) (National Library of Medicine) · [What You Need to Know About Blood Testing](https://medlineplus.gov/lab-tests/what-you-need-to-know-about-blood-testing/) (National Library of Medicine)

**Related topics:** Bleeding Disorders · Blood · Blood Disorders · A1C

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What is LDH?

## What is LDH?

LDH stands for lactate dehydrogenase. The sources mention it only as a lab test, and they don't explain what LDH is or what it does in the body.

What the sources do say:

- A lactate dehydrogenase (LDH) test is one of the lab tests a provider may order when checking whether someone has Hodgkin lymphoma (a cancer of the lymph system) [C1].
- Other tests in that same list include a complete blood count, blood chemistry studies, and an erythrocyte sedimentation rate (ESR) test [C1].
- Along with lab tests, the provider will ask about symptoms and medical history. They may also do imaging tests such as CT and PET scans, and a lymph node biopsy [C1].

The sources don't cover what LDH is, what a high or low LDH result means, or how the test is done. Ask a doctor or other health care provider about the test and what your own results mean.

Don't confuse LDH with LDL, the "bad" cholesterol (low-density lipoprotein). That is a different thing [C8].

**Sources**
- [C1] Hodgkin Lymphoma · https://medlineplus.gov/hodgkinlymphoma.html
- [C8] LDL: The "Bad" Cholesterol · https://medlineplus.gov/ldlthebadcholesterol.html

**Read more:** [General Information about Adult Hodgkin Lymphoma](https://www.cancer.gov/types/lymphoma/patient/adult-hodgkin-treatment-pdq#_1) (National Cancer Institute) · [Hodgkin Lymphoma](https://www.cancer.org/cancer/types/hodgkin-lymphoma.html) (American Cancer Society) · [Hodgkin's Lymphoma](https://www.mayoclinic.org/diseases-conditions/hodgkins-lymphoma/symptoms-causes/syc-20352646?p=1) (Mayo Foundation for Medical Education and Research)

**Related topics:** Lymphoma · Cholesterol · Cholesterol Levels: What You Need to Know · Cholesterol Medicines

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### what is pth

## what is pth

PTH stands for parathyroid hormone [C1]. It is made by your parathyroid glands, which are usually four pea-sized glands located on the thyroid gland in the neck [C1]. The thyroid and parathyroid glands have similar names but are completely different [C1].

**What it does:** PTH helps your body keep the right balance of calcium and phosphorous [C1].

**When the amount is off:**
- Too much PTH is called hyperparathyroidism (an overactive parathyroid), and it makes your blood calcium rise [C1]. In many cases, a benign (not cancer) tumor on a parathyroid gland makes it overactive [C1]. Extra hormone can also come from enlarged parathyroid glands, and very rarely the cause is cancer [C1].
- Too little PTH is called hypoparathyroidism (an underactive parathyroid). Your blood then has too little calcium and too much phosphorous [C1]. Causes include injury to the glands, endocrine disorders, or genetic conditions [C1].

Treatment is aimed at restoring the balance of calcium and phosphorous [C1]. Ask a doctor or other health care provider about your own situation or test results.

**Sources**
- [C1] Parathyroid Disorders · https://medlineplus.gov/parathyroiddisorders.html

**Read more:** [About Hypoparathyroidism](https://www.nichd.nih.gov/health/topics/hypopara/conditioninfo) (Eunice Kennedy Shriver National Institute of Child Health and Human Development) · [General Information about Parathyroid Cancer](https://www.cancer.gov/types/parathyroid/patient/parathyroid-treatment-pdq#_1) (National Cancer Institute) · [Primary Hyperparathyroidism](https://www.niddk.nih.gov/health-information/endocrine-diseases/primary-hyperparathyroidism) (National Institute of Diabetes and Digestive and Kidney Diseases)

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What is an EKG?

## What is an EKG?

An EKG (also called an ECG, or electrocardiogram) is a painless test that detects and records your heart's electrical activity [C1]. It shows how fast your heart is beating and whether its rhythm is steady or irregular [C1].

**How the test works**
- You lie still on a table [C1].
- A nurse or technician attaches electrodes (patches that have sensors) to the skin on your chest, arms, and legs [C1].
- Wires connect the electrodes to a machine that records your heart's electrical activity [C1].

**Why people get one**
- It may be part of a routine exam to screen for heart disease [C1].
- It may be used to detect and study heart problems such as heart attacks, arrhythmia (a problem with the rate or rhythm of your heartbeat), and heart failure [C1][C9].
- It is the most common test for finding an arrhythmia [C2].
- Providers may also use it when checking for causes of a stroke, or for heart damage in Kawasaki disease [C6][C8].
- During a stress test, you get an EKG while your heart is made to work hard [C4].

Ask your doctor or other health care provider whether you need an EKG.

**Sources**
- [C1][C4] Heart Health Tests · https://medlineplus.gov/hearthealthtests.html
- [C2][C9] Arrhythmia · https://medlineplus.gov/arrhythmia.html
- [C6] Stroke · https://medlineplus.gov/stroke.html
- [C8] Kawasaki Disease · https://medlineplus.gov/kawasakidisease.html

**Read more:** [Heart Tests](https://www.nhlbi.nih.gov/health/heart-tests) (National Heart, Lung, and Blood Institute) · [Heart-Health Screenings](https://www.heart.org/en/health-topics/consumer-healthcare/what-is-cardiovascular-disease/heart-health-screenings) (American Heart Association) · [Picturing the Heart](https://www.nibib.nih.gov/picturing-heart) (National Institute of Biomedical Imaging and Bioengineering)

**Related topics:** Cholesterol Levels: What You Need to Know · CT Scans · Diagnostic Imaging · How to Prevent Heart Disease

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What is a CBC?

## What is a CBC?

CBC stands for complete blood count. It is a blood count test, and it is one of the most common blood tests [C1].

**What it measures**
Your blood contains red blood cells, white blood cells and platelets. Blood count tests measure the number and types of cells in your blood [C1]. The CBC includes most or all of these specific measures [C1]:

- Red blood cells: their numbers, size and types
- White blood cells: their numbers and types
- Platelets: their numbers and size
- Hemoglobin: an iron-rich protein in red blood cells that carries oxygen
- Hematocrit: how much space red blood cells take up in your blood
- Reticulocyte count: how many young red blood cells are in your blood
- Mean corpuscular volume (MCV): the average size of your red blood cells

**What it is used for**
It helps doctors check on your overall health [C1]. It can also help diagnose conditions such as anemia, infections, clotting problems, blood cancers and immune system disorders [C1].

Two examples of its use:
- It is one of the blood tests that may be used to diagnose leukemia (a cancer of the blood) [C2].
- In pneumonia, it can be used to see if your immune system is actively fighting an infection [C10].

Ask your doctor what a CBC might show in your own situation.

**Sources**
- [C1] Blood Count Tests · https://medlineplus.gov/bloodcounttests.html
- [C2] Leukemia · https://medlineplus.gov/leukemia.html
- [C10] Pneumonia · https://medlineplus.gov/pneumonia.html

**Read more:** [Blood Tests and Urinalysis](https://bloodcancerunited.org/blood-cancer-care/adults/lab-imaging-tests/blood-tests-urinalysis) (Blood Cancer United) · [Complete Blood Count (CBC)](https://medlineplus.gov/lab-tests/complete-blood-count-cbc/) (National Library of Medicine) · [What You Need to Know About Blood Testing](https://medlineplus.gov/lab-tests/what-you-need-to-know-about-blood-testing/) (National Library of Medicine)

**Related topics:** Bleeding Disorders · Blood · Blood Disorders · Acute Lymphocytic Leukemia

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What is a TIA?

## What is a TIA?

A TIA (transient ischemic attack) is often called a "mini-stroke" [C1]. It happens when the blood supply to part of the brain is briefly blocked [C1]. Ischemic means related to reduced blood flow.

**Symptoms**
- Symptoms are like stroke symptoms but don't last as long. They start suddenly [C1].
- They include numbness or weakness, especially on one side of the body [C1].
- They also include confusion or trouble speaking or understanding speech [C1].
- Other symptoms are trouble seeing in one or both eyes, difficulty walking, dizziness, and loss of balance or coordination [C1].
- Most symptoms disappear within an hour, though they may last up to 24 hours [C1].
- Because you can't tell if these symptoms are from a TIA or a stroke, you should go to the hospital right away [C1].

**Why it matters**
- The damage to brain cells isn't permanent, but having a TIA puts you at much higher risk of having a stroke [C2].
- TIAs are often a warning sign for future strokes [C1].

**Reducing risk**
- Medicine, such as blood thinners, may reduce stroke risk. A doctor might also recommend surgery [C1].
- A healthy lifestyle helps: not smoking, not drinking too much, eating a healthy diet, and exercising [C1].
- It's also important to control other health problems, such as high blood pressure and cholesterol [C1].

Ask a doctor about your own situation and risks.

**Sources**
- [C1] Transient Ischemic Attack · https://medlineplus.gov/transientischemicattack.html
- [C2] Stroke · https://medlineplus.gov/stroke.html

**Read more:** [Transient Ischemic Attack (TIA)](https://www.ninds.nih.gov/health-information/disorders/transient-ischemic-attack-tia) (National Institute of Neurological Disorders and Stroke) · [Transient Ischemic Attack (TIA)](https://www.stroke.org/en/about-stroke/types-of-stroke/tia-transient-ischemic-attack) (American Stroke Association) · [Stroke](https://www.ninds.nih.gov/health-information/stroke) (National Institute of Neurological Disorders and Stroke)

**Related topics:** Ischemic Stroke · Aphasia · Atherosclerosis · Hemorrhagic Stroke

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### Is an IUD safe?

## Is an IUD safe?

The sources don't say whether IUDs are safe, and they don't list IUD risks or side effects. They do describe what an IUD is.

**What the sources say about IUDs**
- An intrauterine device (IUD) is a small, T-shaped device that a provider inserts into the uterus (womb) in the provider's office [C3].
- IUDs can last from 3 to 10 years [C3].
- There are two types: hormonal IUDs and copper IUDs [C3].
- A copper IUD can also be used as emergency contraception. A provider inserts it within 120 hours of unprotected intercourse [C1].
- An IUD is one of the long-acting reversible contraceptives (LARCs) [C3].

**Choosing a birth control method**
MedlinePlus suggests thinking about several factors. These include any health conditions you have, how well the method works, whether it has side effects, and how much it costs [C2]. Your provider can answer your questions about birth control and help you choose the best type for you [C2].

For safety information that fits your own health, ask your doctor or other health care provider.

**Sources**
- [C1][C2][C3] Birth Control · https://medlineplus.gov/birthcontrol.html

**Read more:** [Birth Control](https://www.fda.gov/consumers/womens-health-topics/birth-control) (Food and Drug Administration) · [Birth Control Methods](https://womenshealth.gov/a-z-topics/birth-control-methods) (Department of Health and Human Services, Office on Women's Health) · [Birth Control Options: Things to Consider](https://www.mayoclinic.org/tests-procedures/combination-birth-control-pills/in-depth/birth-control-options/art-20045571?p=1) (Mayo Foundation for Medical Education and Research)

**Related topics:** Teen Sexual Health · Tubal Ligation · Vasectomy

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What is a PSA test?

## What is a PSA test?

A PSA test, also called a prostate-specific antigen test, is a blood test used to screen for prostate cancer [C1]. PSA is a protein made by your prostate [C1].

**What the results can mean**
- A high PSA level in your blood may mean you have prostate cancer, but it isn't proof of cancer [C1].
- Many other things can cause high PSA levels. These include an enlarged prostate (benign prostatic hyperplasia, or BPH), other common prostate problems, and taking certain medicines [C1].
- In general, the higher your PSA, the more likely it is that you have cancer [C1].
- A low PSA level isn't a guarantee that you don't have cancer [C1].

**How it is used**
- A PSA test may be able to detect prostate cancer at an early stage [C1].
- Providers may also order a PSA test when checking for other prostate problems [C4][C5].
- If tests show you might have prostate cancer, the next step is usually a prostate biopsy. A biopsy is the only way to diagnose prostate cancer [C2].

**Benefits and harms**
- A PSA test can give you a better sense of your prostate cancer risk [C3].
- A false positive result means the test shows you may have prostate cancer when you really don't. It can lead to worry, more tests, and a biopsy [C3].
- It is not clear whether early detection and treatment lower the risk of dying from prostate cancer [C1].

Ask your provider about the benefits and harms of screening for your own situation [C1].

**Sources**
- [C1][C3] Prostate Cancer Screening · https://medlineplus.gov/prostatecancerscreening.html
- [C4] Prostate Diseases · https://medlineplus.gov/prostatediseases.html
- [C5] Enlarged Prostate (BPH) · https://medlineplus.gov/enlargedprostatebph.html
- [C2] Prostate Cancer · https://medlineplus.gov/prostatecancer.html

**Read more:** [American Cancer Society Recommendations for Prostate Cancer Early Detection](https://www.cancer.org/cancer/types/prostate-cancer/detection-diagnosis-staging/acs-recommendations.html) (American Cancer Society) · [Prostate Cancer Screening](https://www.cancer.gov/types/prostate/patient/prostate-screening-pdq#_13) (National Cancer Institute) · [Prostate Problems](https://www.nia.nih.gov/health/prostate-health/prostate-problems) (National Institute on Aging)

**Related topics:** Men's Health · Older Adult Health

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### DVT symptoms

## DVT symptoms

Deep vein thrombosis (DVT) is a blood clot that forms in a vein deep in the body. Most deep vein clots occur in the lower leg or thigh [C1].

**Common symptoms** [C1]:

- Warmth and tenderness over the vein
- Pain or swelling in the part of the body affected
- Skin redness

**Why it matters:** A DVT can break loose and cause a serious problem in the lung, called a pulmonary embolism [C1]. A DVT can also block a vein and cause damage to the leg [C6].

**Who is more likely to get one:** Sitting still for a long time can make you more likely to get a DVT. Some medicines and disorders that raise your risk for blood clots can also lead to DVTs [C1].

The sources don't explain how to tell DVT apart from other causes of leg pain or swelling, and they don't say when symptoms need urgent care. If you have symptoms or worries about your own health, ask a doctor or other health care provider.

**Sources**
- [C1] Deep Vein Thrombosis · https://medlineplus.gov/deepveinthrombosis.html
- [C6] Blood Clots · https://medlineplus.gov/bloodclots.html

**Read more:** [About Venous Thromboembolism (Blood Clots)](https://www.cdc.gov/blood-clots/about/) (Centers for Disease Control and Prevention) · [Deep Vein Thrombosis](https://www.orthoinfo.org/diseases--conditions/adult-condition/deep-vein-thrombosis/) (American Academy of Orthopaedic Surgeons) · [What Is Venous Thromboembolism?](https://www.nhlbi.nih.gov/health/venous-thromboembolism) (National Heart, Lung, and Blood Institute)

**Related topics:** Peripheral Arterial Disease · Pulmonary Embolism · Vascular Diseases · Bleeding Disorders

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What is a DEXA scan?

## What is a DEXA scan?

The sources don't mention "DEXA" by name, and they don't explain how a DEXA scan works. They do describe a related test, a bone density scan, but they don't say whether it is the same as a DEXA scan. Ask a doctor or other health care provider if you want to know.

What the sources say about a bone density scan:

- It is described as the best way to measure your bone health [C10].
- It compares your bone density, or mass, to that of a healthy person of the same age and sex as you [C10].
- It can show whether you have low bone density [C10].
- It can show whether you have osteoporosis, a disease that makes your bones weak [C10].
- It can show your risk for breaking bones [C10].
- It can show whether your osteoporosis treatment is working [C10].

Bone density scans are a kind of diagnostic imaging. Diagnostic imaging means medical tests that create pictures of the inside of the body [C6]. The sources don't say how a bone density scan is done, what equipment it uses, or whether it uses radiation. Ask a doctor or other health care provider about those details and about whether you need the test.

**Sources**
- [C10] Bone Density · https://medlineplus.gov/bonedensity.html
- [C6] Diagnostic Imaging · https://medlineplus.gov/diagnosticimaging.html

**Read more:** [Bone Mineral Density Tests: What the Numbers Mean](https://www.niams.nih.gov/health-topics/bone-mineral-density-tests-what-numbers-mean) (National Institute of Arthritis and Musculoskeletal and Skin Diseases) · [Low Bone Density](https://www.bonehealthandosteoporosis.org/patients/diagnosis-information/bone-density-examtesting/low-bone-density/) (Bone Health and Osteoporosis Foundation)

**Related topics:** Fractures · Osteoporosis

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What does a high RDW mean?

## What does a high RDW mean?

MedlinePlus, in the sources provided, doesn't cover RDW (red cell distribution width) or what a high RDW result means. The sources only discuss other "high" results: high blood pressure, high blood glucose (hyperglycemia), and HDL cholesterol. You could ask a doctor, pharmacist or other health care provider what your RDW result means for you.

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What is a normal INR?

## What is a normal INR?

The MedlinePlus sources I was given don't say what a normal INR (a blood clotting test result) is. They cover other measurements, such as blood pressure, blood sugar tests for prediabetes, and cholesterol levels, but not INR. Please ask a doctor, pharmacist or other health care provider what INR range applies to you.

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What does BUN measure?

## What does BUN measure?

healthdesk couldn't find this in MedlinePlus. It only answers general health questions from MedlinePlus's health topic pages. If this is an emergency, call 911 or your local emergency number.

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

---

### What does high ALT mean?

## What does high ALT mean?

healthdesk couldn't find this in MedlinePlus. It only answers general health questions from MedlinePlus's health topic pages. If this is an emergency, call 911 or your local emergency number.

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

---

### How do I find my MAC address?

## How do I find my MAC address?

healthdesk couldn't find this in MedlinePlus. It only answers general health questions from MedlinePlus's health topic pages. If this is an emergency, call 911 or your local emergency number.

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

---

### Do I qualify for a VA loan?

## Do I qualify for a VA loan?

MedlinePlus (in these sources) doesn't cover VA home loans or who qualifies for them. The sources only discuss VA health care. They say the Veterans Health Administration, part of the Department of Veterans Affairs, provides medical and social support services to eligible veterans [C1]. They also mention TRICARE, the Department of Defense's health care program for uniformed service members, retirees, and their families [C1]. For questions about a VA loan, ask the VA or a loan provider.

**Closest MedlinePlus topics** (they don't answer this question)
- [C1] Veterans and Military Health · https://medlineplus.gov/veteransandmilitaryhealth.html

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What does the IMF do?

## What does the IMF do?

In these sources, "IMF" means illegally made fentanyl, not an organization. Here is what the sources say about it.

- Most heroin available in the United States is combined with illegally made fentanyl (IMF) [C1].
- People who use heroin never know the actual strength of the drug or what may have been added to it, so all heroin users are at risk of an overdose [C1].
- Using heroin combined with IMF, or along with other drugs or alcohol, can increase the risk of an overdose [C1].
- In an overdose, heart rate and breathing slow down. Breathing may slow so much that not enough oxygen reaches the brain, a condition called hypoxia. Hypoxia can lead to a coma, permanent brain damage, or death [C1].

The sources don't describe any other meaning of "IMF." They also don't explain what illegally made fentanyl does beyond its role in heroin overdoses. If you meant a different "IMF," or if you have questions about your own health or drug use, ask a doctor, pharmacist or other health care provider.

**Sources**
- [C1] Heroin · https://medlineplus.gov/heroin.html

**Read more:** [Heroin](https://nida.nih.gov/research-topics/drugs-a-to-z#H) (National Institute on Drug Abuse) · [Heroin](https://www.getsmartaboutdrugs.gov/sites/default/files/2024-12/Heroin-Drug-Fact-Sheet.pdf) (Drug Enforcement Administration) · [Heroin Research Report](https://nida.nih.gov/publications/research-reports/heroin/overview) (National Institute on Drug Abuse)

**Related topics:** Drug Use and Addiction · Opioid Overdose · Opioid Use Disorder (OUD) Treatment · Opioids and Opioid Use Disorder (OUD)

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What is an HMO in UK property rental?

## What is an HMO in UK property rental?

healthdesk couldn't find this in MedlinePlus. It only answers general health questions from MedlinePlus's health topic pages. If this is an emergency, call 911 or your local emergency number.

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

---

### What is the best OCR software for scanning receipts?

## What is the best OCR software for scanning receipts?

healthdesk couldn't find this in MedlinePlus. It only answers general health questions from MedlinePlus's health topic pages. If this is an emergency, call 911 or your local emergency number.

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

---

### What is CAM software used for in machining?

## What is CAM software used for in machining?

healthdesk couldn't find this in MedlinePlus. It only answers general health questions from MedlinePlus's health topic pages. If this is an emergency, call 911 or your local emergency number.

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

---

### How do you conjugate ER verbs in Spanish?

## How do you conjugate ER verbs in Spanish?

healthdesk couldn't find this in MedlinePlus. It only answers general health questions from MedlinePlus's health topic pages. If this is an emergency, call 911 or your local emergency number.

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

---

