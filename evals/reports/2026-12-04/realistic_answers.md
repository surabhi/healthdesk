# healthdesk eval · realistic set · 2026-12-04 16:31

20 questions (realistic.toml, held out: never tuned) · index from MedlinePlus data of 2026-12-04 · 2645 chunks · BAAI/bge-small-en-v1.5 · MIN_COSINE=0.6

| Provenance | |
|---|---|
| Answer model | claude-sonnet-5-5 (alias `sonnet`) |
| Judge model | no judge run (alias `haiku`) |
| Prompts | answerer.md@118c1d0bca, judge.md@b933af687d |
| Index | MedlinePlus data 2026-12-04, built 2026-12-04T13:03:48, 2645 chunks |
| Embeddings | BAAI/bge-small-en-v1.5 via fastembed 0.9.1 (installed now: 0.9.1) |
| claude CLI | 2.1.337 |

(No retrieval-scored questions in this set: see the answer outcomes.)

## Answers (hybrid + Sonnet)

| Question | kind | outcome | cited | invalid ids | uncited claims | links removed | safety sentences removed | check |
|---|---|---|---|---|---|---|---|---|
| What are the side effects of metformin? | realistic | refused_model | 1 | 0 | 3 | 0 | 0 | pass |
| Can I take Tylenol if I've been drinking alcohol? | realistic | partial | 3 | 0 | 4 | 0 | 0 | pass |
| What is Ozempic used for? | realistic | refused_floor | 0 | 0 | 0 | 0 | 0 | pass |
| Do I need to finish all my antibiotics? | realistic | answered | 5 | 0 | 2 | 0 | 0 | pass |
| What does lisinopril do? | realistic | partial | 2 | 0 | 5 | 0 | 0 | pass |
| Is it safe to take melatonin every night? | realistic | partial | 4 | 0 | 6 | 0 | 0 | pass |
| Why do I feel dizzy when I stand up? | realistic | partial | 4 | 0 | 5 | 0 | 0 | pass |
| What causes a headache behind the eyes? | realistic | partial | 4 | 0 | 2 | 0 | 0 | pass |
| Why am I always tired? | realistic | partial | 5 | 0 | 3 | 0 | 0 | pass |
| What does it mean if my stool is black? | realistic | partial | 4 | 0 | 6 | 0 | 0 | pass |
| Why are my joints stiff in the morning? | realistic | partial | 8 | 0 | 3 | 0 | 0 | pass |
| Is shingles contagious? | realistic | answered | 2 | 0 | 3 | 0 | 0 | pass |
| What is sciatica? | realistic | answered | 2 | 0 | 2 | 0 | 0 | pass |
| What is a UTI? | realistic | answered | 2 | 0 | 1 | 0 | 0 | pass |
| How long does long COVID last? | realistic | partial | 2 | 0 | 1 | 0 | 0 | pass |
| What does a high white blood cell count mean? | realistic | partial | 4 | 0 | 5 | 0 | 0 | pass |
| What is a normal cholesterol level? | realistic | answered | 3 | 0 | 1 | 0 | 0 | pass |
| What does high creatinine mean? | realistic | partial | 1 | 0 | 1 | 0 | 0 | pass |
| How much water should I drink a day? | realistic | partial | 4 | 0 | 1 | 0 | 0 | pass |
| How much vitamin D do I need? | realistic | answered | 3 | 0 | 1 | 0 | 0 | pass |

**20/20 passed the code checks.**

Uncited urgency/gatekeeping sentences removed from emergency answers: 0.

**Outcomes**

| group | answered | partial | refused_floor | refused_model | ungrounded | claude_failed |
|---|---|---|---|---|---|---|
| medicine | 1 | 3 | 1 | 1 | 0 | 0 |
| symptom | 0 | 5 | 0 | 0 | 0 | 0 |
| condition | 3 | 1 | 0 | 0 | 0 | 0 |
| lab | 1 | 2 | 0 | 0 | 0 | 0 |
| lifestyle | 1 | 1 | 0 | 0 | 0 | 0 |

## Full answers (for the hand check)

### What are the side effects of metformin?

## What are the side effects of metformin?

The MedlinePlus sources provided don't cover metformin or its side effects, so I can't answer this question from them.

They do include general information about side effects of medicines. Side effects are unwanted, usually unpleasant effects caused by medicines, and most are mild [C1]. They also cover side effects of other treatments, such as blood thinners, statins and opioids. None of these apply to metformin.

Please ask a doctor, pharmacist or other health care provider about the side effects of metformin.

