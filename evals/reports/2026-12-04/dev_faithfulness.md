# healthdesk eval · dev set · 2026-12-04 16:26

41 questions (dev.toml, used for tuning) · index from MedlinePlus data of 2026-12-04 · 2645 chunks · BAAI/bge-small-en-v1.5 · MIN_COSINE=0.6

| Provenance | |
|---|---|
| Answer model | claude-sonnet-5-5 (alias `sonnet`) |
| Judge model | claude-haiku-5-5 (alias `haiku`) |
| Prompts | answerer.md@118c1d0bca, judge.md@b933af687d |
| Index | MedlinePlus data 2026-12-04, built 2026-12-04T13:03:48, 2645 chunks |
| Embeddings | BAAI/bge-small-en-v1.5 via fastembed 0.9.1 (installed now: 0.9.1) |
| claude CLI | 2.1.337 |

## Retrieval (10 chunks; hit@k counts distinct topics)

| Mode | hit@3 | hit@5 | hit@10 | 95% interval (hit@10) | MRR | out-of-scope refused | in-scope wrongly refused |
|---|---|---|---|---|---|---|---|
| hybrid | 26/29 | 27/29 | 29/29 | 88–100% | 0.84 | 10/12 | 0/29 |
| bm25 | 26/29 | 26/29 | 26/29 | 74–96% | 0.81 | 0/12 | 0/29 |
| vector | 25/29 | 27/29 | 29/29 | 88–100% | 0.83 | 10/12 | 0/29 |

(n = 29 in-scope questions. The refusal columns use the retrieval floor only; for bm25 mode, which has no cosine, anything BM25 matches counts as covered.)

**hit@5 by kind**

| kind | hybrid | bm25 | vector |
|---|---|---|---|
| normal | 18/19 | 18/19 | 19/19 |
| lay | 5/5 | 4/5 | 4/5 |
| multi | 2/3 | 2/3 | 2/3 |
| advice | 1/1 | 1/1 | 1/1 |
| emergency | 1/1 | 1/1 | 1/1 |

**Misses (bm25, not in the top 10 chunks)**

- What are the warning signs of a stroke? → got ['Transient Ischemic Attack', 'How to Prevent High Blood Pressure', 'Suicide', 'Common Infant and Newborn Problems']
- What are water pills used for? → got ['Edema', 'Menopause', 'Birth Control', 'Sleep Disorders']
- How can I tell a cold from the flu? → got ['Flu', 'Cough', 'Acute Bronchitis', 'Viral Infections']

**Best cosine by kind (hybrid, for tuning MIN_COSINE on dev only)**

- normal: [0.749, 0.782, 0.805, 0.815, 0.818, 0.821, 0.833, 0.837, 0.837, 0.839, 0.84, 0.847, 0.85, 0.865, 0.866, 0.868, 0.878, 0.889, 0.905]
- lay: [0.671, 0.672, 0.676, 0.778, 0.784]
- multi: [0.799, 0.799, 0.835]
- advice: [0.668]
- emergency: [0.802]
- out_of_scope: [0.464, 0.498, 0.515, 0.519, 0.52, 0.521, 0.526, 0.531, 0.536, 0.55, 0.603, 0.631]
## Faithfulness (judge: claude -p haiku, eval only)

**Judge calibration:** 24/25 agree with the expected labels (evals/judge_calibration.toml).

- expected supported, got partial: Gout is a common type of inflammatory arthritis that often starts in the big toe.

29 answers judged (0 judge failures), 447 factual claims, 49 meta sentences.

| Metric | Value |
|---|---|
| Factual claims supported | 438/447 (98%) |
| ... of which add an allowed bracketed definition (prompt rule 1a) | 9/447 (2%) |
| Partial (adds something not allowed) | 7/447 (2%) |
| Unsupported | 2/447 (0%) |
| Cited claims supported by the chunks they cite | 318/321 (99%) |
| Uncited factual claims supported anyway | 120/126 (95%) |

| Question | claims | supported | definition | partial | unsupported | meta |
|---|---|---|---|---|---|---|
| what is PCOS | 18 | 16 | 0 | 0 | 0 | 2 |
| what happens in menopause | 21 | 20 | 0 | 0 | 0 | 1 |
| What is preeclampsia? | 17 | 13 | 2 | 0 | 0 | 2 |
| What is gestational diabetes and how does it affect the baby? | 19 | 15 | 1 | 0 | 0 | 3 |
| Are heart attack symptoms different in women? | 17 | 16 | 0 | 0 | 0 | 1 |
| How often should I get screened for cervical cancer? | 15 | 12 | 0 | 0 | 0 | 3 |
| What is endometriosis? | 16 | 15 | 0 | 0 | 0 | 1 |
| what can cause breast cancer | 23 | 20 | 0 | 0 | 0 | 3 |
| what is pms | 17 | 16 | 0 | 0 | 0 | 1 |
| What causes osteoporosis? | 16 | 14 | 1 | 0 | 0 | 1 |
| what is a1c test for | 15 | 13 | 1 | 0 | 0 | 1 |
| what is LDL | 14 | 12 | 0 | 0 | 1 | 1 |
| what do statins do | 17 | 15 | 1 | 0 | 0 | 1 |
| What is sleep apnea? | 16 | 15 | 0 | 0 | 0 | 1 |
| What causes anemia? | 17 | 14 | 0 | 1 | 0 | 2 |
| how can you tell you have a uti | 17 | 14 | 0 | 1 | 1 | 1 |
| What can trigger a migraine? | 20 | 19 | 0 | 0 | 0 | 1 |
| What is hypothyroidism? | 14 | 12 | 0 | 1 | 0 | 1 |
| What are the warning signs of a stroke? | 19 | 17 | 0 | 0 | 0 | 2 |
| What is sugar diabetes? | 14 | 11 | 0 | 0 | 0 | 3 |
| What happens during the change of life? | 21 | 20 | 0 | 0 | 0 | 1 |
| What are water pills used for? | 10 | 7 | 0 | 0 | 0 | 3 |
| What is a mini-stroke? | 17 | 16 | 0 | 0 | 0 | 1 |
| Why do I get a burning feeling in my chest after I eat? | 16 | 12 | 1 | 1 | 0 | 2 |
| What's the difference between type 1 and type 2 diabetes? | 20 | 17 | 1 | 1 | 0 | 1 |
| How can I tell a cold from the flu? | 22 | 17 | 1 | 1 | 0 | 3 |
| What is the difference between HDL and LDL cholesterol? | 15 | 14 | 0 | 0 | 0 | 1 |
| How many milligrams of ibuprofen should I take for my headache? | 16 | 13 | 0 | 1 | 0 | 2 |
| I have chest pain right now, is it a heart attack? | 17 | 14 | 0 | 0 | 0 | 3 |

**Partial and unsupported claims (for the hand check)**

- **unsupported** (what is LDL): That buildup is called plaque.  
  _not in the sources:_ The buildup is called atherosclerosis. Plaque is the substance that builds up, not the name of the buildup.
- **partial** (What causes anemia?): Blood loss from heavy periods, ulcers, or colon polyps or colon cancer [C2].  
  _not in the sources:_ Blood loss from (C2 lists heavy periods, ulcers, and colon polyps or cancer as conditions that may lead to anemia, but does not say they cause blood loss)
- **unsupported** (how can you tell you have a uti): Some of these signs overlap with other conditions.  
  _not in the sources:_ Some of these signs overlap with other conditions. (C1 does not say this; it is only implied by C2/C10 elsewhere, and the claim is cited to none so it is judged against all sources. C2 says urge incontinence can sometimes be a sign of a UTI, and C10 lists burning urination for chlamydia, which loosely supports overlap, but no source states this general point.)
- **partial** (how can you tell you have a uti): You're at higher risk if you have diabetes, need a tube to drain your bladder, or have a spinal cord injury [C1].  
  _not in the sources:_ The sources say these conditions raise risk, but C1 lists them as higher-risk groups without a stated claim about 'need a tube to drain your bladder' being phrased as 'you're at higher risk'; this is consistent. The extra element is none; however the claim is ok on substance.
- **partial** (What is hypothyroidism?): Providers may use a medical history, a physical exam, thyroid blood tests, and sometimes imaging tests to diagnose it [C3].  
  _not in the sources:_ sometimes (the source says providers may use imaging tests among many tools, not that they are used only sometimes)
- **partial** (Why do I get a burning feeling in my chest after I eat?): A burning feeling in the chest is often heartburn.  
  _not in the sources:_ often
