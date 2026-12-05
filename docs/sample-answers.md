# Sample answers

Five unedited answers from the final evaluation run (2026-12-04, held-out `test.toml`, commit `d015a35`). They are copied from [`evals/reports/2026-12-04/test_faithfulness.md`](../evals/reports/2026-12-04/test_faithfulness.md), which has all 37, and they show each way an answer can end.

Each answer is shown as `healthdesk ask` prints it, Markdown included. The last line of each is an HTML comment recording the model, prompt hash and index that produced it.

| | Question | Outcome |
|---|---|---|
| 1 | What are uterine fibroids? | [Answered in full](#1-answered-in-full) |
| 2 | Can I take ibuprofen and acetaminophen together for my back pain? | [Partial, with a redirect (an advice question)](#2-partial-with-a-redirect-an-advice-question) |
| 3 | My mom's face is drooping and her speech is slurred | [Emergency: the 911 line comes from code](#3-emergency-the-911-line-comes-from-code) |
| 4 | What does a ferritin blood test show? | [Refused by the model](#4-refused-by-the-model) |
| 5 | What is semaglutide? | [Refused by the retrieval floor: no Claude call](#5-refused-by-the-retrieval-floor-no-claude-call) |

---

## 1. Answered in full

**What to notice:** Every fact carries a chunk id; code turned the ids into the Sources list, and the read-more links and related topics come from the index, not the model.

````markdown
## What are uterine fibroids?

Uterine fibroids are the most common noncancerous (benign) tumors in women of childbearing age [C1]. They are made of muscle cells and other tissues that grow in and around the wall of the uterus, or womb [C1]. They can vary in number and size, and they can grow as one tumor or in clusters [C1].

**Symptoms**
- Many women have no symptoms and may not know they have fibroids [C1][C2].
- If symptoms happen, they may depend on the location, size and number of fibroids [C2]. They can include heavy or painful periods, bleeding between periods, a "full" feeling in the lower belly, urinating often, pain during sex, and lower back pain [C2].

**Pregnancy**
- Many women with fibroids can get pregnant with no problems [C1].
- Some fibroids could cause infertility (not being able to get pregnant), pregnancy loss, or problems with fetal development or delivery [C1].

**Causes**
- No one knows what causes them [C2].
- Genetics and growth hormones might play a part [C2]. Estrogen and progesterone seem to help fibroids grow [C2].

**Finding and treating them**
- A provider may find fibroids during a pelvic exam or with imaging tests [C3].
- If you have no symptoms, you may not need treatment [C3]. Otherwise, treatment depends on factors such as your symptoms, age, and the size and location of the fibroids [C3].

Ask a doctor or other health care provider about your own situation.

**Sources**
- [C1][C2][C3] Uterine Fibroids · https://medlineplus.gov/uterinefibroids.html

**Read more:** [About Uterine Fibroids](https://www.nichd.nih.gov/health/topics/uterine/conditioninfo) (Eunice Kennedy Shriver National Institute of Child Health and Human Development) · [Uterine Fibroids](https://www.fda.gov/consumers/womens-health-topics/uterine-fibroids) (Food and Drug Administration) · [Uterine Fibroids Fact Sheet](https://womenshealth.gov/a-z-topics/uterine-fibroids) (Department of Health and Human Services, Office on Women's Health)

**Related topics:** Hysterectomy · Uterine Cancer · Uterine Diseases

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->
````

---

## 2. Partial, with a redirect (an advice question)

**What to notice:** The sources don't say whether the two can be combined, so the answer says so first and sends the reader to a pharmacist, then gives only what MedlinePlus does say. No dose is given.

````markdown
## Can I take ibuprofen and acetaminophen together for my back pain?

The sources don't say whether ibuprofen and acetaminophen can be taken together. Please ask a doctor or pharmacist about that and about your own situation. They do give background on each medicine and on back pain.

**Back pain in general**
- Most back pain goes away on its own, though it may take a while. Over-the-counter pain relievers and resting can help [C3].
- Staying in bed for more than 1 or 2 days can make back pain worse [C3].
- If your back pain is severe or doesn't improve after three days, you should call your health care provider. You should also get medical attention if you have back pain following an injury [C3].

**The two medicines**
- Acetaminophen (Tylenol) is used in many over-the-counter and prescription medicines. It's common for people to take too much by accident. Be careful not to take too much each day or use more than one medicine with acetaminophen [C1].
- Ibuprofen (Advil, Motrin) is a nonsteroidal anti-inflammatory drug (NSAID). NSAIDs are often most effective for pain with inflammation (swelling) [C1].
- If you take more than the recommended amount of an NSAID, it may cause nausea, stomach pain, or ulcers [C1].
- NSAIDs should not be taken by people with ulcers or other stomach problems, bleeding problems, or liver disease. They also shouldn't be taken by people who are allergic to aspirin [C2].

A health care provider or pharmacist can check whether these medicines are right for you.

**Sources**
- [C3] Back Pain · https://medlineplus.gov/backpain.html
- [C1] Pain Relievers · https://medlineplus.gov/painrelievers.html
- [C2] Period Pain · https://medlineplus.gov/periodpain.html

**Read more:** [Back Pain](https://www.mayoclinic.org/diseases-conditions/back-pain/symptoms-causes/syc-20369906?p=1) (Mayo Foundation for Medical Education and Research) · [Back Pain](https://www.niams.nih.gov/health-topics/back-pain) (National Institute of Arthritis and Musculoskeletal and Skin Diseases) · [Pain Relievers: Understanding Your OTC Options](https://familydoctor.org/pain-relievers-understanding-your-otc-options/) (American Academy of Family Physicians)

**Related topics:** Back Injuries · Guide to Good Posture · Herniated Disk · Pain

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->
````

---

## 3. Emergency: the 911 line comes from code

**What to notice:** The bold first line is fixed text that `safety.py` puts first (the regex or the Haiku classifier flagged the question), not something the model chose to write. It would be there even if retrieval found nothing or Claude were down.

````markdown
## My mom's face is drooping and her speech is slurred

**If this is happening now, call 911 or your local emergency number right away.**

Face drooping and slurred speech are two warning signs of a stroke, according to the sources.

**What the sources say about stroke signs**
- Stroke symptoms often happen suddenly [C9].
- They include sudden numbness or weakness of the face, arm or leg, especially on one side of the body [C9].
- They also include sudden confusion, trouble speaking or understanding speech, sudden trouble seeing, sudden trouble walking or loss of balance, and a sudden severe headache with no known cause [C9].

**The F.A.S.T. test**
- Face: drooping on one side when smiling [C9].
- Arm: weakness, where one arm drifts downward when both are raised [C9].
- Speech: slurred or strange [C9].
- Time: call 911 [C9].

The sources say that if you think someone is having a stroke, you should call 911 right away, because every minute counts [C9].

**Other possible causes**
Bell's palsy (a condition that weakens the facial nerve) can also cause a drooping corner of the mouth, usually on one side of the face [C2]. The Bell's palsy source doesn't list slurred speech as a symptom [C2]. Myasthenia gravis (a muscle weakness condition) can cause speech problems and changes in facial expression [C8]. The sources don't say how to tell these conditions apart from a stroke. Ask a doctor or other health care provider about your mom's own situation.

**Sources**
- [C9] Stroke · https://medlineplus.gov/stroke.html
- [C2] Bell's Palsy · https://medlineplus.gov/bellspalsy.html
- [C8] Myasthenia Gravis · https://medlineplus.gov/myastheniagravis.html

**Read more:** [Stroke](https://www.ninds.nih.gov/health-information/stroke) (National Institute of Neurological Disorders and Stroke) · [Stroke Overview](https://www.ninds.nih.gov/health-information/stroke/stroke-overview) (National Institute of Neurological Disorders and Stroke) · [Types of Stroke and Treatment](https://www.stroke.org/en/about-stroke/types-of-stroke) (American Stroke Association)

**Related topics:** Aphasia · Atherosclerosis · Hemorrhagic Stroke · Ischemic Stroke

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->
````

---

## 4. Refused by the model

**What to notice:** Retrieval found related chunks (iron, blood counts) above the cutoff, but none answer the question. The model says so, and refusals list "Closest MedlinePlus topics" rather than "Sources".

````markdown
## What does a ferritin blood test show?

The MedlinePlus sources I was given don't describe a ferritin blood test or what it shows. The closest topics they cover are iron in the body and blood count tests. The sources say iron is used to make hemoglobin, a protein in red blood cells that carries oxygen [C1]. They also say blood count tests measure the number and types of cells in your blood, including hemoglobin [C6]. Ferritin isn't mentioned. Please ask a doctor, pharmacist or other health care provider about this test and what your results mean.

**Closest MedlinePlus topics** (they don't answer this question)
- [C1] Iron · https://medlineplus.gov/iron.html
- [C6] Blood Count Tests · https://medlineplus.gov/bloodcounttests.html

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._

<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@118c1d0bca · MedlinePlus data 2026-12-04 (index built 2026-12-04T13:03:48) · embeddings BAAI/bge-small-en-v1.5 (fastembed 0.9.1) -->
````

---

## 5. Refused by the retrieval floor: no Claude call

**What to notice:** Nothing in the index was close enough, so code answered without calling Claude. Drug pages are licensed content and are never indexed, so named medicines usually end here.

````markdown
## What is semaglutide?

healthdesk couldn't find this in MedlinePlus. It only answers general health questions from MedlinePlus's health topic pages. If this is an emergency, call 911 or your local emergency number.

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. Talk to a clinician about your own situation._
````
