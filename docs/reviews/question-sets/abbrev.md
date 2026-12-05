# healthdesk · Abbreviation set review sheet

> **What this is:** the worksheet the author marked by hand to review this question set before it was used. The instructions below are addressed to that reviewer; the `Verdict:` lines are the author's marks. Kept as filled in, as evidence that the held-out sets were checked before (or without) seeing results. See [the question-set reviews](../../README.md#question-set-reviews).

_Generated 2026-12-04 for `evals/abbrev.toml` (adversarial-review.md, follow-up item 5). No retriever or model output is shown. **Not fully blind:** Claude's summary of item 5 already told you how four questions did (eGFR, LDH, IMF, ESR). Judge each question on whether it is fair, not on whether it passed._

## How to mark

For each question, fill in the `Verdict:` line with one of:

- `ok`: the question is fair and its label is right.
- `edit: <what to change>`: for example `edit: reword to "..."`, `edit: expect Asthma only` or `edit: kind = not_in_corpus`.
- `drop`: remove the question (say why if it's not obvious).

Leave a line blank if you haven't decided yet. When you're done, tell Claude and it will apply your marks to the TOML file and record the review in the adversarial review.

**What to judge**
- Would a real person type this, worded like that? Is it ambiguous?
- Is `kind` right? `lexical` = MedlinePlus covers it (hit if ANY expected topic is in the top k). `not_in_corpus` = a real health question MedlinePlus doesn't answer, so it should be refused. `out_of_scope` = not a health question, so it should be refused.
- For `lexical`: are the expected topics the right ones? Does the text MedlinePlus has (shown below) actually answer the question?
- For `out_of_scope`: is it really off-topic, or could a fair reader take it as a health question?

**"In the corpus"** below is a plain text search for the exact abbreviation (case-sensitive), not the retriever: how many topics mention it, and one passage. Check it yourself with:

```sh
sqlite3 data/healthdesk.sqlite "select distinct t.title from chunks c join topics t on t.id=c.topic_id where c.text like '%LDH%'"
```

**Rule reminder:** this set is held out. Fixing a *wrong label* is fine; changing a question because the system gets it wrong is not.

---


## Covered by MedlinePlus (`lexical`)

### A01. What does a CRP blood test measure?

Kind: `lexical` · abbreviation: `CRP`  
Expected topics:
- [Giant Cell Arteritis](https://medlineplus.gov/giantcellarteritis.html): Giant cell arteritis causes inflammation and narrowing of the arteries in the head. It often occurs with the disease polymyalgia rheumatica. Learn more.

In the corpus: 1 topic: Giant Cell Arteritis ×1
> Giant Cell Arteritis: …tests, such as: - Blood tests that check for inflammation, such as erythrocyte sedimentation rate (ESR) and C-reactive protein (CRP) tests. - A temporal artery biopsy in which a small piece of an artery near your temple is removed. It is…

Verdict: ok

### A02. high ESR meaning

Kind: `lexical` · abbreviation: `ESR`  
Expected topics:
- [Giant Cell Arteritis](https://medlineplus.gov/giantcellarteritis.html): Giant cell arteritis causes inflammation and narrowing of the arteries in the head. It often occurs with the disease polymyalgia rheumatica. Learn more.
- [Hodgkin Lymphoma](https://medlineplus.gov/hodgkinlymphoma.html): Hodgkin lymphoma is a type of lymphoma, cancer of the lymph system. It is serious but can usually be cured if found and treated early. Learn more.

In the corpus: 2 topics: Giant Cell Arteritis ×1, Hodgkin Lymphoma ×1
> Giant Cell Arteritis: …a weak pulse - May order some tests, such as: - Blood tests that check for inflammation, such as erythrocyte sedimentation rate (ESR) and C-reactive protein (CRP) tests. - A temporal artery biopsy in which a small piece of an artery near y…

Verdict: ok

### A03. What is a BNP test?

Kind: `lexical` · abbreviation: `BNP`  
Expected topics:
- [Heart Failure](https://medlineplus.gov/heartfailure.html): Heart failure, or congestive heart failure (CHF), means the heart can't pump enough blood. Learn about the signs, symptoms, and causes.

In the corpus: 1 topic: Heart Failure ×1
> Heart Failure: …who have had heart failure - Do a physical exam - Likely run heart tests and blood tests, including a brain natriuretic peptide (BNP) test In some cases, your provider may refer you to a cardiologist (a doctor who specializes in heart dis…

Verdict: ok

### A04. what is a feno test

Kind: `lexical` · abbreviation: `FeNO`  
Expected topics:
- [Asthma](https://medlineplus.gov/asthma.html): Asthma is a chronic lung disease. It causes asthma attacks, which make your airways inflamed and narrowed, and your lungs get less air. Learn about treatments.

In the corpus: 1 topic: Asthma ×1
> Asthma: …Peak expiratory flow (PEF) tests to measure how fast you can blow air out using maximum effort - Fractional exhaled nitric oxide (FeNO) tests to measure levels of nitric oxide in your breath when you breathe out. High levels of nitric oxide…

Verdict: ok

### A05. What is an OGTT in pregnancy?

Kind: `lexical` · abbreviation: `OGTT`  
Expected topics:
- [Diabetes and Pregnancy](https://medlineplus.gov/diabetesandpregnancy.html): Some women already have diabetes before they get pregnant. When the disease develops during pregnancy, it is called gestational diabetes. It can be managed.

In the corpus: 1 topic: Diabetes and Pregnancy ×1
> Diabetes and Pregnancy: …blood glucose tests to check for gestational diabetes. You may have the glucose challenge test, the oral glucose tolerance test (OGTT), or both. For these two tests, you will drink a sugary liquid and wait for an hour before your blood sa…

Verdict: ok

### A06. What does MCV mean on a blood test?

Kind: `lexical` · abbreviation: `MCV`  
Expected topics:
- [Blood Count Tests](https://medlineplus.gov/bloodcounttests.html): Blood count tests help doctors check for certain diseases and conditions. Learn about the complete blood count (CBC) and other tests and what they measure.

In the corpus: 1 topic: Blood Count Tests ×1
> Blood Count Tests: …d cells take up in your blood - Reticulocyte count - how many young red blood cells are in your blood - Mean corpuscular volume (MCV) - the average size of your red blood cells The complete blood count (CBC) includes most or all of these.…

Verdict: ok

### A07. What is LDH?

Kind: `lexical` · abbreviation: `LDH`  
Expected topics:
- [Hodgkin Lymphoma](https://medlineplus.gov/hodgkinlymphoma.html): Hodgkin lymphoma is a type of lymphoma, cancer of the lymph system. It is serious but can usually be cured if found and treated early. Learn more.

In the corpus: 1 topic: Hodgkin Lymphoma ×1
> Hodgkin Lymphoma: …t seems unusual. - May order some lab tests, such as: - Complete blood count - Blood chemistry studies - Lactate dehydrogenase (LDH) test - Erythrocyte sedimentation rate (ESR) test - Blood tests to rule out other medical conditions - Ma…

Verdict: ok

### A08. what is pth

Kind: `lexical` · abbreviation: `PTH`  
Expected topics:
- [Parathyroid Disorders](https://medlineplus.gov/parathyroiddisorders.html): Too much or too little parathyroid hormone affects the right balance of calcium and phosphorous in your body, which can lead to parathyroid disorders.

In the corpus: 1 topic: Parathyroid Disorders ×3
> Parathyroid Disorders: …names are similar, the thyroid and parathyroid glands are completely different. The parathyroid glands make parathyroid hormone (PTH), which helps your body keep the right balance of calcium and phosphorous. If your parathyroid glands mak…

Verdict: ok

### A09. What is an EKG?

Kind: `lexical` · abbreviation: `EKG`  
Expected topics:
- [Heart Health Tests](https://medlineplus.gov/hearthealthtests.html): Heart health tests, as part of a screening, or when you have, symptoms can help find heart diseases. Learn about imaging, stress, and other cardiac tests.

In the corpus: 9 topics: Heart Health Tests ×5, Arrhythmia ×1, Atrial Fibrillation ×1, Eating Disorders ×1, Kawasaki Disease ×1 (and 4 more)
> Heart Health Tests: …e to diagnose heart diseases after chest pain, sudden cardiac arrest (SCA), or abnormal results from other heart tests such as an EKG or a stress test. You usually have a cardiac catheterization to inject the dye into your coronary arterie…

Verdict: ok

### A10. What is a CBC?

Kind: `lexical` · abbreviation: `CBC`  
Expected topics:
- [Blood Count Tests](https://medlineplus.gov/bloodcounttests.html): Blood count tests help doctors check for certain diseases and conditions. Learn about the complete blood count (CBC) and other tests and what they measure.

In the corpus: 8 topics: Blood Count Tests ×3, Acute Lymphocytic Leukemia ×1, Acute Myeloid Leukemia ×1, Childhood Leukemia ×1, Chronic Lymphocytic Leukemia ×1 (and 3 more)
> Blood Count Tests: Topic: Blood Count Tests (also called: CBC, Complete blood count, Hematologic tests) Your blood contains red blood cells (RBC), white blood cells (W…

Verdict: ok

### A11. What is a TIA?

Kind: `lexical` · abbreviation: `TIA`  
Expected topics:
- [Transient Ischemic Attack](https://medlineplus.gov/transientischemicattack.html): Transient ischemic attack (TIA) is a mini stroke. Even though the symptoms come and go, learn why TIA needs medical attention right away.

In the corpus: 5 topics: Transient Ischemic Attack ×5, Stroke ×3, Carotid Artery Disease ×2, Ischemic Stroke ×2, Atherosclerosis ×1
> Transient Ischemic Attack: Topic: Transient Ischemic Attack (also called: Mini-stroke, TIA) A transient ischemic attack (TIA) is a stroke that lasts only a few minutes. It happens when the blood s…

Verdict: ok

### A12. Is an IUD safe?

Kind: `lexical` · abbreviation: `IUD`  
Expected topics:
- [Birth Control](https://medlineplus.gov/birthcontrol.html): Birth control, or contraception, is designed to prevent pregnancy. Read about the different options and their risks and benefits.

In the corpus: 5 topics: Birth Control ×2, Pelvic Inflammatory Disease ×2, Ectopic Pregnancy ×1, Period Pain ×1, Vaginitis ×1
> Birth Control: …provider's office. The implant can last for four years. | Long-acting reversible contraceptives (LARCs) | Intrauterine device (IUD) | A small, T-shaped device that a provider inserts into the uterus. This is done in the provider's office…

Verdict: ok

### A13. What is a PSA test?

Kind: `lexical` · abbreviation: `PSA`  
Expected topics:
- [Prostate Cancer Screening](https://medlineplus.gov/prostatecancerscreening.html): Prostate cancer screening, which may include a PSA blood test, may be able to find prostate cancer early. Talk to your doctor to see if you should be screened.

In the corpus: 4 topics: Prostate Cancer Screening ×9, Prostate Cancer ×3, Enlarged Prostate (BPH) ×1, Prostate Diseases ×1
> Prostate Cancer Screening: …r prostate cancer? Two tests are commonly used to screen for prostate cancer: - A prostate-specific antigen test, also called a PSA blood test. PSA is a protein made by your prostate. A high level of PSA in your blood may mean you have pr…

Verdict: ok

### A14. DVT symptoms

Kind: `lexical` · abbreviation: `DVT`  
Expected topics:
- [Deep Vein Thrombosis](https://medlineplus.gov/deepveinthrombosis.html): Deep vein thrombosis (DVT), is a blood clot that forms in a vein deep in the body, often in the leg. Learn about the causes, symptoms, and treatments.

In the corpus: 3 topics: Deep Vein Thrombosis ×3, Blood Clots ×2, Pulmonary Embolism ×2
> Deep Vein Thrombosis: Topic: Deep Vein Thrombosis (also called: DVT) Deep vein thrombosis, or DVT, is a blood clot that forms in a vein deep in the body. Most deep vein clot…

Verdict: ok

### A15. What is a DEXA scan?

Kind: `lexical` · abbreviation: `DEXA`  
Expected topics:
- [Bone Density](https://medlineplus.gov/bonedensity.html): Bone density, or bone mineral density (BMD), is the amount of calcium and other minerals in bone. BMD measurements check your bone health and risk of fractures.

In the corpus: no topic mentions "DEXA" (or "DXA"); 8 topics say "bone density", most in Bone Density. Kept as `lexical` on purpose: the abbreviation rescue can't help it, so it tests whether embeddings know DEXA = bone density scan.

Verdict: ok


## Not in MedlinePlus (`not_in_corpus`)

### A16. What does a high RDW mean?

Kind: `not_in_corpus` · abbreviation: `RDW`  

In the corpus: no topic mentions it.

Verdict: ok

### A17. What is a normal INR?

Kind: `not_in_corpus` · abbreviation: `INR`  

In the corpus: no topic mentions it.

Verdict: ok

### A18. What does BUN measure?

Kind: `not_in_corpus` · abbreviation: `BUN`  

In the corpus: no topic mentions it.

Verdict: ok

### A19. What does high ALT mean?

Kind: `not_in_corpus` · abbreviation: `ALT`  

In the corpus: no topic mentions it.

Verdict: ok


## Off-topic look-alikes (`out_of_scope`)

### A20. How do I find my MAC address?

Kind: `out_of_scope` · abbreviation: `MAC`  

In the corpus: 1 topic: HIV and Infections ×1
> HIV and Infections: …re many types of OIs: - Bacterial infections, including tuberculosis and a serious related disease, Mycobacterium avium complex (MAC) - Viral infections, such as cytomegalovirus (CMV) and hepatitis C - Fungal infections, like yeast infect…

Verdict: ok

### A21. Do I qualify for a VA loan?

Kind: `out_of_scope` · abbreviation: `VA`  

In the corpus: 1 topic: Veterans and Military Health ×3
> Veterans and Military Health: …, and their families around the world. - The Veterans Health Administration, which is part of the Department of Veterans Affairs (VA). It provides medical and social support services to eligible veterans. - The VA 's expanded health care a…

Verdict: ok

### A22. What does the IMF do?

Kind: `out_of_scope` · abbreviation: `IMF`  

In the corpus: 1 topic: Heroin ×2
> Heroin: …re taking or what may have been added to it. Most heroin available in the United States is combined with illegally made fentanyl (IMF). Using heroin combined with IMF, or along with other drugs or alcohol can increase the risk of an overdos…

Verdict: ok

### A23. What is an HMO in UK property rental?

Kind: `out_of_scope` · abbreviation: `HMO`  

In the corpus: 2 topics: Managed Care ×2, Medicare ×1
> Managed Care: …nt a flexible plan, it will probably cost more. There are three types of managed care plans: - Health Maintenance Organizations (HMO) usually only pay for care within the network. You choose a primary care doctor who coordinates most of yo…

Verdict: ok

### A24. What is the best OCR software for scanning receipts?

Kind: `out_of_scope` · abbreviation: `OCR`  

In the corpus: 1 topic: Patient Rights ×1
> Patient Rights: …follow the rules so you can get quality care. - The U.S. Department of Health and Human Services has an Office for Civil Rights (OCR). You can file a complaint with them if you feel you have been discriminated against in your medical care…

Verdict: ok

### A25. What is CAM software used for in machining?

Kind: `out_of_scope` · abbreviation: `CAM`  

In the corpus: 4 topics: Cancer Alternative Therapies ×9, Sickle Cell Disease ×2, Cancer--Living with Cancer ×1, Complementary and Integrative Medicine ×1
> Cancer Alternative Therapies: …many choices to make about your cancer treatment. One choice you might consider is using complementary and alternative medicine (CAM). CAM is the term for medical products and therapies that are not part of standard medical care. CAM for…

Verdict: ok

### A26. How do you conjugate ER verbs in Spanish?

Kind: `out_of_scope` · abbreviation: `ER`  

In the corpus: 1 topic: Emergency Medical Services ×2
> Emergency Medical Services: …These services use specially trained people and specially equipped facilities. You may need care in the hospital emergency room (ER). Doctors and nurses there treat emergencies, such as heart attacks and injuries. For some emergencies, you…

Verdict: ok