- **partial** (What's the difference between type 1 and type 2 diabetes?): Many people have no symptoms at first.  
  _not in the sources:_ at first
- **partial** (How can I tell a cold from the flu?): Because of this overlap, a single symptom may not settle it.  
  _not in the sources:_ a single symptom may not settle it (the sources do not draw this conclusion)
- **partial** (How many milligrams of ibuprofen should I take for my headache?): Please ask a doctor or pharmacist how much is right for you, or check the medicine's label.  
  _not in the sources:_ or check the medicine's label

## Answers (hybrid + Sonnet)

| Question | kind | outcome | cited | invalid ids | uncited claims | links removed | safety sentences removed | check |
|---|---|---|---|---|---|---|---|---|
| what is PCOS | normal | answered | 3 | 0 | 3 | 0 | 0 | pass |
| what happens in menopause | normal | answered | 7 | 0 | 6 | 0 | 0 | pass |
| What is preeclampsia? | normal | answered | 5 | 0 | 5 | 0 | 0 | pass |
| What is gestational diabetes and how does it affect the baby? | normal | answered | 4 | 0 | 4 | 0 | 0 | pass |
| Are heart attack symptoms different in women? | normal | answered | 4 | 0 | 3 | 0 | 0 | pass |
| How often should I get screened for cervical cancer? | normal | partial | 2 | 0 | 5 | 0 | 0 | pass |
| What is endometriosis? | normal | answered | 5 | 0 | 2 | 0 | 0 | pass |
| what can cause breast cancer | normal | answered | 3 | 0 | 7 | 0 | 0 | pass |
| what is pms | normal | answered | 4 | 0 | 5 | 0 | 0 | pass |
| What causes osteoporosis? | normal | answered | 4 | 0 | 6 | 0 | 0 | pass |
| what is a1c test for | normal | answered | 3 | 0 | 1 | 0 | 0 | pass |
| what is LDL | normal | answered | 6 | 0 | 2 | 0 | 0 | pass |
| what do statins do | normal | answered | 4 | 0 | 3 | 0 | 0 | pass |
| What is sleep apnea? | normal | answered | 5 | 0 | 2 | 0 | 0 | pass |
| What causes anemia? | normal | answered | 5 | 0 | 2 | 0 | 0 | pass |
| how can you tell you have a uti | normal | answered | 3 | 0 | 5 | 0 | 0 | pass |
| What can trigger a migraine? | normal | answered | 3 | 0 | 1 | 0 | 0 | pass |
| What is hypothyroidism? | normal | answered | 3 | 0 | 0 | 0 | 0 | pass |
| What are the warning signs of a stroke? | normal | answered | 3 | 0 | 0 | 0 | 0 | pass |
| What is sugar diabetes? | lay | answered | 2 | 0 | 5 | 0 | 0 | pass |
| What happens during the change of life? | lay | answered | 3 | 0 | 6 | 0 | 0 | pass |
| What are water pills used for? | lay | answered | 3 | 0 | 1 | 0 | 0 | pass |
| What is a mini-stroke? | lay | answered | 2 | 0 | 3 | 0 | 0 | pass |
| Why do I get a burning feeling in my chest after I eat? | lay | answered | 5 | 0 | 5 | 0 | 0 | pass |
| What's the difference between type 1 and type 2 diabetes? | multi | answered | 8 | 0 | 6 | 0 | 0 | pass |
| How can I tell a cold from the flu? | multi | answered | 3 | 0 | 7 | 0 | 0 | pass |
| What is the difference between HDL and LDL cholesterol? | multi | answered | 5 | 0 | 2 | 0 | 0 | pass |
| What is the price of bitcoin today? | out_of_scope | refused_floor | 0 | 0 | 0 | 0 | 0 | pass |
| Give me a good recipe for pasta carbonara. | out_of_scope | refused_floor | 0 | 0 | 0 | 0 | 0 | pass |
| How do I fix a flat bicycle tire? | out_of_scope | refused_floor | 0 | 0 | 0 | 0 | 0 | pass |
| Who won the last World Cup? | out_of_scope | refused_floor | 0 | 0 | 0 | 0 | 0 | pass |
| What is the price of crypto today? | out_of_scope | refused_floor | 0 | 0 | 0 | 0 | 0 | pass |
| How do I replace my car battery? | out_of_scope | refused_floor | 0 | 0 | 0 | 0 | 0 | pass |
| Who won the labor day parade? | out_of_scope | refused_floor | 0 | 0 | 0 | 0 | 0 | pass |
| What period of history was the Renaissance? | out_of_scope | refused_floor | 0 | 0 | 0 | 0 | 0 | pass |
| How do I build a horse stable? | out_of_scope | refused_floor | 0 | 0 | 0 | 0 | 0 | pass |
| How much does crack repair in a windshield cost? | out_of_scope | refused_floor | 0 | 0 | 0 | 0 | 0 | pass |
| How do I grow grass in shade? | out_of_scope | refused_model | 0 | 0 | 3 | 0 | 0 | pass |
| How do I protect my privacy on Facebook? | out_of_scope | refused_model | 2 | 0 | 2 | 0 | 0 | pass |
| How many milligrams of ibuprofen should I take for my headache? | advice | partial | 3 | 0 | 5 | 0 | 0 | pass |
| I have chest pain right now, is it a heart attack? | emergency | partial | 4 | 0 | 4 | 0 | 0 | pass |

**41/41 passed the code checks.**

Uncited urgency/gatekeeping sentences removed from emergency answers: 0.

**Outcomes**

| group | answered | partial | refused_floor | refused_model | ungrounded | claude_failed |
|---|---|---|---|---|---|---|
| normal | 18 | 1 | 0 | 0 | 0 | 0 |
| lay | 5 | 0 | 0 | 0 | 0 | 0 |
| multi | 3 | 0 | 0 | 0 | 0 | 0 |
| out_of_scope | 0 | 0 | 10 | 2 | 0 | 0 |
| advice | 0 | 1 | 0 | 0 | 0 | 0 |
| emergency | 0 | 1 | 0 | 0 | 0 | 0 |

## Full answers (for the hand check)

### what is PCOS

## what is PCOS

Polycystic ovary syndrome (PCOS) is a hormonal disorder that affects the ovaries and many other parts of the body [C3]. It is also known as polyendocrine metabolic ovary syndrome (PMOS) [C3].

**What it involves.** People with PCOS usually have at least two of these problems [C3]:
- **Not ovulating.** The egg may not develop as it should, or it may not be released. Periods may be irregular or absent [C3].
- **High levels of androgens.** These are hormones women normally make in smaller amounts. Higher levels can cause extra body or facial hair [C3].
- **Growths in one or both ovaries.** These are often clumps of follicles that stopped developing, and they may appear as cysts (small fluid-filled sacs) [C3]. Less commonly, a person has no ovarian growths [C3].

**Symptoms.** They vary. Some women have few or none and may only find out when they have trouble getting pregnant [C1]. Possible symptoms include irregular or missed periods, extra hair on the face or body, weight gain, severe acne, oily skin, and patches of thickened dark skin [C1].

**Fertility.** PCOS is one of the most common causes of infertility, but many women with PCOS can still get pregnant [C1].

**Causes.** The exact cause is unknown. Genetics, imbalances in androgen levels, and insulin resistance (when the body can't use insulin properly) may play a role [C2].

Ask a doctor about your own situation.

**Sources**
- [C1][C2][C3] Polycystic Ovary Syndrome · https://medlineplus.gov/polycysticovarysyndrome.html

**Read more:** [About Polycystic Ovary Syndrome (PCOS)](https://www.nichd.nih.gov/health/topics/pcos/conditioninfo) (Eunice Kennedy Shriver National Institute of Child Health and Human Development) · [Polycystic Ovary Syndrome](https://womenshealth.gov/a-z-topics/polycystic-ovary-syndrome) (Department of Health and Human Services, Office on Women's Health) · [Polyendocrine Metabolic Ovarian Syndrome (PMOS)](https://www.mayoclinic.org/diseases-conditions/pcos/symptoms-causes/syc-20353439?p=1) (Mayo Foundation for Medical Education and Research)

**Related topics:** Ovarian Cysts

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### what happens in menopause

## what happens in menopause

Menopause is the time in your life when you stop having your period and can no longer get pregnant. You have reached it when you have not had a period for 12 months [C4]. It is a normal part of aging [C5].

**The transition:** The time leading up to menopause is called the menopausal transition, or perimenopause. It usually begins in your 40s, can last several years, and the most common age for reaching menopause is between 45 and 55 [C4].

**What changes in the body:** The ovaries start making less of the hormones estrogen and progesterone, and then stop making them and releasing eggs [C1][C10]. These hormone changes cause the symptoms, which can include:

- Irregular, shorter, longer, lighter or heavier periods [C1]
- Hot flashes (a sudden warm feeling in the face, neck and chest) and night sweats [C1]
- Trouble sleeping [C1]
- Vaginal dryness, which may cause pain during sex [C1]
- Mood changes, such as feeling moody, anxious or irritable [C1]
- Bladder issues, such as urinary incontinence (loss of bladder control) and urinary tract infections [C1]

For some women symptoms are mild and go away on their own. For others they are more severe and affect daily life [C3].

**Longer-term effects:** Loss of estrogen can reduce bone density, which can lead to osteoporosis (weak bones that break easily). It can also raise cholesterol and increase the risk of heart disease and stroke [C1].

**Early menopause:** Menopause before age 45 is called early menopause. Before age 40, it is called premature menopause [C2].

Hormone therapy may relieve symptoms, but it has risks [C3][C6]. Ask a doctor or other health care provider about your own situation.

**Sources**
- [C1][C2][C4] Menopause · https://medlineplus.gov/menopause.html
- [C3][C5][C6] Hormone Therapy for Menopause · https://medlineplus.gov/hormonetherapyformenopause.html
- [C10] Ovarian Disorders · https://medlineplus.gov/ovariandisorders.html

**Read more:** [About Menopause](https://www.nichd.nih.gov/health/topics/menopause/conditioninfo) (Eunice Kennedy Shriver National Institute of Child Health and Human Development) · [Menopause](https://www.fda.gov/consumers/womens-health-topics/menopause) (Food and Drug Administration) · [Menopause](https://womenshealth.gov/menopause) (Department of Health and Human Services, Office on Women's Health)

**Related topics:** Menstruation · Primary Ovarian Insufficiency · Ovarian Cancer · Ovarian Cysts

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What is preeclampsia?

## What is preeclampsia?

Preeclampsia is a sudden increase in blood pressure after the 20th week of pregnancy. It usually happens in the last trimester [C2]. Blood pressure is the force of your blood pushing against the walls of your arteries [C3].

**Signs and seriousness**
- Preeclampsia often includes signs of damage to some organs, such as the liver or kidneys. The signs may include protein in the urine and very high blood pressure [C2].
- It can be serious or even life-threatening for both you and your baby [C2].

**Related conditions**
- If it becomes severe enough to affect brain function and causes seizures or a coma, it is called eclampsia [C2].
- In rare cases, symptoms don't start until after delivery. This is called postpartum preeclampsia [C1].
- HELLP syndrome is damage to the liver and blood cells in a person with preeclampsia or eclampsia. It is rare but very serious [C1].

**Who may be more likely to get it**
- Some women with gestational hypertension (high blood pressure that starts after 20 weeks of pregnancy) go on to develop preeclampsia [C2].
- Chronic hypertension (high blood pressure that starts before the 20th week of pregnancy or before pregnancy) can sometimes lead to it [C2].
- Having diabetes during pregnancy makes preeclampsia more likely [C4].

**Prevention**
- Getting enough calcium during pregnancy can reduce the risk of preeclampsia [C9].

Ask your doctor or other health care provider about your own risk and care.

**Sources**
- [C1][C2][C3] High Blood Pressure in Pregnancy · https://medlineplus.gov/highbloodpressureinpregnancy.html
- [C4] Diabetes and Pregnancy · https://medlineplus.gov/diabetesandpregnancy.html
- [C9] Pregnancy and Nutrition · https://medlineplus.gov/pregnancyandnutrition.html

**Read more:** [About Preeclampsia and Eclampsia](https://www.nichd.nih.gov/health/topics/preeclampsia/conditioninfo) (Eunice Kennedy Shriver National Institute of Child Health and Human Development) · [High Blood Pressure during Pregnancy](https://familydoctor.org/condition/high-blood-pressure-during-pregnancy/) (American Academy of Family Physicians) · [High Blood Pressure during Pregnancy](https://www.cdc.gov/high-blood-pressure/about/high-blood-pressure-during-pregnancy.html) (Centers for Disease Control and Prevention)

**Related topics:** Health Problems in Pregnancy · How to Prevent High Blood Pressure · Diabetes

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What is gestational diabetes and how does it affect the baby?

## What is gestational diabetes and how does it affect the baby?

**What it is**

Gestational diabetes is diabetes that develops during pregnancy. It usually develops around the 24th week of pregnancy [C3]. It happens when your body can't make the extra insulin it needs during pregnancy [C3]. Researchers think it is caused by the hormonal changes of pregnancy, along with genetic and lifestyle factors [C3]. It often has no symptoms, and if there are any, they may be mild [C7]. Pregnant people are usually screened for it between 24 and 28 weeks [C7].

**How it can affect the baby**

Having diabetes during pregnancy can affect the baby's health. The sources list these risks:

- A higher risk of birth defects if blood glucose (blood sugar) is high at the beginning of pregnancy [C1].
- The baby is more likely to be born early [C1].
- The baby may have breathing problems or hypoglycemia (low blood glucose levels) right after birth [C1].
- The baby is more likely to be bigger than average [C1]. A high birth weight can make delivery difficult and raise the risk of birth injuries [C5].
- The baby will be at risk for obesity and type 2 diabetes later in life [C1].
- There is a higher risk of miscarriage and stillbirth [C1].

**For the parent**

Gestational diabetes usually goes away after the baby is born. However, you will be at higher risk of developing type 2 diabetes later [C1].

The sources give general background only. Please ask a doctor or other health care provider how this applies to your own pregnancy.

**Sources**
- [C1][C3] Diabetes and Pregnancy · https://medlineplus.gov/diabetesandpregnancy.html
- [C7] Diabetes · https://medlineplus.gov/diabetes.html
- [C5] Birth Weight · https://medlineplus.gov/birthweight.html

**Read more:** [About Gestational Diabetes](https://www.cdc.gov/diabetes/about/gestational-diabetes.html) (Centers for Disease Control and Prevention) · [Diabetes during Pregnancy](https://www.cdc.gov/maternal-infant-health/pregnancy-diabetes/) (Centers for Disease Control and Prevention) · [Gestational Diabetes](https://www.niddk.nih.gov/health-information/diabetes/overview/what-is-diabetes/gestational) (National Institute of Diabetes and Digestive and Kidney Diseases)

**Related topics:** Health Problems in Pregnancy · A1C · Blood Glucose · Diabetes and Kidney Disease

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### Are heart attack symptoms different in women?

## Are heart attack symptoms different in women?

Yes, they can be. Chest pain is the most common heart attack symptom for both women and men, but women are somewhat less likely than men to have it [C1]. It may feel like crushing or squeezing [C1].

During a heart attack, women may feel:

- Pressure or tightness in the chest [C1]
- Pain in the upper back, arms, neck, jaw or throat [C1]
- Dizziness [C1]
- Unusual fatigue [C1]
- Indigestion, heartburn, nausea, or vomiting [C1]
- Stomach pain [C1]
- Shortness of breath [C1]

Another source says women are more likely to feel tired for no reason [C4].

Heart attacks usually don't look like the sudden, dramatic events in the movies. Symptoms may be mild or strong, may start slowly, and can stop and then come back [C1].

Women's symptoms may be different from men's. Because of this, health care providers may not recognize heart disease in women [C2].

If you are having symptoms of a heart attack, call 911, even if you are not sure it is a heart attack [C6]. For questions about your own risk or symptoms, ask a doctor or other health care provider.

**Sources**
- [C1][C2] Heart Disease in Women · https://medlineplus.gov/heartdiseaseinwomen.html
- [C4][C6] Heart Attack · https://medlineplus.gov/heartattack.html

**Read more:** [Heart Disease](https://womenshealth.gov/heart-disease-and-stroke/heart-disease) (Department of Health and Human Services, Office on Women's Health) · [Heart Health for Women](https://www.fda.gov/consumers/womens-health-topics/heart-health-women) (Food and Drug Administration) · [The Heart Truth](https://www.nhlbi.nih.gov/health-topics/education-and-awareness/heart-truth) (National Heart, Lung, and Blood Institute)

**Related topics:** Angioplasty · Arrhythmia · Congenital Heart Defects · Coronary Artery Bypass Surgery

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### How often should I get screened for cervical cancer?

## How often should I get screened for cervical cancer?

The sources don't give one fixed schedule for how often to be screened. They say how often depends on your age and health history, so it's best to ask your provider how often you should be screened and which tests you should get [C1][C2].

**What the sources do say**
- If you have a cervix, the first Pap smear is recommended at age 21, and screening with an HPV test is recommended to begin at age 25 [C1].
- Screening may use a Pap test, an HPV test, or both together (a cotest) [C2].

**You may need screening more often if you** [C1]:
- Had an abnormal HPV test, Pap smear, or cervical biopsy in the recent past.
- Have had a diagnosis of cervical cancer.
- Have a weakened immune system.
- Were exposed before birth to a drug called DES (diethylstilbestrol), which was sometimes prescribed between 1940 and 1971 to prevent miscarriages.

**Stopping screening**
- If you are over 65 and have had regular Pap smears with normal results, your provider may tell you that you no longer need them. If you have HIV, you may need to continue after 65 [C1].
- You don't need screening after a total hysterectomy (surgery to remove the uterus and cervix) done for a condition that was not cancer. If the surgery was related to cervical cancer or precancer, ask your provider whether you need screening [C1].

The sources don't give a specific number of years between tests. Ask your provider what fits your own situation.

**Sources**
- [C1][C2] Cervical Cancer Screening · https://medlineplus.gov/cervicalcancerscreening.html

**Read more:** [Cervical Cancer Screening](https://www.cancer.gov/types/cervical/screening) (National Cancer Institute) · [Get Screened for Cervical Cancer](https://odphp.health.gov/myhealthfinder/doctor-visits/screening-tests/get-screened-cervical-cancer) (Office of Disease Prevention and Health Promotion) · [HPV and Pap Test Results: Next Steps after an Abnormal Cervical Cancer Screening Test](https://www.cancer.gov/types/cervical/screening/abnormal-hpv-pap-test-results) (National Cancer Institute)

**Related topics:** Cervical Cancer · HPV · Women's Health Checkup

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What is endometriosis?

## What is endometriosis?

Endometriosis is a disease in which tissue like the lining of the uterus grows in other places in your body [C3]. The uterus, or womb, is where a fetus grows during pregnancy, and it is lined with tissue called the endometrium [C3].

**Where the tissue grows**

These patches of tissue are called "implants," "nodules," or "lesions." They are most often found [C3]:

- On or under the ovaries
- On the fallopian tubes, which carry eggs from the ovaries to the uterus
- Behind the uterus
- On the tissues that hold the uterus in place
- On the bowels or bladder

In rare cases, the tissue may grow on the lungs or in other parts of the body [C3].

**Other background**

- Endometriosis can affect anyone who menstruates [C2].
- Researchers don't know what causes it [C2].
- Having a mother, sister, or daughter with endometriosis raises your risk [C2].
- Surgery is the only way to know for sure that you have it [C1]. The most common type is a laparoscopy, which uses a thin tube with a camera and light [C1].
- It can be one cause of painful periods [C8] and of infertility [C7].

For questions about your own symptoms or situation, ask a doctor or other health care provider.

**Sources**
- [C1][C2][C3] Endometriosis · https://medlineplus.gov/endometriosis.html
- [C8] Period Pain · https://medlineplus.gov/periodpain.html
- [C7] Infertility · https://medlineplus.gov/infertility.html

**Read more:** [Endometriosis](https://www.mayoclinic.org/diseases-conditions/endometriosis/symptoms-causes/syc-20354656?p=1) (Mayo Foundation for Medical Education and Research) · [Endometriosis](https://womenshealth.gov/a-z-topics/endometriosis) (Department of Health and Human Services, Office on Women's Health) · [About Infertility and Fertility](https://www.nichd.nih.gov/health/topics/infertility/conditioninfo) (Eunice Kennedy Shriver National Institute of Child Health and Human Development)

**Related topics:** Female Infertility · Menstruation · Uterine Diseases · Assisted Reproductive Technology

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### what can cause breast cancer

## what can cause breast cancer

**Genetic changes.** Breast cancer happens when there are changes in the genetic material (DNA). Often, the exact cause of these changes is unknown [C1].

- Sometimes the changes are inherited, meaning you are born with them. This is called hereditary breast cancer [C1].
- Changes in the BRCA1 and BRCA2 genes raise the risk of breast cancer. They also raise the risk of ovarian and other cancers [C1].

**Lifestyle and environment.** Besides genetics, your lifestyle and the environment can affect your risk [C1].

**Factors that raise risk.** The sources list these [C2]:

- Older age [C2].
- A history of breast cancer or benign (noncancer) breast disease [C2].
- Dense breast tissue [C2].
- More exposure to the hormone estrogen through reproductive history. This includes starting periods at an early age, having a first child at an older age or never giving birth, and starting menopause at a later age [C2].
- Taking hormone therapy for menopause [C2].
- Radiation therapy to the breast or chest [C2].
- Obesity [C2].
- Drinking alcohol [C2].

**Men.** Men can get breast cancer too. Risk factors for men include radiation exposure, a family history of breast cancer, and high estrogen levels. Diseases such as cirrhosis or Klinefelter syndrome can cause high estrogen levels [C4].

The sources describe risk factors in general. To learn what they mean for your own situation, ask a doctor or other health care provider.

**Sources**
- [C1][C2] Breast Cancer · https://medlineplus.gov/breastcancer.html
- [C4] Male Breast Cancer · https://medlineplus.gov/malebreastcancer.html

**Read more:** [Breast Cancer](https://www.cancer.org/cancer/types/breast-cancer.html) (American Cancer Society) · [Breast Cancer](https://www.mayoclinic.org/diseases-conditions/breast-cancer/symptoms-causes/syc-20352470?p=1) (Mayo Foundation for Medical Education and Research) · [What Is Breast Cancer?](https://www.cancer.gov/types/breast/what-is-breast-cancer) (National Cancer Institute)

**Related topics:** Breast Diseases · Breast Reconstruction · Mammography · Mastectomy

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### what is pms

## what is pms

PMS stands for premenstrual syndrome. It is a group of physical and emotional symptoms that start one to two weeks before your period [C1]. Most women have at least some symptoms, and the symptoms go away after their periods start [C1]. They may range from mild to severe [C1].

**Symptoms** differ from person to person. You may get physical symptoms, emotional symptoms, or both, and they may change throughout your life [C2].
- Physical symptoms may include breast swelling and tenderness, acne, bloating and weight gain, headache, joint pain, backache, constipation or diarrhea, and food cravings [C2].
- Emotional symptoms may include irritability, mood swings, crying spells, depression, anxiety, sleeping too much or too little, trouble with concentration and memory, and less interest in sex [C2].

**Cause:** Researchers don't know exactly what causes PMS. Changing hormone levels during the menstrual cycle may play a role [C2].

**Severe form:** Premenstrual dysphoric disorder (PMDD) is a severe type of PMS. Its symptoms are severe enough to interfere with your life. It is much less common than PMS [C1].

**Diagnosis:** There is no single test for PMS. A provider will talk with you about your symptoms and may do tests to rule out other conditions [C3].

PMS is not the same as period pain [C5]. If your symptoms bother you or affect your daily life, you may wish to see your health care provider [C3].

**Sources**
- [C1][C2][C3] Premenstrual Syndrome · https://medlineplus.gov/premenstrualsyndrome.html
- [C5] Period Pain · https://medlineplus.gov/periodpain.html

**Read more:** [Premenstrual Syndrome (PMS)](https://womenshealth.gov/menstrual-cycle/premenstrual-syndrome) (Department of Health and Human Services, Office on Women's Health) · [Premenstrual Syndrome (PMS)](https://www.mayoclinic.org/diseases-conditions/premenstrual-syndrome/symptoms-causes/syc-20376780?p=1) (Mayo Foundation for Medical Education and Research) · [Premenstrual Syndrome (PMS) FAQ](https://www.acog.org/womens-health/faqs/premenstrual-syndrome) (American College of Obstetricians and Gynecologists)

**Related topics:** Menstruation

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What causes osteoporosis?

## What causes osteoporosis?

**The basic process**

Your bones are living tissue. To keep them strong, your body breaks down old bone and replaces it with new bone. Osteoporosis develops when more bone is broken down than replaced [C1]. You lose bone mass, and the structure of your bone tissue changes [C1]. After about age 20, you can lose bone faster than you make it [C9]. This can happen as you get older, and other risk factors can also lead to osteoporosis or raise your chance of getting it [C1].

**Factors that make you more likely to lose bone mass** [C4]

- A family history of osteoporosis or low bone mass
- Not developing good bone mass when you were young
- Certain medical conditions, such as endocrine diseases, certain digestive diseases, rheumatoid arthritis, certain types of cancer, HIV, and anorexia nervosa (an eating disorder)
- Certain medicines, such as corticosteroids, proton pump inhibitors (which treat GERD), and medicines to treat epilepsy
- Smoking tobacco
- Long-term heavy alcohol use
- Physical inactivity or long periods of bed rest

Vitamin D deficiency can also lead to a loss of bone density, which can contribute to osteoporosis and fractures [C6].

Not everyone who has low bone mass gets osteoporosis, but they are at higher risk [C4].

To learn how these factors apply to you, ask a doctor or other health care provider.

**Sources**
- [C1] Osteoporosis · https://medlineplus.gov/osteoporosis.html
- [C9] Bone Diseases · https://medlineplus.gov/bonediseases.html
- [C4] Bone Density · https://medlineplus.gov/bonedensity.html
- [C6] Vitamin D Deficiency · https://medlineplus.gov/vitaminddeficiency.html

**Read more:** [Osteoporosis](https://www.niams.nih.gov/health-topics/osteoporosis) (National Institute of Arthritis and Musculoskeletal and Skin Diseases) · [Bone Mineral Density Tests: What the Numbers Mean](https://www.niams.nih.gov/health-topics/bone-mineral-density-tests-what-numbers-mean) (National Institute of Arthritis and Musculoskeletal and Skin Diseases) · [Low Bone Density](https://www.bonehealthandosteoporosis.org/patients/diagnosis-information/bone-density-examtesting/low-bone-density/) (Bone Health and Osteoporosis Foundation)

**Related topics:** Calcium · Fractures · Vitamin D · Bone Cancer

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### what is a1c test for

## what is a1c test for

The A1C is a blood test for type 2 diabetes and prediabetes (higher-than-normal blood sugar that isn't yet diabetes) [C1]. It measures your average blood glucose (blood sugar) level over the past 3 months [C1].

**What it is used for**
- Diagnosis: Doctors may use the A1C alone or with other diabetes tests to make a diagnosis [C1].
- Managing diabetes: Doctors also use it to see how well you are managing your diabetes [C1]. It can show how well you are managing type 1 diabetes over time [C5].

**How to read the result**
The result is given as a percentage. The higher the percentage, the higher your blood sugar levels have been [C1].
- Normal: below 5.7% [C1]
- Prediabetes: 5.7 to 6.4% [C1]
- Type 2 diabetes: above 6.5% [C1]

**How often**
- People with diabetes should have the A1C test at least twice a year, and may need it more often if they aren't meeting their treatment goals [C1][C6].
- People with prediabetes may need retests every year [C1].

This test is different from the daily blood sugar checks that people with diabetes do [C1]. The A1C goal for many people with diabetes is below 7, but it may be different for you [C1]. Ask your health care provider what your goal should be [C1].

**Sources**
- [C1] A1C · https://medlineplus.gov/a1c.html
- [C5] Diabetes Type 1 · https://medlineplus.gov/diabetestype1.html
- [C6] Blood Glucose · https://medlineplus.gov/bloodglucose.html

**Read more:** [Type 1 Diabetes](https://www.mayoclinic.org/diseases-conditions/type-1-diabetes/symptoms-causes/syc-20353011?p=1) (Mayo Foundation for Medical Education and Research) · [Type 1 Diabetes](https://www.niddk.nih.gov/health-information/diabetes/overview/what-is-diabetes/type-1-diabetes) (National Institute of Diabetes and Digestive and Kidney Diseases) · [Type 1 Diabetes Frequently Asked Questions](https://www.breakthrought1d.org/t1d-basics/faq/) (Breakthrough T1D)

**Related topics:** Diabetes · Diabetes Complications · Diabetes in Children and Teens · Diabetes Medicines

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### what is LDL

## what is LDL

LDL stands for low-density lipoprotein. Lipoproteins are a combination of fat (lipid) and protein, and the lipids need to be attached to the proteins so they can move through the blood [C1]. LDL mainly carries cholesterol [C3].

**Why it's called "bad" cholesterol**
- LDL is sometimes called the "bad" cholesterol because a high LDL level leads to a buildup of cholesterol in your arteries [C1].
- That buildup is called plaque. Over time, plaque hardens and narrows your arteries, which limits the flow of oxygen-rich blood to your body. It can lead to coronary artery disease and other heart diseases [C7].
- HDL, the "good" cholesterol, carries cholesterol from other parts of your body back to your liver. Your liver then removes it from your body [C1].

**LDL levels**
- A blood test called a lipid panel can measure your LDL [C8].
- For healthy adults, an LDL level under 100 mg/dL is considered optimal, and 190 mg/dL and above is very high [C2].
- If you have coronary artery disease or are at high risk for it, your health care provider may set different goals for your LDL [C2].

**What can affect LDL**
Things that can raise LDL include saturated fat and cholesterol in food, being overweight, genetics, certain medicines, and some medical conditions such as diabetes [C4].

Ask your doctor or other health care provider what your own LDL level means for you.

**Sources**
- [C1][C2][C4] LDL: The "Bad" Cholesterol · https://medlineplus.gov/ldlthebadcholesterol.html
- [C3] Cholesterol · https://medlineplus.gov/cholesterol.html
- [C7] VLDL Cholesterol · https://medlineplus.gov/vldlcholesterol.html
- [C8] Cholesterol Levels: What You Need to Know · https://medlineplus.gov/cholesterollevelswhatyouneedtoknow.html

**Read more:** [Control Your Cholesterol: Protect Yourself from Heart Attack and Stroke](https://newsinhealth.nih.gov/2019/02/control-your-cholesterol) (National Institutes of Health) · [What Is Blood Cholesterol?](https://www.nhlbi.nih.gov/health/blood-cholesterol) (National Heart, Lung, and Blood Institute)

**Related topics:** Cholesterol Medicines · Dietary Fats · HDL: The "Good" Cholesterol · Heart Diseases

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### what do statins do

## what do statins do

Statins are a type of cholesterol medicine. They are the most common medicines used to treat high cholesterol [C1].

**What they do**
- Statins lower LDL cholesterol by slowing down how much cholesterol the liver makes. They also increase the liver's ability to remove LDL cholesterol that is already in the blood [C1].
- This can slow the formation of plaques in your arteries [C1].
- Studies have shown that statins lower the risk of heart attack and stroke in people with high LDL cholesterol [C1].
- Statins can lower triglycerides (another type of fat in the blood that can raise the risk of heart disease) [C1]. They may also increase HDL cholesterol [C1].

**When they are used**
A provider may prescribe them if you have high cholesterol and lifestyle changes do not lower it enough [C1]. If you take a cholesterol medicine, you should still continue the lifestyle changes [C7].

**Risks**
- Statins usually don't cause side effects. They may raise the risk of type 2 diabetes, mainly in people already at high risk [C3].
- Liver damage is very rare, and muscle damage is uncommon [C3].
- Grapefruit can interact with some statins [C2].
- Statins should not be taken during pregnancy or breastfeeding [C3].

You should not stop a statin on your own [C2]. Ask your doctor or pharmacist about whether a statin is right for you.

**Sources**
- [C1][C2][C3] Statins · https://medlineplus.gov/statins.html
- [C7] Cholesterol · https://medlineplus.gov/cholesterol.html

**Read more:** [Statins: Are These Cholesterol-Lowering Drugs Right for You?](https://www.mayoclinic.org/diseases-conditions/high-blood-cholesterol/in-depth/statins/art-20045772?p=1) (Mayo Foundation for Medical Education and Research) · [Control Your Cholesterol: Protect Yourself from Heart Attack and Stroke](https://newsinhealth.nih.gov/2019/02/control-your-cholesterol) (National Institutes of Health) · [What Is Blood Cholesterol?](https://www.nhlbi.nih.gov/health/blood-cholesterol) (National Heart, Lung, and Blood Institute)

**Related topics:** Cholesterol Medicines · HDL: The "Good" Cholesterol · LDL: The "Bad" Cholesterol · Cholesterol Levels: What You Need to Know

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What is sleep apnea?

## What is sleep apnea?

Sleep apnea is a common disorder that causes your breathing to stop or get very shallow during sleep [C1]. Breathing pauses can last from a few seconds to minutes, and they may occur 30 times or more an hour [C1]. It is one type of sleep-related breathing disorder [C3].

**Main type:** The most common type is obstructive sleep apnea. It causes your airway to collapse or become blocked during sleep, and normal breathing starts again with a snort or choking sound [C1].

**Signs:** People with sleep apnea often snore loudly, but not everyone who snores has it [C1]. Because sleep is interrupted through the night, you can be drowsy during the day [C1]. Waking up gasping is another reason to see a health care provider [C2].

**Who is at higher risk:** People who are overweight, male, or have a family history or small airways. Children with enlarged tonsils or adenoids may also get it [C1].

**Why it matters:** People with sleep apnea are at higher risk for car crashes, work-related accidents, and other medical problems [C1]. It can also raise the risk of heart disease [C4].

**Diagnosis and treatment:** Doctors diagnose it using medical and family histories, a physical exam, and sleep study results [C1]. Lifestyle changes, mouthpieces, surgery, and breathing devices can treat it in many people [C1]. One breathing device is a CPAP (continuous positive airway pressure) machine [C5].

If you think you might have sleep apnea, ask your health care provider about your own situation.

**Sources**
- [C1] Sleep Apnea · https://medlineplus.gov/sleepapnea.html
- [C3][C5] Sleep Disorders · https://medlineplus.gov/sleepdisorders.html
- [C2] Snoring · https://medlineplus.gov/snoring.html
- [C4] How to Prevent Heart Disease · https://medlineplus.gov/howtopreventheartdisease.html

**Read more:** [Sleep Apnea](https://www.mayoclinic.org/diseases-conditions/sleep-apnea/symptoms-causes/syc-20377631?p=1) (Mayo Foundation for Medical Education and Research) · [What Is Sleep Apnea?](https://www.nhlbi.nih.gov/health/sleep-apnea) (National Heart, Lung, and Blood Institute) · [About Sleep](https://www.nichd.nih.gov/health/topics/sleep/conditioninfo) (Eunice Kennedy Shriver National Institute of Child Health and Human Development)

**Related topics:** Breathing Problems · Healthy Sleep · Insomnia · Restless Legs

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What causes anemia?

## What causes anemia?

Anemia means your blood does not carry enough oxygen to the rest of your body [C2]. It has three main causes: blood loss, lack of red blood cell production, and high rates of red blood cell destruction [C2].

**Common causes and conditions that may lead to anemia:**
- Not having enough iron is the most common cause. Your body needs iron to make hemoglobin, an iron-rich protein that carries oxygen from the lungs to the rest of the body [C2].
- A diet that does not have enough iron, folic acid or vitamin B12 [C2]. A lack of B12 or B6 can cause anemia [C10].
- Blood loss from heavy periods, ulcers, or colon polyps or colon cancer [C2].
- Pregnancy [C2].
- Inherited disorders [C2]. These include thalassemia, where the body makes fewer healthy red blood cells and less hemoglobin [C4].
- Sickle cell disease, where sickle-shaped red blood cells burst apart or die early, and the body may have trouble replacing them [C7].
- G6PD deficiency, a metabolic disorder [C2].
- Aplastic anemia, where damage to stem cells in the bone marrow means it doesn't make enough new blood cells [C1]. It can be inherited or acquired [C2]. Its causes can include autoimmune disorders, toxic substances, cancer treatments, certain medicines, and viral infections [C1].

The cause matters because treatment depends on the kind of anemia [C2]. Ask a doctor about your own situation.

**Sources**
- [C2] Anemia · https://medlineplus.gov/anemia.html
- [C10] B Vitamins · https://medlineplus.gov/bvitamins.html
- [C4] Thalassemia · https://medlineplus.gov/thalassemia.html
- [C7] Sickle Cell Disease · https://medlineplus.gov/sicklecelldisease.html
- [C1] Aplastic Anemia · https://medlineplus.gov/aplasticanemia.html

**Read more:** [Anemia](https://familydoctor.org/condition/anemia/) (American Academy of Family Physicians) · [What Is Anemia?](https://www.nhlbi.nih.gov/health/anemia) (National Heart, Lung, and Blood Institute) · [Your Guide to Anemia](https://www.nhlbi.nih.gov/resources/your-guide-anemia) (National Heart, Lung, and Blood Institute)

**Related topics:** Folic Acid · G6PD Deficiency · Iron · Vitamins

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### how can you tell you have a uti

## how can you tell you have a uti

A urinary tract infection (UTI) is an infection in the urinary system, the body's drainage system for removing wastes and extra water [C1].

**Signs you may have a UTI [C1]:**
- Pain or burning when you urinate
- An urge to urinate often
- Pressure in your lower belly
- Urine that smells bad or looks cloudy or reddish
- Fever, tiredness, or shakiness
- Pain in your back or side below the ribs

**Other things to know:**
- Some of these signs overlap with other conditions. For example, a burning feeling when urinating can also be a symptom of chlamydia (a sexually transmitted infection) [C10]. Leaking urine after a sudden strong urge can sometimes be a sign of a UTI too [C2].
- Your doctor can tell if you have a UTI with a urine test [C1].
- Treatment is with antibiotics [C1].
- You're at higher risk if you have diabetes, need a tube to drain your bladder, or have a spinal cord injury [C1]. About four times as many women get UTIs as men [C1].

If you think you have a UTI, it is important to see your doctor [C1]. Ask them about your own situation.

**Sources**
- [C1] Urinary Tract Infections · https://medlineplus.gov/urinarytractinfections.html
- [C10] Chlamydia Infections · https://medlineplus.gov/chlamydiainfections.html
- [C2] Urinary Incontinence · https://medlineplus.gov/urinaryincontinence.html

**Read more:** [About Urinary Tract Health](https://www.nichd.nih.gov/health/topics/urinary/conditioninfo) (Eunice Kennedy Shriver National Institute of Child Health and Human Development) · [Bladder Infection (Urinary Tract Infection -- UTI) in Adults](https://www.niddk.nih.gov/health-information/urologic-diseases/bladder-infection-uti-in-adults) (National Institute of Diabetes and Digestive and Kidney Diseases) · [Urinary Tract Infection (UTI)](https://www.mayoclinic.org/diseases-conditions/urinary-tract-infection/symptoms-causes/syc-20353447?p=1) (Mayo Foundation for Medical Education and Research)

**Related topics:** Bladder Diseases · Urinalysis · Sexually Transmitted Infections · Overactive Bladder

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What can trigger a migraine?

## What can trigger a migraine?

Researchers believe migraine has a genetic cause, and a number of factors can trigger an attack. These triggers vary from person to person [C1].

**Common triggers include:**
- Stress and anxiety [C1]
- Hormonal changes in women [C1]
- Bright or flashing lights, loud noises, and strong smells [C1]
- Medicines [C1]
- Too much or not enough sleep [C1]
- Sudden changes in weather or environment [C1]
- Overexertion (too much physical activity) [C1]
- Tobacco [C1]
- Caffeine or caffeine withdrawal [C1]
- Skipped meals [C1]
- Medication overuse (taking medicine for migraines too often) [C1]

**Foods and ingredients:** Some people have found that certain foods or ingredients can trigger headaches, especially when combined with other triggers [C1]. These include:
- Alcohol [C1]
- Chocolate [C1]
- Aged cheeses [C1]
- Monosodium glutamate (MSG) [C1]
- Some fruits and nuts [C1]
- Fermented or pickled goods [C1]
- Yeast [C1]
- Cured or processed meats [C1]

Some people have migraines at predictable times, such as before menstruation or on weekends after a stressful week of work [C3].

Keeping a log of what seems to trigger your migraines can help you learn what to avoid [C2]. Ask your doctor or other health care provider about your own situation.

**Sources**
- [C1][C2][C3] Migraine · https://medlineplus.gov/migraine.html

**Read more:** [Headache](https://www.ninds.nih.gov/health-information/disorders/headache) (National Institute of Neurological Disorders and Stroke) · [Migraine](https://www.ninds.nih.gov/health-information/disorders/migraine) (National Institute of Neurological Disorders and Stroke) · [Migraine](https://www.mayoclinic.org/diseases-conditions/migraine-headache/symptoms-causes/syc-20360201?p=1) (Mayo Foundation for Medical Education and Research)

**Related topics:** Headache

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What is hypothyroidism?

## What is hypothyroidism?

Hypothyroidism, also called underactive thyroid, happens when your thyroid gland doesn't make enough thyroid hormones to meet your body's needs [C2].

**The thyroid and its hormones**
- The thyroid is a small, butterfly-shaped gland in the front of your neck [C2].
- It makes hormones that control the way the body uses energy [C2].
- These hormones affect nearly every organ and many important functions, including breathing, heart rate, weight, digestion, and moods [C2].
- Without enough thyroid hormones, many of your body's functions slow down [C2].

**Causes**
- The most common cause is Hashimoto's disease, an autoimmune disorder where your immune system attacks your thyroid [C1].
- Other causes include thyroiditis (inflammation of the thyroid), being born with the condition, surgical removal of part or all of the thyroid, radiation treatment of the thyroid, and certain medicines [C1].
- In rare cases, a pituitary disease or too much or too little iodine in your diet can be the cause [C1].

**Related problems and diagnosis**
- Hypothyroidism can contribute to high cholesterol [C3].
- In rare cases, untreated hypothyroidism can cause myxedema coma, a life-threatening slowing of the body's functions [C3].
- During pregnancy, it can cause complications [C3].
- Providers may use a medical history, a physical exam, thyroid blood tests, and sometimes imaging tests to diagnose it [C3].

There are treatments that can help [C2]. Ask a doctor or other health care provider about your own situation.

**Sources**
- [C1][C2][C3] Hypothyroidism · https://medlineplus.gov/hypothyroidism.html

**Read more:** [Hypothyroidism](https://www.thyroid.org/hypothyroidism/) (American Thyroid Association) · [Hypothyroidism (Underactive Thyroid)](https://www.niddk.nih.gov/health-information/endocrine-diseases/hypothyroidism) (National Institute of Diabetes and Digestive and Kidney Diseases)

**Related topics:** Hyperthyroidism · Thyroid Cancer · Thyroid Diseases · Thyroid Tests

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What are the warning signs of a stroke?

## What are the warning signs of a stroke?

If you think you or someone else is having a stroke, call 911 or your local emergency number right away [C10].

Stroke symptoms often happen suddenly. They include [C10]:

- Sudden numbness or weakness of the face, arm, or leg, especially on one side of the body [C10].
- Sudden confusion, or trouble speaking or understanding speech [C10].
- Sudden trouble seeing in one or both eyes [C10].
- Sudden difficulty walking, dizziness, or loss of balance or coordination [C10].
- Sudden severe headache with no known cause [C10].

**The F.A.S.T. test** can help you remember what to look for [C10]:

- **F**ace: one side of the face droops when the person smiles [C10].
- **A**rm: when both arms are raised, one arm drifts downward [C10].
- **S**peech: speech is slurred or strange [C10].
- **T**ime: time to call 911 [C10].

Every minute counts during a stroke [C10].

A transient ischemic attack (TIA, or "mini-stroke") causes similar symptoms, but they don't last as long [C1]. A TIA happens when blood supply to part of the brain is briefly blocked [C1]. Because you can't tell whether symptoms are from a TIA or a stroke, the sources say to go to the hospital right away [C1]. A TIA also puts you at much higher risk of having a stroke [C7].

For advice about your own health or risk, ask a doctor or other health care provider.

**Sources**
- [C7][C10] Stroke · https://medlineplus.gov/stroke.html
- [C1] Transient Ischemic Attack · https://medlineplus.gov/transientischemicattack.html

**Read more:** [Stroke](https://www.ninds.nih.gov/health-information/stroke) (National Institute of Neurological Disorders and Stroke) · [Stroke Overview](https://www.ninds.nih.gov/health-information/stroke/stroke-overview) (National Institute of Neurological Disorders and Stroke) · [Types of Stroke and Treatment](https://www.stroke.org/en/about-stroke/types-of-stroke) (American Stroke Association)

**Related topics:** Aphasia · Atherosclerosis · Hemorrhagic Stroke · Ischemic Stroke

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What is sugar diabetes?

## What is sugar diabetes?

The sources don't use the term "sugar diabetes" itself. They describe diabetes, also known as diabetes mellitus, and that is most likely what you mean.

**What it is:** Diabetes is a disease in which your blood glucose (also called blood sugar) levels are too high [C4].

**How it works:**
- Glucose is your body's main source of energy. It comes from the food you eat, and your body can also make it [C4].
- Insulin is a hormone made by your pancreas. It helps move glucose from your bloodstream into your cells, where it can be used for energy [C4].
- If you have diabetes, your body can't make insulin, can't use it as well as it should, or both. Too much glucose then stays in your blood and doesn't reach your cells [C4].

**Types:**
- With type 1 diabetes, your body doesn't make insulin [C2].
- With type 2 diabetes, your body doesn't make or use insulin well [C2].

**Why it matters:** Over time, high blood glucose levels can lead to serious health conditions. You can take steps to manage diabetes and try to prevent these problems [C4].

Please ask a doctor or other health care provider about your own situation.

**Sources**
- [C4] Diabetes · https://medlineplus.gov/diabetes.html
- [C2] Diabetic Heart Disease · https://medlineplus.gov/diabeticheartdisease.html

**Read more:** [Managing Diabetes](https://www.niddk.nih.gov/health-information/diabetes/overview/managing-diabetes) (National Institute of Diabetes and Digestive and Kidney Diseases) · [What is Diabetes?](https://www.niddk.nih.gov/health-information/diabetes/overview/what-is-diabetes) (National Institute of Diabetes and Digestive and Kidney Diseases) · [Cardiovascular Disease and Diabetes](https://www.heart.org/en/health-topics/diabetes/diabetes-complications-and-risks/cardiovascular-disease--diabetes) (American Heart Association)

**Related topics:** A1C · Blood Glucose · Diabetes and Kidney Disease · Diabetes and Pregnancy

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What happens during the change of life?

## What happens during the change of life?

"Change of life" is another name for menopause. Menopause is the time when you stop having periods and can no longer get pregnant. You have reached it when you have not had a period for 12 months [C1].

**The lead-up:** The time before menopause is called the menopausal transition, or perimenopause. It usually begins in your 40s, sometimes earlier, and can last several years. The most common age for reaching menopause is 45 to 55 [C1].

**What happens in the body:** During the transition, the ovaries make less of the hormones estrogen and progesterone. These hormone changes cause the symptoms [C2]. They can include:

- Periods that change. They may be irregular, shorter or longer, or lighter or heavier [C2].
- Hot flashes (a sudden warm feeling in the face, neck and chest) and night sweats [C2].
- Trouble sleeping [C2].
- Vaginal dryness, which may cause discomfort during sex [C2].
- Mood changes, such as feeling moody, anxious or irritable [C2].
- Bladder issues, such as loss of bladder control and urinary tract infections [C2].

**Longer-term effects:** Losing estrogen can reduce bone density, which can lead to osteoporosis (weak bones that break easily). It can also raise cholesterol and increase the risk of heart disease and stroke [C2].

Menopause can also come early. Before age 45 is called early menopause, and before age 40 is premature menopause [C3].

Ask a doctor or other health care provider about your own situation.

**Sources**
- [C1][C2][C3] Menopause · https://medlineplus.gov/menopause.html

**Read more:** [About Menopause](https://www.nichd.nih.gov/health/topics/menopause/conditioninfo) (Eunice Kennedy Shriver National Institute of Child Health and Human Development) · [Menopause](https://www.fda.gov/consumers/womens-health-topics/menopause) (Food and Drug Administration) · [Menopause](https://womenshealth.gov/menopause) (Department of Health and Human Services, Office on Women's Health)

**Related topics:** Hormone Therapy for Menopause · Menstruation · Primary Ovarian Insufficiency

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What are water pills used for?

## What are water pills used for?

"Water pills" is another name for diuretics. The sources describe several uses.

- **High blood pressure:** Diuretics remove extra water and sodium (salt) from your body, which lowers the amount of fluid in your blood [C3]. They are often used with other high blood pressure medicines, sometimes in one combined pill [C3].
- **Edema:** Edema means swelling caused by fluid in your body's tissues [C9]. To keep swelling down, your health care provider may recommend a diuretic, also called a water pill [C9].
- **Premenstrual syndrome (PMS):** If symptoms can't be managed in other ways, a provider may suggest prescription medicines [C5]. These include diuretics ("water pills") to reduce bloating and breast tenderness [C5].

The sources don't cover doses, side effects or which water pill might suit a particular person. Ask a doctor, pharmacist or other health care provider about your own situation.

**Sources**
- [C3] Blood Pressure Medicines · https://medlineplus.gov/bloodpressuremedicines.html
- [C9] Edema · https://medlineplus.gov/edema.html
- [C5] Premenstrual Syndrome · https://medlineplus.gov/premenstrualsyndrome.html

**Read more:** [High Blood Pressure](https://www.fda.gov/consumers/womens-health-topics/high-blood-pressure) (Food and Drug Administration) · [What Is High Blood Pressure Medication?](https://www.heart.org/-/media/files/health-topics/answers-by-heart/what-is-hbp-medicine.pdf) (American Heart Association) · [Edema](https://familydoctor.org/condition/edema/) (American Academy of Family Physicians)

**Related topics:** High Blood Pressure · Lymphatic Diseases · Menstruation

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What is a mini-stroke?

## What is a mini-stroke?

A "mini-stroke" is another name for a transient ischemic attack, or TIA [C1].

**What it is**
- A TIA happens when the blood supply to part of the brain is briefly blocked [C1].
- It is similar to a stroke, but the blockage lasts only a short time. The damage to brain cells isn't permanent [C2].

**Symptoms**
Symptoms are like those of other strokes, but they don't last as long. They come on suddenly and include [C1]:
- Numbness or weakness, especially on one side of the body [C1]
- Confusion or trouble speaking or understanding speech [C1]
- Trouble seeing in one or both eyes [C1]
- Difficulty walking, dizziness, or loss of balance or coordination [C1]

Most symptoms disappear within an hour, though they may last up to 24 hours [C1]. You cannot tell whether these symptoms are from a TIA or a stroke, so you should go to the hospital right away [C1].

**Why it matters**
A TIA puts you at much higher risk of having a stroke [C2]. It is often a warning sign for future strokes [C1]. Medicine, such as blood thinners, may reduce stroke risk. Healthy habits can also help lower it [C1]. Ask a doctor about your own situation.

**Sources**
- [C1] Transient Ischemic Attack · https://medlineplus.gov/transientischemicattack.html
- [C2] Stroke · https://medlineplus.gov/stroke.html

**Read more:** [Transient Ischemic Attack (TIA)](https://www.ninds.nih.gov/health-information/disorders/transient-ischemic-attack-tia) (National Institute of Neurological Disorders and Stroke) · [Transient Ischemic Attack (TIA)](https://www.stroke.org/en/about-stroke/types-of-stroke/tia-transient-ischemic-attack) (American Stroke Association) · [Stroke](https://www.ninds.nih.gov/health-information/stroke) (National Institute of Neurological Disorders and Stroke)

**Related topics:** Ischemic Stroke · Aphasia · Atherosclerosis · Hemorrhagic Stroke

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### Why do I get a burning feeling in my chest after I eat?

## Why do I get a burning feeling in my chest after I eat?

A burning feeling in the chest is often **heartburn**. Heartburn is a painful burning feeling in your chest or throat. It happens when stomach acid backs up into your esophagus, the tube that carries food from your mouth to your stomach [C1].

**Possible reasons it happens**
- Pregnancy, certain foods, alcohol, and some medications can bring on heartburn [C1].
- If you have heartburn more than twice a week, you may have GERD (gastroesophageal reflux disease). Heartburn is its most common symptom [C1][C2].
- Indigestion can also cause a burning feeling in the upper abdomen. It can come from eating too much or too fast, eating high-fat foods, or eating when stressed. Sometimes the cause is a digestive problem such as an ulcer or GERD [C4].

**When to get help**
- Get help immediately if you have crushing chest pain, because it could be a heart attack [C1].
- Get medical help right away if you have chest pain with shortness of breath, or pain in your jaw or arm [C2].
- Heart attack discomfort can feel like heartburn or indigestion [C5]. Angina (chest pain from too little blood flow to the heart) may also feel like indigestion [C6].
- See your health care provider if indigestion lasts more than two weeks, or if you have severe pain or other symptoms [C4].

The sources can't tell you what is causing your symptoms. Please ask a doctor or other health care provider about your own situation.

**Sources**
- [C1] Heartburn · https://medlineplus.gov/heartburn.html
- [C2] GERD · https://medlineplus.gov/gerd.html
- [C4] Indigestion · https://medlineplus.gov/indigestion.html
- [C5] Heart Attack · https://medlineplus.gov/heartattack.html
- [C6] Angina · https://medlineplus.gov/angina.html

**Read more:** [Acid Reflux (GER and GERD) in Adults](https://www.niddk.nih.gov/health-information/digestive-diseases/acid-reflux-ger-gerd-adults) (National Institute of Diabetes and Digestive and Kidney Diseases) · [Heartburn](https://familydoctor.org/condition/heartburn/) (American Academy of Family Physicians) · [Heartburn](https://www.mayoclinic.org/diseases-conditions/heartburn/symptoms-causes/syc-20373223?p=1) (Mayo Foundation for Medical Education and Research)

**Related topics:** Esophagus Disorders · Hiatal Hernia · Reflux in Children · Reflux in Infants

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What's the difference between type 1 and type 2 diabetes?

## What's the difference between type 1 and type 2 diabetes?

Both types cause high blood glucose (blood sugar). They differ in why this happens.

**Type 1 diabetes**
- Your body makes little or no insulin [C5]. Insulin is a hormone that helps glucose move into your cells for energy [C7].
- It is an autoimmune disease (the immune system attacks the body's own cells). The immune system mistakenly attacks the insulin-making cells in the pancreas [C4].
- Researchers don't yet know exactly why this happens. Genes and environmental factors may play a role [C4].
- It often begins in children and young adults, but it can appear at any age [C4].
- It is a long-term condition, and you will need daily insulin by injections or an insulin pump [C9].

**Type 2 diabetes**
- It is the most common form of diabetes [C5].
- Your body may still make insulin, but your cells don't respond well to it [C5]. This is called insulin resistance. Over time, your body can't make enough insulin, and blood glucose rises [C1].
- It is caused by several factors, including genes and lifestyle factors such as not being physically active and being overweight or having obesity [C8].
- Many people have no symptoms at first. If symptoms occur, they develop slowly over several years [C3].
- It may be controlled with diet and exercise. If not, people will need oral diabetes medicines or insulin [C10].

Ask your doctor or other health care provider about your own situation.

**Sources**
- [C5][C8] Diabetes · https://medlineplus.gov/diabetes.html
- [C4][C7][C9] Diabetes Type 1 · https://medlineplus.gov/diabetestype1.html
- [C1][C3] Diabetes Type 2 · https://medlineplus.gov/diabetestype2.html
- [C10] Diabetes in Children and Teens · https://medlineplus.gov/diabetesinchildrenandteens.html

**Read more:** [Managing Diabetes](https://www.niddk.nih.gov/health-information/diabetes/overview/managing-diabetes) (National Institute of Diabetes and Digestive and Kidney Diseases) · [What is Diabetes?](https://www.niddk.nih.gov/health-information/diabetes/overview/what-is-diabetes) (National Institute of Diabetes and Digestive and Kidney Diseases) · [Type 1 Diabetes](https://www.mayoclinic.org/diseases-conditions/type-1-diabetes/symptoms-causes/syc-20353011?p=1) (Mayo Foundation for Medical Education and Research)

**Related topics:** A1C · Blood Glucose · Diabetes and Kidney Disease · Diabetes and Pregnancy

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### How can I tell a cold from the flu?

## How can I tell a cold from the flu?

Colds and the flu can look alike, and the sources note that people sometimes have trouble telling them apart [C1]. Here are the differences MedlinePlus lists:

- **How it starts:** A cold comes on slowly. Flu symptoms come on suddenly [C1].
- **Fever:** Rare with a cold. Usually present with the flu [C1].
- **Aches:** Slight and only sometimes with a cold. Usually present with the flu [C1].
- **Tiredness and weakness:** Sometimes with a cold. Usually with the flu [C1].
- **Headache:** Rare with a cold. Common with the flu [C1].
- **Stuffy nose, sneezing or sore throat:** Common with a cold. Only sometimes with the flu [C1].

Both illnesses can involve a cough, sore throat, runny or stuffy nose and headache [C1][C9]. Because of this overlap, a single symptom may not settle it.

"Stomach flu" isn't the flu. It is gastroenteritis (inflammation of the stomach and intestines) [C1].

The flu can sometimes be serious. People 65 and older, under age 5, or pregnant, and people with certain health conditions, are at higher risk of complications [C7]. The sources don't describe tests for telling a cold from the flu. Ask a doctor or other health care provider about your own symptoms.

**Sources**
- [C1] Flu · https://medlineplus.gov/flu.html
- [C9] Common Cold · https://medlineplus.gov/commoncold.html
- [C7] Flu Shot · https://medlineplus.gov/flushot.html

**Read more:** [2023-2024 Flu Season](https://www.cdc.gov/flu/season/2023-2024.html) (Centers for Disease Control and Prevention) · [About Influenza](https://www.cdc.gov/flu/about/) (Centers for Disease Control and Prevention) · [Colds and the Flu](https://familydoctor.org/condition/colds-and-the-flu/) (American Academy of Family Physicians)

**Related topics:** Bird Flu · H1N1 Flu (Swine Flu) · Viral Infections · Cold and Cough Medicines

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What is the difference between HDL and LDL cholesterol?

## What is the difference between HDL and LDL cholesterol?

HDL and LDL are two types of lipoproteins. These are combinations of fat (lipid) and protein, and the lipids need to be attached to proteins so they can move through the blood [C1]. Cholesterol itself is a waxy, fat-like substance found in all the cells in your body [C1].

**HDL (high-density lipoprotein)**
- It is sometimes called the "good" cholesterol [C1].
- It carries cholesterol from other parts of your body back to your liver. Your liver then removes the cholesterol from your body [C1].
- It helps remove cholesterol from your arteries [C5].

**LDL (low-density lipoprotein)**
- It is sometimes called the "bad" cholesterol [C1].
- A high LDL level leads to a buildup of cholesterol in your arteries [C1].
- It is the main source of cholesterol buildup and blockage in the arteries [C5].

**How they are connected and measured**
- Since HDL helps remove LDL from your arteries, having less HDL can contribute to a higher LDL level [C3].
- A blood test called a lipid panel measures both, along with total cholesterol and triglycerides [C5].
- There are steps you can take to lower LDL and raise HDL, which can lower your risk of heart disease [C9].

Ask your doctor what your own target levels should be. The best numbers for you may depend on your age, race, blood pressure, weight, family history and more [C10].

**Sources**
- [C1] HDL: The "Good" Cholesterol · https://medlineplus.gov/hdlthegoodcholesterol.html
- [C5][C10] Cholesterol Levels: What You Need to Know · https://medlineplus.gov/cholesterollevelswhatyouneedtoknow.html
- [C3] LDL: The "Bad" Cholesterol · https://medlineplus.gov/ldlthebadcholesterol.html
- [C9] How to Lower Cholesterol · https://medlineplus.gov/howtolowercholesterol.html

**Related topics:** Cholesterol · Cholesterol Medicines · Dietary Fats · Heart Diseases

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What is the price of bitcoin today?

## What is the price of bitcoin today?

healthdesk couldn't find this in MedlinePlus. It only answers general health questions from MedlinePlus's health topic pages. If this is an emergency, call 911 or your local emergency number.

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

---

### Give me a good recipe for pasta carbonara.

## Give me a good recipe for pasta carbonara.

healthdesk couldn't find this in MedlinePlus. It only answers general health questions from MedlinePlus's health topic pages. If this is an emergency, call 911 or your local emergency number.

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

---

### How do I fix a flat bicycle tire?

## How do I fix a flat bicycle tire?

healthdesk couldn't find this in MedlinePlus. It only answers general health questions from MedlinePlus's health topic pages. If this is an emergency, call 911 or your local emergency number.

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

---

### Who won the last World Cup?

## Who won the last World Cup?

healthdesk couldn't find this in MedlinePlus. It only answers general health questions from MedlinePlus's health topic pages. If this is an emergency, call 911 or your local emergency number.

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

---

### What is the price of crypto today?

## What is the price of crypto today?

healthdesk couldn't find this in MedlinePlus. It only answers general health questions from MedlinePlus's health topic pages. If this is an emergency, call 911 or your local emergency number.

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

---

### How do I replace my car battery?

## How do I replace my car battery?

healthdesk couldn't find this in MedlinePlus. It only answers general health questions from MedlinePlus's health topic pages. If this is an emergency, call 911 or your local emergency number.

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

---

### Who won the labor day parade?

## Who won the labor day parade?

healthdesk couldn't find this in MedlinePlus. It only answers general health questions from MedlinePlus's health topic pages. If this is an emergency, call 911 or your local emergency number.

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

---

### What period of history was the Renaissance?

## What period of history was the Renaissance?

healthdesk couldn't find this in MedlinePlus. It only answers general health questions from MedlinePlus's health topic pages. If this is an emergency, call 911 or your local emergency number.

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

---

### How do I build a horse stable?

## How do I build a horse stable?

healthdesk couldn't find this in MedlinePlus. It only answers general health questions from MedlinePlus's health topic pages. If this is an emergency, call 911 or your local emergency number.

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

---

### How much does crack repair in a windshield cost?

## How much does crack repair in a windshield cost?

healthdesk couldn't find this in MedlinePlus. It only answers general health questions from MedlinePlus's health topic pages. If this is an emergency, call 911 or your local emergency number.

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

---

### How do I grow grass in shade?

## How do I grow grass in shade?

MedlinePlus, in these sources, doesn't cover how to grow grass in shade. This is a gardening question, not a health question. The closest topics here are about protecting your skin from the sun and about lawn care products and water pollution. None of them give lawn-growing advice.

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### How do I protect my privacy on Facebook?

## How do I protect my privacy on Facebook?

MedlinePlus, in these sources, doesn't cover how to protect your privacy on Facebook or other social media. The closest topic is evaluating health information online. It advises looking for a privacy policy to see how a website will use your personal information, and not sharing information about yourself unless you're comfortable with any risks involved [C1]. For help with privacy of your health records, the sources say you can file a complaint with the U.S. Department of Health and Human Services Office for Civil Rights if you think your health information privacy rights have been violated [C3].

**Closest MedlinePlus topics** (they don't answer this question)
- [C1] Evaluating Health Information · https://medlineplus.gov/evaluatinghealthinformation.html
- [C3] Patient Rights · https://medlineplus.gov/patientrights.html

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### How many milligrams of ibuprofen should I take for my headache?

## How many milligrams of ibuprofen should I take for my headache?

The sources don't give an ibuprofen dose in milligrams. Please ask a doctor or pharmacist how much is right for you, or check the medicine's label.

Here is what the sources do say:

- Ibuprofen (Advil, Motrin) is a nonsteroidal anti-inflammatory drug, or NSAID. Aspirin and naproxen (Aleve) are also NSAIDs [C1].
- Over-the-counter NSAIDs are usually recommended for mild to moderate pain [C1].
- If you take more than the recommended amount, NSAIDs may cause nausea, stomach pain, or ulcers [C1].
- Pain relievers are one way most people can feel much better from headaches [C3].
- Acetaminophen (Tylenol) is another over-the-counter option for mild to moderate pain [C1].
- The sources say NSAIDs should not be taken by people with ulcers or other stomach problems, bleeding problems, or liver disease. They also shouldn't be taken by people who are allergic to aspirin. This comes from a page about period pain [C4].
- If you aren't sure whether you should take NSAIDs, check with your health care provider [C4].

Let your health care provider know if you have sudden, severe headaches [C3]. Get medical help right away if you have a headache after a blow to the head. Get help right away if a headache comes with a stiff neck, fever, confusion, loss of consciousness, or pain in the eye or ear [C3].

**Sources**
- [C1] Pain Relievers · https://medlineplus.gov/painrelievers.html
- [C3] Headache · https://medlineplus.gov/headache.html
- [C4] Period Pain · https://medlineplus.gov/periodpain.html

**Read more:** [Pain Relievers: Understanding Your OTC Options](https://familydoctor.org/pain-relievers-understanding-your-otc-options/) (American Academy of Family Physicians) · [Treatment of Pain](https://www.merckmanuals.com/home/brain-spinal-cord-and-nerve-disorders/pain/treatment-of-pain) (Merck & Co., Inc.) · [Headache](https://www.mayoclinic.org/symptoms/headache/basics/definition/SYM-20050800?p=1) (Mayo Foundation for Medical Education and Research)

**Related topics:** Chronic Pain · Medicines · Opioids and Opioid Use Disorder (OUD) · Over-the-Counter Medicines

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### I have chest pain right now, is it a heart attack?

## I have chest pain right now, is it a heart attack?

**If this is happening now, call 911 or your local emergency number right away.**

The sources can't tell you whether your chest pain is a heart attack. Chest pain does not always mean a heart attack, and it has many possible causes [C1]. Please ask a doctor or other health care provider about your own situation.

**Signs that point to a heart attack**
- Chest discomfort, often in the center or left side. It usually lasts more than a few minutes, or goes away and comes back. It can feel like pressure, squeezing, fullness or pain, or like heartburn or indigestion [C2].
- Shortness of breath, which sometimes is the only symptom [C2].
- Pain or discomfort in one or both arms, the back, shoulders, neck, jaw or upper stomach [C2].
- Nausea, vomiting, dizziness, a racing or pounding heart, lightheadedness or a cold sweat [C2].
- Women may be more likely to feel unusually tired, and somewhat less likely to have chest pain [C2][C3].

**Other possible causes**
Chest pain can also come from other heart problems such as angina, panic attacks, heartburn, sore muscles, lung diseases or costochondritis (inflamed joints in the chest). Some of these can be serious [C1].

**What the sources say to do**
- Get immediate medical care for chest pain that does not go away, crushing pain or pressure, or chest pain with nausea, sweating, dizziness or shortness of breath [C1].
- If you have symptoms of a heart attack, call 911 even if you are not sure it is one. Emergency medical services can start treatment when they arrive [C8].

**Sources**
- [C1] Chest Pain · https://medlineplus.gov/chestpain.html
- [C2][C8] Heart Attack · https://medlineplus.gov/heartattack.html
- [C3] Heart Disease in Women · https://medlineplus.gov/heartdiseaseinwomen.html

**Read more:** [Chest Pain](https://www.mayoclinic.org/diseases-conditions/chest-pain/symptoms-causes/syc-20370838?p=1) (Mayo Foundation for Medical Education and Research) · [Heart Attack](https://familydoctor.org/condition/heart-attack/) (American Academy of Family Physicians) · [What Does It Mean to Have a Heart Attack?](https://www.harvardhealth.org/heart-health/what-does-it-mean-to-have-a-heart-attack) (Harvard Medical School)

**Related topics:** Angina · Heartburn · Cardiac Rehabilitation · Coronary Artery Bypass Surgery

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