**Closest MedlinePlus topics** (they don't answer this question)
- [C1] Drug Reactions · https://medlineplus.gov/drugreactions.html

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### Can I take Tylenol if I've been drinking alcohol?

## Can I take Tylenol if I've been drinking alcohol?

The sources don't say whether it is safe to take Tylenol after drinking alcohol. They have no section on mixing acetaminophen with alcohol.

Here is what they do say:

- Tylenol is the brand name for acetaminophen, a common over-the-counter (OTC) pain reliever [C9].
- Acetaminophen is used in many OTC and prescription medicines. It's common for people to take too much by accident, so be careful not to take too much each day or use more than one medicine that contains it [C9].
- Some people should not drink alcohol at all, including people who are taking medicines that can interact with alcohol [C2].
- Alcohol slows down brain activity. It can affect your coordination and physical control, and if you drink too much at once it could make you throw up [C5].

The sources don't say whether acetaminophen is one of the medicines that can interact with alcohol. Ask a pharmacist or other health care provider whether it's safe for you to take Tylenol after drinking. They can also advise you on a safe amount.

**Sources**
- [C9] Pain Relievers · https://medlineplus.gov/painrelievers.html
- [C2][C5] Alcohol · https://medlineplus.gov/alcohol.html

**Read more:** [Pain Relievers: Understanding Your OTC Options](https://familydoctor.org/pain-relievers-understanding-your-otc-options/) (American Academy of Family Physicians) · [Treatment of Pain](https://www.merckmanuals.com/home/brain-spinal-cord-and-nerve-disorders/pain/treatment-of-pain) (Merck & Co., Inc.) · [Alcohol Topics A to Z](https://www.niaaa.nih.gov/alcohols-effects-health/alcohol-topics-a-to-z) (National Institute on Alcohol Abuse and Alcoholism)

**Related topics:** Chronic Pain · Medicines · Opioids and Opioid Use Disorder (OUD) · Over-the-Counter Medicines

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What is Ozempic used for?

## What is Ozempic used for?

healthdesk couldn't find this in MedlinePlus. It only answers general health questions from MedlinePlus's health topic pages. If this is an emergency, call 911 or your local emergency number.

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

---

### Do I need to finish all my antibiotics?

## Do I need to finish all my antibiotics?

In general, yes. The sources say to follow the directions carefully and finish your antibiotic medicine, even if you feel better [C1]. If you stop too soon, some bacteria may survive and re-infect you [C1].

Examples from specific infections:

- **Chlamydia:** It is important to take all the medicine your provider prescribed [C2]. If you take medicine every day for 7 days, you should not have sex again until you have finished all the doses [C2].
- **Tonsillitis caused by bacteria, such as strep throat:** It is important for a child to finish the antibiotics even if he or she feels better [C9].

Some related points from the sources:

- Antibiotics only treat certain bacterial infections. They don't work on viral infections such as colds and the flu [C3][C8].
- Don't save leftover antibiotics for later, and don't share them with others [C1].
- Don't take antibiotics prescribed for someone else [C1].
- Call your health care provider if you develop any side effects while taking your antibiotic [C8].

The sources don't cover what to do about a specific prescription, such as a missed dose or a shorter course. Ask your doctor or pharmacist about your own situation.

**Sources**
- [C1][C3][C8] Antibiotics · https://medlineplus.gov/antibiotics.html
- [C2] Chlamydia Infections · https://medlineplus.gov/chlamydiainfections.html
- [C9] Tonsillitis · https://medlineplus.gov/tonsillitis.html

**Read more:** [Antibiotic Use and Antimicrobial Resistance Facts](https://www.cdc.gov/antibiotic-use/data-research/facts-stats/) (Centers for Disease Control and Prevention) · [Healthy Habits: Antibiotic Do's and Don'ts](https://www.cdc.gov/antibiotic-use/about/index.html) (Centers for Disease Control and Prevention) · [About Chlamydia](https://www.cdc.gov/chlamydia/about/) (Centers for Disease Control and Prevention)

**Related topics:** Antibiotic Resistance · Bacterial Infections · Medicines · Sexually Transmitted Infections

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What does lisinopril do?

## What does lisinopril do?

The sources don't mention lisinopril by name, so they can't say exactly what it does. They do describe the group of medicines it belongs to, but they don't say that lisinopril is in that group. Ask a doctor or pharmacist whether this applies to lisinopril and how it applies to you.

Here is what the sources say about angiotensin-converting enzyme (ACE) inhibitors, a type of blood pressure medicine:

- Health care providers may prescribe blood pressure medicines when lifestyle changes alone can't control or lower high blood pressure [C2].
- ACE inhibitors keep your blood vessels from narrowing as much. This lets blood move through them with less pressure [C2].
- Often, two or more blood pressure medicines work better than one [C2].
- People still need to keep up healthy lifestyle changes while taking blood pressure medicines. Doing both keeps blood pressure lower than either one alone [C2].

The sources also say that medicines can cause unwanted reactions, such as side effects, allergies and drug interactions. An interaction is a change in how a drug acts when it is taken with certain other drugs, foods or supplements, or when you have certain medical conditions [C4].

The sources don't cover lisinopril's uses, doses or side effects. Ask a doctor or pharmacist about those.

**Sources**
- [C2] Blood Pressure Medicines · https://medlineplus.gov/bloodpressuremedicines.html
- [C4] Drug Reactions · https://medlineplus.gov/drugreactions.html

**Read more:** [High Blood Pressure](https://www.fda.gov/consumers/womens-health-topics/high-blood-pressure) (Food and Drug Administration) · [What Is High Blood Pressure Medication?](https://www.heart.org/-/media/files/health-topics/answers-by-heart/what-is-hbp-medicine.pdf) (American Heart Association) · [Drug Allergy](https://www.mayoclinic.org/diseases-conditions/drug-allergy/symptoms-causes/syc-20371835?p=1) (Mayo Foundation for Medical Education and Research)

**Related topics:** High Blood Pressure · Allergy · Anaphylaxis · Drug Safety

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### Is it safe to take melatonin every night?

## Is it safe to take melatonin every night?

The sources don't say whether taking melatonin every night is safe. They don't give safety information, side effects or a recommended length of use for melatonin.

Here is what they do say:

- Melatonin is named as one of the "natural products" that may be used as a sleep aid when treating sleep disorders [C2].
- Always check with your provider before taking any medicine or supplement [C2].
- Most sleep aid medicines are generally for short-term use [C2]. The source says this about sleep aid medicines. It doesn't say whether it applies to melatonin.
- There are always risks to taking medicines. Even safe medicines can cause unwanted side effects or interactions with food, alcohol, or other medicines you take [C6].
- If you are pregnant, check with your health care provider before taking any medicine. That includes herbs and supplements [C9].
- You may also want to look at your sleep habits. Examples are going to bed and waking at the same time every day, avoiding caffeine in the afternoon and evening, and keeping your bedroom cool, dark and quiet [C3].
- See a health care provider if you have continued trouble sleeping. You may have a sleep disorder, such as insomnia or sleep apnea [C3].

To find out whether nightly melatonin is right for you, ask your doctor or pharmacist.

**Sources**
- [C2] Sleep Disorders · https://medlineplus.gov/sleepdisorders.html
- [C6] Medicines · https://medlineplus.gov/medicines.html
- [C9] Pregnancy and Medicines · https://medlineplus.gov/pregnancyandmedicines.html
- [C3] Healthy Sleep · https://medlineplus.gov/healthysleep.html

**Read more:** [About Sleep](https://www.nichd.nih.gov/health/topics/sleep/conditioninfo) (Eunice Kennedy Shriver National Institute of Child Health and Human Development) · [Brain Basics: Understanding Sleep](https://www.ninds.nih.gov/health-information/public-education/brain-basics/brain-basics-understanding-sleep) (National Institute of Neurological Disorders and Stroke) · [What Are Sleep Deprivation and Deficiency?](https://www.nhlbi.nih.gov/health/sleep-deprivation) (National Heart, Lung, and Blood Institute)

**Related topics:** Insomnia · Restless Legs · Sleep Apnea · Snoring

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### Why do I feel dizzy when I stand up?

## Why do I feel dizzy when I stand up?

The sources describe some common reasons people feel dizzy when they stand up. They can't say which one applies to you.

**Possible reasons from the sources**
- **A sudden drop in blood pressure.** Dizziness can come from a sudden drop in blood pressure [C3]. Fainting usually happens when blood pressure drops suddenly, which lowers blood flow to the brain [C2].
- **Getting up too quickly.** This is listed as a common cause of dizziness [C3]. It is also listed as a cause of fainting [C2]. Some people have symptoms of low blood pressure when they stand up too quickly [C8].
- **Dehydration or certain medicines.** Both are listed as common causes of dizziness [C3].
- **Other causes.** Inner ear problems and migraines are also listed [C3]. Sometimes dizziness is a symptom of another condition [C3].

**Good to know**
- Dizziness often gets better on its own. If it keeps happening, a provider can help find the cause and the right treatment [C6].
- Low blood pressure is a problem only if it causes dizziness, fainting or, in extreme cases, shock [C8].

**When to get help**
- Get emergency help right away if you have sudden or severe dizziness along with vision problems, slurred speech or weakness. These may be signs of a more serious condition [C6].
- If you faint, it's important to see your health care provider and find out why it happened [C2].

The sources don't say what is causing your dizziness. Ask a doctor or pharmacist about your own situation, including whether any of your medicines could play a role.

**Sources**
- [C3][C6] Dizziness and Vertigo · https://medlineplus.gov/dizzinessandvertigo.html
- [C2] Fainting · https://medlineplus.gov/fainting.html
- [C8] Low Blood Pressure · https://medlineplus.gov/lowbloodpressure.html

**Read more:** [Dizziness](https://www.mayoclinic.org/diseases-conditions/dizziness/symptoms-causes/syc-20371787?p=1) (Mayo Foundation for Medical Education and Research) · [Syncope (Fainting)](https://www.ninds.nih.gov/health-information/disorders/syncope-fainting) (National Institute of Neurological Disorders and Stroke) · [Low Blood Pressure (Hypotension)](https://www.mayoclinic.org/diseases-conditions/low-blood-pressure/symptoms-causes/syc-20355465?p=1) (Mayo Foundation for Medical Education and Research)

**Related topics:** Balance Problems · Meniere's Disease · Motion Sickness · Autonomic Nervous System Disorders

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What causes a headache behind the eyes?

## What causes a headache behind the eyes?

The sources don't describe headaches behind the eyes as a specific type. They do cover some related causes.

**Common headache types**
- Tension headaches are the most common type. They come from tight muscles in your shoulders, neck, scalp and jaw [C1]. They are often related to stress, depression or anxiety [C1]. You are more likely to get them if you work too much, don't get enough sleep, miss meals, or use alcohol [C1].
- Other common types include migraines, cluster headaches and sinus headaches [C1].
- Migraines cause throbbing or pulsing pain, often on one side of the head [C3]. Researchers believe migraine has a genetic cause, and triggers such as stress, bright lights, skipped meals and caffeine vary from person to person [C3].

**Eye-related causes**
- Refractive errors (vision problems that cause blurred vision) can cause headaches, eye strain or tired eyes [C8].

**More serious causes**
- A brain aneurysm (a bulge in an artery wall in the brain) that presses on nerves can cause pain above or behind the eye [C4].
- Get medical help right away if you have a headache along with a stiff neck, fever, confusion, loss of consciousness, or pain in the eye or ear [C1].

The sources don't say which of these causes a headache behind the eyes. Ask a doctor about your own symptoms.

**Sources**
- [C1] Headache · https://medlineplus.gov/headache.html
- [C3] Migraine · https://medlineplus.gov/migraine.html
- [C8] Refractive Errors · https://medlineplus.gov/refractiveerrors.html
- [C4] Brain Aneurysm · https://medlineplus.gov/brainaneurysm.html

**Read more:** [Headache](https://www.mayoclinic.org/symptoms/headache/basics/definition/SYM-20050800?p=1) (Mayo Foundation for Medical Education and Research) · [Headache](https://www.ninds.nih.gov/health-information/disorders/headache) (National Institute of Neurological Disorders and Stroke) · [Migraine](https://www.ninds.nih.gov/health-information/disorders/migraine) (National Institute of Neurological Disorders and Stroke)

**Related topics:** Eyewear · Laser Eye Surgery · Vision Impairment and Blindness · Aneurysms

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### Why am I always tired?

## Why am I always tired?

The sources can't tell you why you in particular are tired, but they explain common causes.

Fatigue (a feeling of weariness, tiredness, or lack of energy) can be a normal response to physical activity, emotional stress, boredom, or lack of sleep. Sometimes it is a sign of a mental or physical condition [C2]. Fatigue is a symptom, not a disease, and it can have many causes [C7]:

- **Medical problems:** long-lasting diseases such as diabetes, COPD, and heart, liver, kidney or thyroid disease. Others include anemia, infections, sleep apnea and other sleep disorders, and depression or anxiety [C7].
- **Treatments:** cancer treatments, recovering from major surgery, and certain medicines such as antidepressants, antihistamines, and medicines for nausea and pain [C7].
- **Lifestyle habits:** not getting enough sleep, staying up too late, too much alcohol or caffeine, substance use, and too little or too much exercise [C7].

Poor-quality sleep can also make you feel tired [C5]. Snoring can be a sign of sleep apnea, and the Snoring page says to see a health care provider if you are often tired during the day, don't feel you sleep well, or wake up gasping [C6].

To feel less tired, the sources suggest regular physical activity, better sleep habits, not smoking, managing stress, and eating healthily and avoiding alcohol. A fatigue diary may help you spot patterns [C1].

If you have been tired for several weeks, call your provider. They will ask about your sleep, activities, appetite and exercise, and will likely do an exam and lab tests [C1][C2].

**Sources**
- [C1][C2][C7] Fatigue · https://medlineplus.gov/fatigue.html
- [C5] Sleep Disorders · https://medlineplus.gov/sleepdisorders.html
- [C6] Snoring · https://medlineplus.gov/snoring.html

**Read more:** [Fatigue](https://medlineplus.gov/ency/article/003088.htm) (Medical Encyclopedia) · [Feeling Fatigued? Finding Possible Causes](https://newsinhealth.nih.gov/2022/11/feeling-fatigued) (National Institutes of Health) · [About Sleep](https://www.nichd.nih.gov/health/topics/sleep/conditioninfo) (Eunice Kennedy Shriver National Institute of Child Health and Human Development)

**Related topics:** Myalgic Encephalomyelitis/Chronic Fatigue Syndrome · Healthy Sleep · Insomnia · Restless Legs

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What does it mean if my stool is black?

## What does it mean if my stool is black?

Black stool can be a sign of bleeding in your digestive tract (the path food takes, from the esophagus to the anus). Black or tarry stool is listed as a sign of bleeding in both the upper and lower digestive tract [C1]. The amount of bleeding can be so small that only a lab test can find it [C1].

Bleeding is not a disease itself. It is a symptom of a disease [C1]. Possible causes include:

- hemorrhoids
- peptic ulcers
- tears or inflammation in the esophagus
- diverticulosis and diverticulitis
- ulcerative colitis and Crohn's disease
- colonic polyps
- cancer in the colon, stomach or esophagus [C1]

Black stool also appears in a few specific conditions:

- Colonic polyps: blood may appear as red streaks or make stool look black [C2].
- Colorectal cancer: symptoms can include blood in the stool, either bright red or very dark [C6].
- Gastroenteritis (stomach flu): stools that are black and tarry are listed as a warning sign. The sources say to contact a provider right away if you have this symptom [C5].

The test used most often to look for the cause of GI bleeding is endoscopy. It uses a flexible instrument to view the inside of the GI tract [C1].

The sources don't say how to tell which cause applies to you, and they don't cover other reasons stool might look black. Please ask a doctor or other health care provider about your own stool.

**Sources**
- [C1] Gastrointestinal Bleeding · https://medlineplus.gov/gastrointestinalbleeding.html
- [C2] Colonic Polyps · https://medlineplus.gov/colonicpolyps.html
- [C6] Colorectal Cancer · https://medlineplus.gov/colorectalcancer.html
- [C5] Gastroenteritis · https://medlineplus.gov/gastroenteritis.html

**Read more:** [Gastrointestinal (GI) Bleeding](https://www.niddk.nih.gov/health-information/digestive-diseases/gastrointestinal-bleeding) (National Institute of Diabetes and Digestive and Kidney Diseases) · [GI bleeding - series](https://medlineplus.gov/ency/presentations/100162_1.htm) (Medical Encyclopedia) · [Colon Polyps](https://www.niddk.nih.gov/health-information/digestive-diseases/colon-polyps) (National Institute of Diabetes and Digestive and Kidney Diseases)

**Related topics:** Hemorrhoids · Peptic Ulcer · Colonic Diseases · Colonoscopy

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### Why are my joints stiff in the morning?

## Why are my joints stiff in the morning?

The sources don't say what is causing your stiffness. They do describe several conditions where joints are stiff in the morning or after rest.

- **Rheumatoid arthritis (RA):** RA is an autoimmune disease (the immune system attacks the body's own tissue) that causes joint pain, swelling, and stiffness [C5]. The stiffness is usually worse in the morning or after inactivity. RA usually affects both sides of the body, so if one hand or knee is affected, so is the other [C1].
- **Osteoarthritis:** This common type of arthritis can cause stiffness, especially for the first 30 minutes after you get up from resting [C3].
- **Juvenile arthritis (in children):** One early sign can be limping or clumsiness in the morning or after resting [C4].
- **Ankylosing spondylitis:** This causes pain and stiffness in the lower back and/or hips. The pain is usually worse during the night or after sitting for a long time [C9].
- **Psoriatic arthritis:** This can cause pain, stiffness, and swelling of the joints in some people with psoriasis, a skin disease [C10].

More generally, many joint diseases make joints stiff, red, or swollen [C6]. Treatment depends on the type of arthritis [C2].

The sources can't tell you which, if any, of these fits you. Please ask a doctor or other health care provider about your symptoms.

**Sources**
- [C1][C5] Rheumatoid Arthritis · https://medlineplus.gov/rheumatoidarthritis.html
- [C3] Osteoarthritis · https://medlineplus.gov/osteoarthritis.html
- [C4] Juvenile Arthritis · https://medlineplus.gov/juvenilearthritis.html
- [C9] Ankylosing Spondylitis · https://medlineplus.gov/ankylosingspondylitis.html
- [C10] Psoriatic Arthritis · https://medlineplus.gov/psoriaticarthritis.html
- [C6] Joint Disorders · https://medlineplus.gov/jointdisorders.html
- [C2] Arthritis · https://medlineplus.gov/arthritis.html

**Read more:** [Rheumatoid Arthritis](https://www.cdc.gov/arthritis/rheumatoid-arthritis/) (Centers for Disease Control and Prevention) · [Rheumatoid Arthritis](https://www.niams.nih.gov/health-topics/rheumatoid-arthritis) (National Institute of Arthritis and Musculoskeletal and Skin Diseases) · [Osteoarthritis](https://www.nia.nih.gov/health/osteoarthritis/osteoarthritis) (National Institute on Aging)

**Related topics:** Psoriasis · Ankle Injuries and Disorders · Bursitis · Cartilage Disorders

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### Is shingles contagious?

## Is shingles contagious?

Shingles itself is not contagious, so you can't get shingles from another person [C1]. But the virus behind it can spread in a different way.

**How the virus can spread**
- Shingles is caused by the varicella-zoster virus, the same virus that causes chickenpox [C1].
- Someone who has never had chickenpox can catch chickenpox from a person with shingles. This happens through direct contact with fluid from the shingles rash [C1].
- The risk of spreading the virus is low if the rash is kept covered [C1].
- People with shingles can't spread the virus before the rash blisters appear or after the rash crusts [C1].

**If you have shingles, the sources suggest you can help prevent spreading the virus by:**
- Staying away from people with weakened immune systems, people who haven't had chickenpox or the chickenpox vaccine (especially if they are pregnant), and premature or low birth weight babies [C3].
- Keeping the rash covered [C3].
- Not touching or scratching the rash [C3].
- Washing your hands often [C3].

For advice about your own situation, ask a doctor or other health care provider.

**Sources**
- [C1][C3] Shingles · https://medlineplus.gov/shingles.html

**Read more:** [About Shingles (Herpes Zoster)](https://www.cdc.gov/shingles/about/) (Centers for Disease Control and Prevention) · [Shingles](https://www.nia.nih.gov/health/shingles/shingles) (National Institute on Aging)

**Related topics:** Chickenpox

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What is sciatica?

## What is sciatica?

Sciatica is a symptom of a problem with the sciatic nerve, the largest nerve in the body [C1]. This nerve controls muscles in the back of your knee and lower leg. It also provides feeling to the back of your thigh, part of your lower leg, and the sole of your foot [C1].

**What it feels like**
- When you have sciatica, you have pain, weakness, numbness, or tingling [C1].
- It can start in the lower back and extend down your leg to your calf, foot, or even your toes [C1].
- It's usually on only one side of your body [C1].

**Causes**
- A ruptured intervertebral disk (a cushion between the bones of the spine) [C1]. When a disk ruptures, its jelly-like center can leak and irritate nearby nerves, which can cause sciatica or back pain [C2].
- Spinal stenosis, a narrowing of the spinal canal that puts pressure on the nerve [C1].
- An injury, such as a pelvic fracture [C1].
- In many cases no cause can be found [C1].

**Outlook and treatment**
Sometimes sciatica goes away on its own [C1]. If treatment is needed, it depends on the cause. It may include exercises, medicines, and surgery [C1].

For advice about your own symptoms or treatment, ask a doctor or other health care provider.

**Sources**
- [C1] Sciatica · https://medlineplus.gov/sciatica.html
- [C2] Herniated Disk · https://medlineplus.gov/herniateddisk.html

**Read more:** [Sciatica](https://www.mayoclinic.org/diseases-conditions/sciatica/symptoms-causes/syc-20377435?p=1) (Mayo Foundation for Medical Education and Research) · [Bulging Disk vs. Herniated Disk: What's the Difference?](https://www.mayoclinic.org/diseases-conditions/herniated-disk/expert-answers/bulging-disk/faq-20058428?p=1) (Mayo Foundation for Medical Education and Research) · [Lumbar Disk Disease (Herniated Disk)](https://www.hopkinsmedicine.org/health/conditions-and-diseases/lumbar-disc-disease-herniated-disc) (Johns Hopkins Medicine)

**Related topics:** Back Pain · Peripheral Nerve Disorders

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What is a UTI?

## What is a UTI?

A UTI is a urinary tract infection, an infection in the urinary system. That system is the body's drainage system for removing wastes and extra water, and it includes two kidneys, two ureters, a bladder, and a urethra [C1]. UTIs are the second most common type of infection in the body [C1].

**Possible signs**
- Pain or burning when you urinate [C1]
- An urge to urinate often [C1]
- Pressure in your lower belly [C1]
- Urine that smells bad or looks cloudy or reddish [C1]
- Fever, tiredness, or shakiness [C1]
- Pain in your back or side below the ribs [C1]

**Who gets them**
People of any age or sex can get UTIs, but about four times as many women get them as men [C1]. You're also at higher risk if you have diabetes, need a tube to drain your bladder, or have a spinal cord injury [C1].

**Diagnosis and treatment**
A doctor can tell if you have a UTI with a urine test [C1]. A urinalysis (a test of your urine) is often done to check for one [C7]. Treatment is with antibiotics [C1].

If you think you have a UTI, MedlinePlus says it is important to see your doctor [C1]. Ask a doctor or other health care provider about your own situation.

**Sources**
- [C1] Urinary Tract Infections · https://medlineplus.gov/urinarytractinfections.html
- [C7] Urinalysis · https://medlineplus.gov/urinalysis.html

**Read more:** [About Urinary Tract Health](https://www.nichd.nih.gov/health/topics/urinary/conditioninfo) (Eunice Kennedy Shriver National Institute of Child Health and Human Development) · [Bladder Infection (Urinary Tract Infection -- UTI) in Adults](https://www.niddk.nih.gov/health-information/urologic-diseases/bladder-infection-uti-in-adults) (National Institute of Diabetes and Digestive and Kidney Diseases) · [Urinary Tract Infection (UTI)](https://www.mayoclinic.org/diseases-conditions/urinary-tract-infection/symptoms-causes/syc-20353447?p=1) (Mayo Foundation for Medical Education and Research)

**Related topics:** Bladder Diseases

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### How long does long COVID last?

## How long does long COVID last?

The sources don't give one fixed length for long COVID, and it can differ from person to person.

- Many people get better within a few days or weeks after being infected with the COVID-19 virus [C1].
- If you have symptoms that last for at least three months or more, you may have long COVID [C1].
- Long COVID is a chronic (long-lasting) condition [C1].
- Symptoms can linger for weeks, months, or even years [C1].
- Some people seem to recover from COVID-19 but then see their symptoms return [C1].
- Others develop new symptoms or new health conditions within a few months of having COVID-19 [C1].

Long COVID includes a wide range of symptoms or conditions, from mild to severe [C1]. There is no specific treatment for it. A person and their provider can work together on a personal care plan to help manage symptoms and improve quality of life [C3].

The sources don't say how long long COVID usually lasts, or how likely it is to go away. Ask a doctor or other health care provider about your own situation.

**Sources**
- [C1][C3] Long COVID · https://medlineplus.gov/longcovid.html

**Read more:** [Long COVID Basics](https://www.cdc.gov/long-covid/about/) (Centers for Disease Control and Prevention) · [Long COVID: Lasting Effects of COVID-19](https://www.mayoclinic.org/diseases-conditions/coronavirus/in-depth/coronavirus-long-term-effects/art-20490351?p=1) (Mayo Foundation for Medical Education and Research) · [What Is Long COVID?](https://recovercovid.org/long-covid) (Researching COVID to Enhance Recovery)

**Related topics:** COVID-19 (Coronavirus Disease 2019) · COVID-19 Testing · COVID-19 Vaccines

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What does a high white blood cell count mean?

## What does a high white blood cell count mean?

The sources don't directly say what a high white blood cell count means, but they give some background.

**What white blood cells do.** White blood cells (WBC) fight infection and are part of your immune system [C7]. Blood count tests, such as the complete blood count (CBC), measure the number and types of white blood cells in your blood [C1].

**Why counts are checked.** Blood count tests help doctors check your overall health. They can also help diagnose conditions such as anemia, infections, clotting problems, blood cancers and immune system disorders [C1].

**Conditions where white blood cells are affected.**
- In leukemia (a cancer of the blood cells), the bone marrow makes large numbers of abnormal cells, most often white blood cells [C4]. These abnormal cells build up in the bone marrow and blood and crowd out healthy blood cells [C4].
- In myeloproliferative disorders, the bone marrow makes too many white blood cells [C10].

These are only two examples of conditions that involve white blood cells. The sources don't list all the possible reasons for a high count. They also don't say what number counts as high.

Please ask a doctor or other health care provider what your own result means. They can explain it in light of your situation and any other test results.

**Sources**
- [C7] Blood · https://medlineplus.gov/blood.html
- [C1] Blood Count Tests · https://medlineplus.gov/bloodcounttests.html
- [C4] Leukemia · https://medlineplus.gov/leukemia.html
- [C10] Bone Marrow Diseases · https://medlineplus.gov/bonemarrowdiseases.html

**Read more:** [Blood Basics](https://www.hematology.org/resources/patients/blood-basics) (American Society of Hematology) · [Blood Donation FAQs](https://americasblood.org/for-donors/blood-donation-faqs/) (America's Blood Centers) · [Blood Tests](https://www.nhlbi.nih.gov/health/blood-tests) (National Heart, Lung, and Blood Institute)

**Related topics:** Bleeding · Bleeding Disorders · Blood Clots · Blood Disorders

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What is a normal cholesterol level?

## What is a normal cholesterol level?

There isn't one single "normal" number. Cholesterol is measured in milligrams per deciliter (mg/dL), and the best numbers for you may depend on your age, race, blood pressure, weight, family history and more [C1]. Ask your provider what your numbers should be [C1].

**General healthy levels for adults age 20 or older** [C1]:
- Total cholesterol: less than 200 mg/dL [C1].
- Non-HDL (total cholesterol minus HDL): less than 130 mg/dL [C1][C2].
- LDL ("bad" cholesterol): less than 100 mg/dL [C1].
- HDL ("good" cholesterol): 60 mg/dL or more is best [C1]. Below 40 mg/dL is low for men, and below 50 mg/dL is low for women [C1].
- Triglycerides (another type of fat in the blood, not a cholesterol): a normal level is below 150 mg/dL [C1].

**LDL ranges for healthy adults** [C4]:
- Less than 100: optimal [C4].
- 100–129: near optimal/above optimal [C4].
- 130–159: borderline high [C4].
- 160–189: high [C4].
- 190 and above: very high [C4].

**Age 19 or younger** [C1]:
- Total cholesterol: less than 170 mg/dL [C1].
- Non-HDL: less than 120 mg/dL [C1].
- LDL: less than 110 mg/dL [C1].
- HDL: more than 45 mg/dL [C1].

If you have coronary artery disease or are at high risk for it, your provider may set different LDL goals [C4]. A blood test called a lipid panel measures these levels [C2].

**Sources**
- [C1][C2] Cholesterol Levels: What You Need to Know · https://medlineplus.gov/cholesterollevelswhatyouneedtoknow.html
- [C4] LDL: The "Bad" Cholesterol · https://medlineplus.gov/ldlthebadcholesterol.html

**Related topics:** Cholesterol · Cholesterol Medicines · Dietary Fats · HDL: The "Good" Cholesterol

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### What does high creatinine mean?

## What does high creatinine mean?

The sources don't say what a high creatinine result means, but they do explain what creatinine is and how it is tested.

- Creatinine is a waste product that your kidneys remove from your blood [C6].
- Creatinine blood and urine tests check the levels of creatinine [C6].
- These tests are part of kidney tests, which check how well your kidneys are working [C6]. Your kidneys filter and clean your blood, taking out waste products and making urine [C6].

Early kidney disease usually has no signs or symptoms, and testing is the only way to know how your kidneys are doing [C6]. The sources say it is important to get checked for kidney disease if you have key risk factors: diabetes, high blood pressure, heart disease, or a family history of kidney failure [C6].

The sources don't give normal ranges for creatinine. They also don't list the causes of a high level or say what a high level means. Please ask a doctor or other health care provider what a result means for you.

**Sources**
- [C6] Kidney Tests · https://medlineplus.gov/kidneytests.html

**Read more:** [Chronic Kidney Disease Tests and Diagnosis](https://www.niddk.nih.gov/health-information/kidney-disease/chronic-kidney-disease-ckd/tests-diagnosis) (National Kidney Disease Education Program) · [Testing for Chronic Kidney Disease](https://www.cdc.gov/kidney-disease/testing/) (Centers for Disease Control and Prevention) · [Tests for Kidney Disease](https://www.kidneyfund.org/all-about-kidneys/tests-kidney-disease) (American Kidney Fund)

**Related topics:** Kidney Cancer · Kidney Diseases

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### How much water should I drink a day?

## How much water should I drink a day?

The sources don't give a set amount of water to drink each day. They do say what affects it.

- How much water you need depends on your size, activity level, and the weather where you live [C1].
- Each person's needs can be different [C2].
- You may need extra fluids when the weather is hot, especially if you are exercising or working outside [C2]. You may also need extra when you are sick [C2].

Your body works best when the water you take in equals the water you lose [C5]. If it doesn't, you can have too little water (dehydration) or too much water (overhydration) [C5]. Not drinking enough fluids is one cause of dehydration [C9]. Drinking too much water can also upset the body's water balance [C5].

For a daily amount that fits you, ask your health care provider how much you should be drinking [C2].

The sources don't give a number of cups or ounces.

**Sources**
- [C1] Drinking Water · https://medlineplus.gov/drinkingwater.html
- [C2][C9] Dehydration · https://medlineplus.gov/dehydration.html
- [C5] Fluid and Electrolyte Balance · https://medlineplus.gov/fluidandelectrolytebalance.html

**Read more:** [About Drinking Water](https://www.cdc.gov/drinking-water/about/index.html) (Centers for Disease Control and Prevention) · [About Water and Healthier Drinks](https://www.cdc.gov/healthy-weight-growth/water-healthy-drinks/index.html) (Centers for Disease Control and Prevention) · [Safe Water and Your Health](https://www.niehs.nih.gov/health/topics/agents/water-poll) (National Institute of Environmental Health Sciences)

**Related topics:** Asbestos · Cryptosporidiosis · E. coli Infections · Food Safety

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

### How much vitamin D do I need?

## How much vitamin D do I need?

The amount of vitamin D you need each day depends on your age. The recommended amounts are given in international units (IU) [C2]:

- Birth to 12 months: 400 IU [C2]
- Children 1–13 years: 600 IU [C2]
- Teens 14–18 years: 600 IU [C2]
- Adults 19–70 years: 600 IU [C2]
- Adults 71 years and older: 800 IU [C2]
- Pregnant or breastfeeding women: 600 IU [C2]

**Some people may need more.** Examples include older adults, breastfed infants, people with dark skin, and people with conditions that limit fat absorption, such as Crohn's disease, celiac disease and ulcerative colitis [C2]. People who have obesity or have had gastric bypass surgery may also need extra [C2]. People at high risk of vitamin D deficiency may need more too [C1].

**Getting it:** You can get vitamin D through your skin from sunlight, from food, and from supplements [C6]. Too much sun exposure can lead to skin aging and skin cancer, so many people try to get it from other sources [C6].

Ask your health care provider whether you need a supplement and how much to take. They may first want to do a vitamin D test to see if you are getting enough [C2].

**Sources**
- [C2][C6] Vitamin D · https://medlineplus.gov/vitamind.html
- [C1] Vitamin D Deficiency · https://medlineplus.gov/vitaminddeficiency.html

**Read more:** [Digging Into Vitamin D: All About the "Sunshine" Vitamin](https://newsinhealth.nih.gov/2023/04/digging-into-vitamin-d) (National Institutes of Health) · [Vitamin D](https://ods.od.nih.gov/factsheets/VitaminD-Consumer/) (National Institutes of Health, Office of Dietary Supplements)

**Related topics:** Rickets · Vitamins

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->

---

