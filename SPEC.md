# IPPT Rep Scoring — Project Spec

> A phone-camera tool that scores IPPT push-ups and sit-ups the way the SAF's ELISS station does, so NSFs and NSmen know which reps would count **before** test day.

| | |
|---|---|
| **Owner** | Surya |
| **Status** | Draft v2 — design settled, build not started |
| **Date** | 10 Dec 2026 |
| **Related docs** | [`GLOSSARY.md`](./GLOSSARY.md) · [`docs/adr/`](./docs/adr/) |

Words in **bold** like **Attempt**, **Rep**, **Valid Rep**, **No-count**, **Scoring Rulebook** and **Subject** have one exact meaning, defined in the glossary. This spec uses them only in that meaning.

### What changed in v2

- New **Subject Lock** stage (tracking) so only the person doing the Attempt is scored.
- Camera angle is **no longer fixed at side-on**. Side-on vs 45° diagonal is decided by experiment E1.
- No-count Reasons are judged by **rules in production**, plus a **learned classifier in shadow mode** that replaces the rules only once it beats them.
- New **v1.1**: own **Fault Recordings** labelled by two **Raters**, and an agreement test against a real IPPT judgement.
- Every pipeline stage now has an in-depth explanation (§5).
- Recommended datasets with links (§7).
- Backend API built with **FastAPI + Pydantic** on Lambda. App data and the MLflow registry live in **Neon Postgres** through **SQLAlchemy** (replaces DynamoDB). See [ADR 0004](./docs/adr/0004-neon-postgres-for-app-data-and-mlflow.md).
- New **Frameworks** section (§15) explaining every framework and where it's used.

---

## Contents

1. [Problem and goals](#1-problem-and-goals)
2. [Scope: v1 and v1.1](#2-scope-v1-and-v11)
3. [How a user uses it](#3-how-a-user-uses-it)
4. [System architecture](#4-system-architecture)
5. [The scoring pipeline, stage by stage](#5-the-scoring-pipeline-stage-by-stage)
6. [Scoring Rulebook](#6-scoring-rulebook)
7. [Data](#7-data)
8. [Training](#8-training)
9. [Evaluation and targets](#9-evaluation-and-targets)
10. [Inference](#10-inference)
11. [Backend and AWS](#11-backend-and-aws)
12. [MLOps](#12-mlops)
13. [Privacy and security](#13-privacy-and-security)
14. [Repository layout](#14-repository-layout)
15. [Frameworks](#15-frameworks)
16. [Milestones](#16-milestones)
17. [Risks and honest limits](#17-risks-and-honest-limits)
18. [Future: agentic coach](#18-future-agentic-coach)
19. [How this maps to CV engineer job descriptions](#19-how-this-maps-to-cv-engineer-job-descriptions)
20. [Decision log](#20-decision-log)

---

## 1. Problem and goals

### Problem

At IPPT, the ELISS machine decides which push-ups and sit-ups count. Many NSFs and NSmen train with "gym reps" and only find out on test day that many reps were **No-counts**: arms not locked out, chest not low enough, elbows missing the pad. There's no cheap way to practise against the same standard at home.

### Goals

| # | Goal | How we know it's met |
|---|---|---|
| G1 | Score reps in **real time** on a normal phone | ≥ 20 fps in Chrome on a mid-range Android phone |
| G2 | Say **why** a Rep is a No-count | Every No-count shows at least one **No-count Reason** |
| G3 | Show results in IPPT terms | **Station Points** for the user's age group, and reps needed for the next point |
| G4 | Show measurable gains from **fine-tuning** | Fine-tuned pose model beats the off-the-shelf model by ≥ 5 points (§9) |
| G5 | Run as a **real deployed product** | Public URL on AWS, sign-in, history, CI/CD, monitoring |
| G6 | Show a full **MLOps loop** | Versioned data, tracked experiments, eval gate, drift monitoring, retraining, shadow deployment |
| G7 | Prove it agrees with a **real IPPT judgement** (v1.1) | Agreement with Raters reported per No-count Reason (§9.3) |

### Non-goals

- Being an official or certified scoring tool.
- The 2.4 km run.
- The servicewomen bent-knee push-up.
- Coaching advice or training plans (that's the future agentic phase, §18).

---

## 2. Scope: v1 and v1.1

| | **v1 — public data** | **v1.1 — own data** |
|---|---|---|
| Stations | Standard push-up, sit-up | Same |
| Training data | Public datasets only | Public + own Fault Recordings |
| Test data | Public datasets only | + own Rater-labelled Reps (the real test) |
| No-count Reasons | Rules (production) | Rules (production) + learned classifier (shadow → promoted if it wins) |
| Main claim | "Counts reps accurately; pose fine-tuning improves accuracy by X" | "Agrees with an IPPT-trained Rater on Y% of No-count decisions" |
| Camera | Side-on to 45° diagonal; best angle picked by experiment E1 | Same |

**Later (not planned yet):** bent-knee push-up Station, agentic coach (§18).

---

## 3. How a user uses it

```mermaid
flowchart LR
    A[Sign in] --> B[Pick Station]
    B --> C[Place phone on floor<br/>side-on or diagonal]
    C --> D{Setup Check<br/>passes?}
    D -- no, show fix --> C
    D -- yes --> E[Subject locked<br/>3-2-1 start]
    E --> F[60 s Attempt<br/>live count + reasons]
    F --> G[Result: Valid Reps,<br/>No-counts by reason,<br/>Station Points]
    G --> H{Upload clip?<br/>opt-in}
    H -- yes --> I[Server re-scores;<br/>optional: help<br/>improve the model]
    H -- no --> J[Clip stays<br/>on phone]
```

---

## 4. System architecture

Real-time scoring runs **on the user's phone**. AWS only stores results and re-scores clips the user chooses to upload. AWS free tier has no GPU, and a CPU server would lag and burn credits. See [ADR 0001](./docs/adr/0001-on-device-inference-with-always-free-backend.md).

```mermaid
flowchart TB
    subgraph Phone["User's phone (browser)"]
        CAM[Camera] --> PIPE["Scoring pipeline<br/>(§5, all on device)"]
        PIPE --> UI[Live UI]
    end

    subgraph AWS["AWS"]
        CF[CloudFront + S3<br/>web app]
        COG[Cognito<br/>sign-in]
        API[API Gateway]
        L1[Lambda<br/>FastAPI app]
        L2[Lambda container<br/>clip re-scoring]
        S3C[(S3<br/>opt-in clips<br/>auto-delete)]
        S3M[(S3<br/>models + MLflow<br/>artifacts)]
        CW[CloudWatch<br/>logs, metrics, alarms]
    end

    subgraph Neon["Neon (serverless Postgres, Singapore region)"]
        PG[(app DB<br/>users, attempts, reps)]
        MDB[(mlflow DB<br/>runs + registry)]
    end

    subgraph Laptop["Training machine (RTX 4060)"]
        DVC[DVC data] --> TRAIN[Train / fine-tune]
        TRAIN --> MLF[MLflow client]
        MLF --> GATE{Eval gate}
    end

    UI -- load app --> CF
    UI -- sign in --> COG
    UI -- save Attempt --> API --> L1 --> PG
    UI -- upload clip --> S3C --> L2 --> PG
    L1 & L2 --> CW
    MLF --> MDB
    MLF --> S3M
    GATE -- pass --> S3M
    S3M -- model download --> PIPE
    S3C -- opted-in clips --> DVC
```

---

## 5. The scoring pipeline, stage by stage

Six stages run in order on every frame or every Rep. Each stage does **one job**, has a clear input and output, and is measured on its own. When something goes wrong, you can see which stage failed.

```mermaid
flowchart LR
    S1["① Setup Check<br/>is the camera OK?"] --> S2["② Pose<br/>where are the joints?"]
    S2 --> S3["③ Subject Lock<br/>who is being scored?"]
    S3 --> S4["④ Rep Segmenter<br/>where does each Rep<br/>start and end?"]
    S4 --> S5["⑤ Rep Judge<br/>Valid Rep or No-count,<br/>and why?"]
    S5 --> S6["⑥ Station Points<br/>what is it worth?"]
```

| Stage | Learned or rules? | Runs | Output |
|---|---|---|---|
| ① Setup Check | Rules on pose output | Before the Attempt | pass / fix-this message |
| ② Pose | **Learned** (YOLO26n-pose, fine-tuned) | Every frame | People boxes + 17 keypoints + confidence |
| ③ Subject Lock | Tracking algorithm | Every frame | Keypoints of the Subject only |
| ④ Rep Segmenter | **Learned** (small temporal network) + state machine | Every frame | Rep start/end events |
| ⑤ Rep Judge | Rules (production) + **learned** classifier (shadow) | Once per Rep | Valid Rep or No-count + reasons |
| ⑥ Station Points | Table lookup | End of Attempt | Station Points, reps to next point |

---

### ① Setup Check — "Can we score from this camera?"

**Why it exists.** Most scoring errors come from bad camera placement, not the model. Published studies show rep detection swings from near-perfect to near-zero depending on camera angle and distance. Industry apps refuse to start until the setup is good, and this stage does the same.

**Input.** A few seconds of pose output (stage ②) while the user gets into the start position.

**How it works.** Five checks, all of which must pass for 2 seconds in a row:

| Check | Passes when | Message if it fails |
|---|---|---|
| One person | Exactly one person is large in frame (others may be small/background) | "Make sure only you are in front of the camera" |
| Whole body | All key joints for this Station visible with confidence ≥ 0.5 | "Move the phone back — your feet/head are cut off" |
| Angle | Camera between side-on and ~45° diagonal (estimated from how far apart the left and right shoulders appear) | "Turn the phone so it sees you from the side" |
| Low camera | Camera near floor height (body appears roughly horizontal in push-up start) | "Place the phone on the floor" |
| Steady | Keypoints barely move except the user | "Rest the phone against something" |

**Output.** Pass → the Attempt can start. Fail → one clear fix message.

**How it's measured.** Setup Check failure rate in production (a drift signal, §12). In v1.1, compare scoring accuracy on clips that passed vs clips forced through.

**Open question → experiment E1.** Is side-on or 45° diagonal better? Side-on makes elbow angle and depth easy to measure. Diagonal was better for push-up counting in a 2026 smartphone study. We test both on the same Reps (§9.4) and then narrow the allowed range.

---

### ② Pose — "Where are the joints?"

**Why it exists.** Everything after this works on joint positions, not pixels. That makes the later stages small, fast and explainable.

**Model.** Ultralytics **YOLO26n-pose** (nano). It finds every person in the frame and, for each one, 17 COCO keypoints: nose, eyes, ears, shoulders, elbows, wrists, hips, knees and ankles, each with a confidence score. It's one-stage (person box and keypoints in one pass), so there's no separate person detector to run on the phone. See [ADR 0002](./docs/adr/0002-yolo26-pose-agpl.md).

**Why fine-tune.** Off-the-shelf pose models are trained mostly on people standing up. A body lying horizontal near the floor, seen from the side, is unusual for them. The arm nearest the camera hides the far arm, and the far side's joints are often guessed. Fine-tuning on push-up and sit-up frames teaches the model this view.

**How it's trained.** See §8.1. In short: start from the official COCO-trained weights and continue training on floor-exercise frames from Penn Action (human-labelled) plus teacher-labelled frames from RepCount.

**Output per frame.** For each person: box, 17 × (x, y, confidence).

**How it's measured.** Pose mAP50-95 (OKS) and PCK@0.1 on hand-checked floor-level test frames, compared against the off-the-shelf model (§9).

**What can go wrong.**
- Far-side joints are hidden → use the near-side arm for angles, and lower confidence for far-side joints.
- Baggy clothes hide elbows and knees → confidence gating (below) stops bad Reps being judged.
- Dark rooms → the Setup Check warns when average confidence is low.

**Confidence gating (used by stages ④ and ⑤).** If a joint needed for a rule has confidence < 0.5 for most of a Rep, that rule can't be checked, so the Rep is marked **"Unclear — not judged"** instead of guessing. The app shows how often this happens and asks the user to adjust the camera if it's frequent.

---

### ③ Subject Lock — "Who is being scored?"

**Why it exists.** At home or in a camp, other people walk past. Without this stage, a second person's joints could be mixed in, causing fake Reps or wrong No-counts. ELISS-style tools need to "ignore irrelevant background subjects".

**What tracking is (and isn't).** A tracker such as ByteTrack, BoT-SORT or DeepSORT links each person's box from one frame to the next and gives them a steady ID. It **does not** understand movement, count Reps or judge form. Its only job here is keeping the same person in focus.

**How it works.**
1. When the Setup Check passes, the largest, most central person becomes the **Subject**, with a track ID.
2. Each new frame, the tracker matches boxes to existing IDs using predicted motion (a Kalman filter) and box overlap (IoU).
3. Only the Subject's keypoints go to stage ④. Everyone else is ignored.
4. If the Subject is lost for more than 1 second (e.g. someone walks in front), the timer keeps running but Reps are not judged until the Subject is found again. Those seconds are flagged in the result.

**Which tracker where.**

| Where | Tracker | Why |
|---|---|---|
| Server re-scoring and evaluation (Python) | **ByteTrack** via Ultralytics `model.track(..., tracker="bytetrack.yaml", persist=True)` | Built in; one argument; fast; no appearance model needed |
| Browser (TypeScript) | **Simple IoU + Kalman tracker** (a minimal ByteTrack-style port, ~100 lines) | Ultralytics trackers are Python-only; the Subject barely moves across the floor, so a simple tracker is enough |
| Not used | DeepSORT / ReID appearance matching | Needs an extra appearance model on the phone. Only helps when people cross over or leave and come back, which is rare in a solo Attempt |

**How it's measured.** On test clips with a second person walking through: % of frames where the Subject keeps the same ID (ID switches should be 0). Add a few such clips to the test set.

---

### ④ Rep Segmenter — "Where does each Rep start and end?"

**Why it exists.** Counting needs to know exactly when one Rep finishes and the next begins. Simple angle thresholds (e.g. "count when the elbow goes below 90° then above 160°") break when people pause, bounce, or move at different speeds. A small learned model handles these cases better. The industry pattern is the same: a network classifies movement states, then simple logic counts cycles.

**Input.** A rolling window (~1 second) of the Subject's keypoint **features**, computed per frame and normalised by torso length so distance from the camera doesn't matter:
- elbow angle (near side)
- shoulder–hip–ankle angle (body line)
- hip–knee–ankle angle
- torso angle to the floor
- shoulder height relative to wrists
- elbow-to-knee distance
- confidence of each joint used

**Model.** A small **temporal convolutional network (TCN)**: a few 1D convolution layers that look across time, about 50k–200k parameters. It labels every frame with a **phase**:

| Phase | Push-up meaning | Sit-up meaning |
|---|---|---|
| `top` | Arms straight, body up | Lying back |
| `going_down` | Lowering | Lowering back |
| `bottom` | Lowest point | Sitting up, elbows to knees |
| `going_up` | Pushing up | Sitting up |

**State machine.** Turns phases into Reps: a Rep **starts** when phase leaves the start position, and **ends** when it returns after passing through `bottom`. Short flickers (< 3 frames) are smoothed out. Half-movements that never reach `bottom` still produce a Rep event, so stage ⑤ can judge them as No-counts. They must not just be silently ignored, because ELISS doesn't ignore them either.

**How it's trained.** On RepCount clips of push-ups and sit-ups, which give the start and end frame of every Rep (§7). Phase labels are made from these boundaries and the elbow/torso angle curves (§8.2).

**How it's measured.** Count error per clip (MAE) and off-by-one accuracy (OBO) on held-out RepCount test clips (§9).

---

### ⑤ Rep Judge — "Valid Rep or No-count, and why?"

**Why it exists.** This is the core of the product and what makes it different from a plain rep counter.

**Input.** One Rep's slice of keypoint features (from its start to its end), plus the measurements at its `top` and `bottom` moments.

**Two judges run side by side:**

| | **Rules judge** (production) | **Learned judge** (shadow) |
|---|---|---|
| What | Measures angles and positions, checks them against the Scoring Rulebook (§6) | Small classifier: one Rep's keypoint sequence → one yes/no per No-count Reason |
| Shown to user? | **Yes** | **No** — logged only |
| Trained on | Nothing — thresholds in `configs/rulebook.yaml` | v1.1 Fault Recordings labelled by Raters (§7.3) |
| Strengths | Explainable, needs no labels, easy to tune | Can learn subtle patterns rules miss (e.g. hips sagging only at the bottom) |
| Weakness | Fixed thresholds miss borderline cases | Needs labelled data; harder to explain |

**Rules judge, in detail.** For each rule in the Station's Rulebook: take the needed measurement at the right moment (e.g. elbow angle at `top`), compare it to the threshold, and record pass/fail. A Rep is a **Valid Rep** only if every rule passes. If any joint a rule needs is too low-confidence, the Rep is "Unclear — not judged" (stage ② gating).

**Learned judge, in detail (v1.1).**
- **Model:** a small 1D-CNN or GRU over the Rep's feature sequence (resampled to a fixed length, e.g. 32 steps), with one output per No-count Reason (multi-label, sigmoid).
- **Why multi-label:** one Rep can fail several criteria at once (e.g. no lockout *and* body not straight).
- **Shadow mode:** runs on every Rep, results are logged with the rules' results, but never shown.
- **Promotion rule:** the learned judge replaces the rules for a given No-count Reason only if, on the v1.1 Rater-labelled test set, it beats the rules on F1 for that reason **and** doesn't lower agreement on any other reason. This can happen one reason at a time.

**Output.** Per Rep: `valid` (true/false/unclear), list of No-count Reasons, the measurements that caused them (e.g. "elbow 148° at top, needs ≥ 160°"), and which judge decided.

**How it's measured.** v1: rule trigger rates (sanity check only). v1.1: precision, recall and F1 per No-count Reason against Raters, and Cohen's kappa for Valid vs No-count (§9.3).

---

### ⑥ Station Points — "What is it worth?"

**Why it exists.** NSFs and NSmen think in IPPT points and awards (Pass / Silver / Gold), not raw reps.

**How it works.** Look up the Attempt's Valid Rep total in the official IPPT scoring table for the Station and the user's age group (from birth year in their profile). Also compute how many more Valid Reps give the next point.

**Data.** Official tables stored as versioned JSON (`src/ippt/points/tables/`), with source URL and retrieval date in the file. Checked against the NS Portal before each release.

**How it's measured.** Unit tests against every row of the official tables.

---

## 6. Scoring Rulebook

> ⚠️ **Source caveat.** MINDEF does not publish ELISS's exact sensor criteria. The rules below come from public coaching guides describing ELISS behaviour. Every threshold lives in `configs/rulebook.yaml` and gets tuned with v1.1 Rater-labelled data. The app says "ELISS-style practice, not official".

The camera replaces ELISS sensors with **camera proxies**: measurements from keypoints.

### Push-up Station

| Code | No-count Reason (shown to user) | ELISS behaviour | Camera proxy (starting threshold) |
|---|---|---|---|
| P1 | **No lockout** | Arms fully straight at the top | Elbow angle at `top` < 160° |
| P2 | **Not low enough** | Chest touches the pad | At `bottom`, elbow angle > 90° **or** shoulder not lowered to elbow height |
| P3 | **Body not straight** | Straight line head to heel; no sag or pike | Shoulder–hip–ankle angle off straight by > 15° at any point |
| P4 | **Knees down** | Only hands and toes on the floor | Hip–knee–ankle angle < 155° |

### Sit-up Station

| Code | No-count Reason | ELISS behaviour | Camera proxy (starting threshold) |
|---|---|---|---|
| S1 | **Not high enough** | Both elbows touch the pad at the thighs/knees | Elbow-to-knee distance at `bottom` > 0.15 × torso length |
| S2 | **Arms not crossed** | Arms crossed on the chest | Wrists further than 0.25 × torso length from the chest line |
| S3 | **Not back down** | Returns down before the next Rep | Torso angle to floor at `top` > 30° |
| S4 | **Knee angle wrong** | Knees bent, feet anchored | Hip–knee–ankle angle outside 70°–110° |

A Rep is a **Valid Rep** only if it fails none of its Station's rules.

---

## 7. Data

### 7.1 Recommended datasets

Chosen for: (a) push-ups and/or sit-ups, (b) labels we can use, (c) a licence that allows a public portfolio project. **Check each licence again before downloading** and record it in `data/LICENSES.md`.

| Priority | Dataset | What it has | We use it for | Licence | Link |
|---|---|---|---|---|---|
| ⭐ 1 | **Penn Action** | 2,326 videos, 15 actions incl. `push_ups` and `sit_ups`; **human-labelled** 13 joints per frame with visibility flags; coarse viewpoint label; official train/test split | **Pose fine-tuning with real human labels** — the best public source of hand-labelled floor-exercise keypoints. Also the human-labelled pose test set | Not stated; cite the ICCV 2013 paper; academic use | [Project page](https://dreamdragon.github.io/PennAction) · [Direct download](https://www.cis.upenn.edu/~kostas/Penn_Action.tar.gz) |
| ⭐ 2 | **RepCount (Part-A)** | 1,041 YouTube videos incl. `push_up` and `situp`; **start/end frames of every Rep**; train/val/test split | **Training and testing the Rep Segmenter** (stage ④); extra frames for pose fine-tuning (teacher-labelled) | Academic use (by authors) | [Dataset page](https://svip-lab.github.io/dataset/RepCount_dataset.html) · [TransRAC GitHub](https://github.com/SvipRepetitionCounting/TransRAC) · [HF mirror](https://huggingface.co/datasets/momo321654/RepCountA-videos) |
| ⭐ 3 | **Multi-View Fitness Exercises with Good/Bad Form** (2026) | 26 subjects, 7 exercises incl. **standard push-up**; filmed on smartphones from **front, side and diagonal**; each video labelled good/bad form | **Experiment E1** (side vs diagonal) for push-ups; a first, rough test of the learned judge (good/bad is not ELISS, so only a sanity check) | **CC BY 4.0** | [Mendeley Data](https://data.mendeley.com/datasets/kgbb3yn47p/3) |
| 4 | **COCO-Pose** (Keypoints 2017) | 200k+ images, 17 keypoints — what YOLO26-pose is pre-trained on | **Regression check**: fine-tuning must not ruin general pose accuracy | Annotations CC BY 4.0 | [Ultralytics COCO-Pose docs](https://docs.ultralytics.com/datasets/pose/coco/) |
| 5 | **PushupBench** | 446 long clips (~37 s), many exercises incl. push-ups and crunches, rep counts only | **Extra counting test** on unseen, messy videos | CC BY 4.0 (per HF card) | [Hugging Face](https://huggingface.co/datasets/anonymousatom/pushupbench) |

**Considered but not recommended for v1:**
- **Fit3D** ([site](https://fit3d.imar.ro/)): excellent 3D fitness data, but studio multi-view capture and research-only terms. Useful later if you add 3D pose.
- **FLEX** ([paper](https://arxiv.org/html/2506.03198v4)): gym lifts, non-commercial licence, no push-ups/sit-ups focus.
- **Kaggle push-up correct/incorrect sets**: labels and licences unclear. Skip unless the licence is clear.

**Joint mapping note (Penn Action → COCO).** Penn Action has 13 joints (head + 12 limb joints). COCO has 17 (nose, eyes, ears instead of "head"). Map the 12 limb joints directly. Map "head" to nose. Mark eyes/ears as "not labelled" (visibility 0) so they don't affect the loss. All our rules use only limb joints.

### 7.2 v1 data pipeline (public only)

```mermaid
flowchart LR
    PA[Penn Action<br/>push_ups, sit_ups<br/>human keypoints] --> MAP[Map 13→17<br/>joints]
    RC[RepCount<br/>push_up, situp<br/>rep boundaries] --> FIL[Filter: one person,<br/>full body, side or<br/>diagonal view]
    FIL --> SAMP[Sample frames,<br/>remove near-duplicates]
    SAMP --> TEA[Teacher model<br/>labels keypoints]
    MAP --> SPLIT{Split by video}
    TEA --> SPLIT
    SPLIT --> TR[Train / val]
    SPLIT --> TE[Test: hand-checked<br/>in Label Studio,<br/>then frozen]
```

**Rules that keep the numbers honest:**
1. **Split by video, never by frame.** Frames from the same video never appear in both train and test.
2. **Test labels are human-checked.** Penn Action test frames are already human-labelled. Any teacher-labelled test frames are corrected in Label Studio. Otherwise the test only measures how well the student copies the teacher.
3. **The test set is frozen.** Once created it never changes, so every model is compared on the same data.
4. **Everything is versioned in DVC**, with the licence and source URL of every file.

**Teacher model:** YOLO26x-pose (largest) run offline on the RTX 4060. It labels RepCount frames, and later the opt-in user clips (§12).

**Target sizes (starting point):** ~5k–10k train frames and ~500 hand-checked test frames per Station for pose; all available RepCount push-up and sit-up clips for the segmenter.

### 7.3 v1.1 own data: Fault Recordings

**Why.** No public dataset labels Reps against ELISS criteria. To *learn* No-count Reasons, and to *prove* agreement with a real IPPT judgement, we need our own labelled Reps. This is what industry teams do: collect consented data on purpose, with deliberate faults, labelled by trained raters.

**Recording protocol (one session per person, ~20 min):**

| Block | What the person does | Label it produces |
|---|---|---|
| 1 | 15 clean push-ups | Valid Rep |
| 2 | 10 push-ups without locking out | P1 |
| 3 | 10 push-ups not going low enough | P2 |
| 4 | 10 push-ups with hips sagging, 10 with hips piked | P3 |
| 5 | 10 push-ups with knees touching | P4 |
| 6–10 | Same pattern for sit-ups (clean, S1, S2, S3, S4) | Valid / S1–S4 |
| 11 | One full 60 s Attempt of each Station at natural pace | Real mixed Reps, the most important test data |

- **Cameras:** two phones at once, one side-on and one 45° diagonal, both at floor level (feeds experiment E1).
- **People:** aim for 15–20 people, varying build, clothing and fitness. Split **by person** into train and test.
- **Consent:** written consent, a clear purpose, and the right to withdraw. Faces can be blurred in stored copies.

**Labelling by two Raters:**
- Ideally one Rater has IPPT conducting or PTI experience. Otherwise, two people trained on the written Scoring Rulebook.
- Each Rater labels every Rep independently (Valid / No-count + reasons) in Label Studio, watching the video.
- Measure **inter-rater agreement** (Cohen's kappa). Where they disagree, they discuss and settle a final label. Reps they can't agree on are marked "ambiguous" and kept out of training, but reported.
- Rule of thumb: kappa ≥ 0.8 means the labels are reliable enough to test against. If it's lower, the Rulebook wording is unclear. Fix the wording first.

**Best gold standard (if possible):** Reps recorded alongside a real ELISS station result (for example, filming a practice IPPT). Even a small number of these is the strongest evidence the project can show.

---

## 8. Training

All training runs on the local **RTX 4060 (8 GB VRAM)**. Cost: zero. Every run logs config, data version (DVC hash), metrics and model files to **MLflow**.

### 8.1 Pose fine-tune (stage ②)

| Setting | Starting value | Why |
|---|---|---|
| Base weights | `yolo26n-pose.pt` (COCO-trained) | Must run in a phone browser |
| Data | Penn Action push-ups/sit-ups (human labels) + RepCount frames (teacher labels) + small COCO sample | COCO sample reduces forgetting of general pose |
| Input size | 640 (try 480 if phone fps is too low) | Speed vs accuracy |
| Batch | 16–32 with mixed precision (AMP) | Fits 8 GB |
| Epochs | 100, early stopping patience 20 | |
| Augmentation | Horizontal flip (left/right joints swapped), brightness/contrast, blur, small rotation, scale; mosaic off for the last 10 epochs | Matches real phone video |
| Comparison | Also fine-tune `yolo26s-pose` once | Accuracy vs speed table for the README |

**Steps:** baseline eval of the off-the-shelf model → fine-tune → eval on floor-level test and COCO val → export ONNX → test speed in the browser.

### 8.2 Rep Segmenter (stage ④)

| Setting | Starting value |
|---|---|
| Input | Per-frame feature vectors (§5 ④) from the fine-tuned pose model on RepCount push-up/sit-up clips |
| Labels | Phases (`top`, `going_down`, `bottom`, `going_up`) made from RepCount Rep boundaries + the elbow angle (push-up) or torso angle (sit-up) curve within each Rep |
| Model | TCN, 4–6 layers, ~50k–200k parameters |
| Loss | Cross-entropy with class weights (bottom/top frames are rarer) |
| Augmentation | Time stretch (0.8×–1.2× speed), small noise on keypoints, randomly drop low-confidence joints |
| Export | ONNX |

### 8.3 Learned judge (stage ⑤, v1.1)

| Setting | Starting value |
|---|---|
| Input | One Rep's feature sequence, resampled to 32 steps |
| Labels | Rater-agreed labels from Fault Recordings (multi-label per Rep) |
| Model | Small 1D-CNN or GRU, one sigmoid output per No-count Reason |
| Loss | Binary cross-entropy, weighted for rarer reasons |
| Split | By person — test people never seen in training |
| Baseline to beat | The rules judge, on the same test Reps |

### 8.4 Experiment hygiene

- One `configs/*.yaml` per experiment, logged to MLflow.
- Fixed random seeds; results reported as the mean of 3 seeds for the final models.
- Every run records the DVC data version.

---

## 9. Evaluation and targets

### 9.1 Metrics in plain words

| Metric | Plain meaning |
|---|---|
| **PCK@0.1** | % of predicted joints within 10% of torso size from the true joint |
| **Pose mAP50-95 (OKS)** | Standard pose accuracy score used by Ultralytics/COCO |
| **MAE (count)** | On average, how many reps off per clip |
| **OBO** | % of clips counted within ±1 rep |
| **Precision (per reason)** | When we say "No lockout", how often is that right? |
| **Recall (per reason)** | Of all real "No lockout" Reps, how many did we catch? |
| **F1** | One number balancing precision and recall |
| **Cohen's kappa** | Agreement beyond chance (0 = random, 1 = perfect). Used for Rater vs Rater and system vs Rater |
| **Bland–Altman** | A plot showing whether our total Attempt score is systematically higher or lower than the Rater's |
| **ID switches** | How often Subject Lock jumps to a different person |

### 9.2 v1 eval gate (a model ships only if all pass)

| Check | Target |
|---|---|
| Pose gain over off-the-shelf `yolo26n-pose` on floor-level test | **≥ +5 points PCK@0.1** |
| COCO val pose accuracy | Drop ≤ 2 points mAP (no big forgetting) |
| Count error on RepCount push-up/sit-up test clips | **MAE ≤ 1.0** |
| Off-by-one accuracy | **OBO ≥ 0.85** |
| Subject Lock on walk-through clips | 0 ID switches on the Subject |
| Browser speed | **≥ 20 fps** (mid-range Android, Chrome) |
| Server re-score | **60 s clip in ≤ 60 s** |
| No regression | New model ≥ current production model on all of the above |

### 9.3 v1.1 agreement tests (against Raters)

| Check | Target (starting point) |
|---|---|
| Rater vs Rater kappa (label quality) | ≥ 0.8 before testing the system |
| System vs Rater kappa, Valid vs No-count | ≥ 0.7 |
| Attempt score (Valid Rep total) vs Rater | MAE ≤ 1.5; Bland–Altman bias within ±1 |
| Per-reason F1 | Reported for every reason; the learned judge is promoted per reason only if F1 beats the rules (§5 ⑤) |
| ELISS comparison (if available) | Reported as-is, however small the sample |

### 9.4 Experiment E1 — camera angle

- **Question:** does side-on or 45° diagonal give better scoring?
- **Data:** the push-up videos in the Multi-View Fitness dataset (side vs diagonal), then v1.1 Fault Recordings (two phones recording the same Reps).
- **Compare:** pose confidence of key joints, count MAE, and (v1.1) per-reason F1, for each angle.
- **Decision:** narrow the Setup Check's allowed angle range to whatever wins. Record the result as an ADR.

All evals run with `make eval`, and in GitHub Actions on every candidate model.

---

## 10. Inference

### 10.1 Real-time, in the browser

```mermaid
sequenceDiagram
    participant Cam as Camera
    participant W as Web Worker
    participant UI as Main thread / UI
    Cam->>W: frame (~every 33 ms)
    W->>W: ② YOLO26n-pose (ONNX Runtime Web, WebGPU → WASM fallback)
    W->>W: ③ Subject Lock (IoU + Kalman tracker)
    W->>W: ④ add Subject features to 1 s buffer → TCN → phase → state machine
    W->>W: on Rep end: ⑤ rules judge (+ learned judge in shadow)
    W-->>UI: count, last Rep result, reason
    UI->>UI: draw skeleton, counter, reason chip
```

- The model runs in a **Web Worker** so the UI never freezes.
- **WebGPU** when available, **WASM** fallback otherwise.
- Models are downloaded once and cached; the app is installable (PWA).
- If fps drops below ~15, the app lowers the input size and shows a warning.

### 10.2 Server re-scoring (opt-in clips)

- User taps **Upload & re-score** → clip goes straight to S3 through a pre-signed URL.
- An S3 event triggers a **Lambda container** (ONNX Runtime CPU, ~3 GB memory).
- It samples 15 fps (900 frames for 60 s), runs the same six stages with **ByteTrack** for Subject Lock, and saves the result.
- The app shows **live score vs server score**. A large gap is logged as a drift signal (§12).

**One source of truth.** The Python package `src/ippt/` holds the reference implementation of stages ③–⑥. The browser has a TypeScript port of the same logic, tested against **shared fixture files** (keypoint sequences + expected results) so both always agree.

---

## 11. Backend and AWS

### Services

| Service | Use | Why this one |
|---|---|---|
| S3 + CloudFront | Host the web app; store models and MLflow artifacts; store opt-in clips (auto-delete after 30 days) | Cheap static hosting with HTTPS |
| Cognito | Sign-in (email + password; Google optional) | Managed auth, large free monthly user allowance |
| API Gateway (HTTP API) | Routes every `/api/*` request to the FastAPI Lambda | Pay per request |
| Lambda | FastAPI app (zip or container); clip re-scoring (container) | No idle cost |
| **Neon Postgres** (outside AWS, AWS Singapore region) | App data (users, Attempts, Reps) and the MLflow tracking/registry database | Free plan with no expiry; SQL for history and trend queries; reachable from GitHub Actions for the eval gate. See [ADR 0004](./docs/adr/0004-neon-postgres-for-app-data-and-mlflow.md) |
| CloudWatch | Logs, custom metrics, alarms | Built-in |
| AWS Budgets | Alarm at $1/month | Guard against surprise bills |

### Why Postgres, and why Neon (not Supabase)

Postgres is **needed** for one reason DynamoDB can't cover: the **MLflow registry must be reachable from GitHub Actions** so the eval gate can find and promote models. A registry on the laptop's local disk can't be reached from CI. Once Postgres is needed for MLflow, putting app data in it too means **one database instead of two**. It also makes history queries ("No-count rate per reason over the last 8 weeks") plain SQL, which the future agentic coach (§18) will reuse.

| | **Neon** ✅ | Supabase |
|---|---|---|
| Free plan | 1 GB storage per project, 100 compute-hours/month per project, no expiry | 0.5 GB database |
| Idle behaviour | Compute **scales to zero after 5 min** and wakes on the next connection (first request a little slower) | **Project pauses after a week** of low activity; must be restored |
| Extras | Branching (a throwaway DB copy per PR for tests) | Bundled auth, storage and realtime — these overlap Cognito and S3 |
| Fit here | Good: a demo with bursty traffic survives idle weeks | Weak: a quiet portfolio demo would pause |

**Connecting from Lambda.** Use Neon's **pooled connection string** (built-in PgBouncer), because many short-lived Lambdas would otherwise open too many connections. SQLAlchemy uses a small pool (`pool_size=1`, `pool_pre_ping=True`) created once per Lambda container. No VPC or NAT gateway is needed, because Neon is reached over TLS on the public internet.

**Fallback.** If Neon ever stops fitting, the same SQLAlchemy models run on any Postgres (Supabase, RDS) by changing one connection string.

### Account and cost plan

- New accounts (after 15 Jul 2025) start on the **Free plan**: up to $200 credits. It ends after 6 months or when credits run out, and **then the account closes unless upgraded**.
- To keep the demo live, **upgrade to the Paid plan before month 6**. The design uses only pay-per-use services, so the expected bill is about $0–1/month at demo traffic.
- **No EC2, no SageMaker, no NAT gateway** — these drain credits.
- All infrastructure is code (**AWS SAM**), so the stack can be torn down and rebuilt.

### Data model (Postgres, SQLAlchemy 2.x models, Alembic migrations)

```mermaid
erDiagram
    USERS ||--o{ ATTEMPTS : has
    ATTEMPTS ||--o{ REPS : contains
    ATTEMPTS ||--o| CLIPS : "may have"
    USERS {
        uuid id PK
        string cognito_sub UK
        int birth_year
        bool consent_rescore
        bool consent_training
        timestamptz created_at
    }
    ATTEMPTS {
        uuid id PK
        uuid user_id FK
        string station "push_up | sit_up"
        int valid_reps
        int no_counts
        int unclear_reps
        int station_points
        string camera_angle "side | diagonal"
        jsonb model_versions
        string source "live | rescore"
        timestamptz started_at
    }
    REPS {
        uuid id PK
        uuid attempt_id FK
        int rep_no
        string result "valid | no_count | unclear"
        text_array reasons "e.g. P1, P3"
        jsonb measurements
        string judge "rules | learned"
        jsonb shadow_result
        int start_ms
        int end_ms
    }
    CLIPS {
        uuid id PK
        uuid attempt_id FK
        string s3_key
        string status "uploaded | rescored | deleted"
        timestamptz expires_at
    }
```

- `jsonb` holds things that change shape as the model evolves (measurements, model versions), so new fields don't need migrations.
- Index on `attempts (user_id, started_at desc)` for history pages.
- Deleting a user cascades to Attempts, Reps and Clips (and a job deletes the S3 objects).

### API (FastAPI)

The FastAPI app runs on Lambda through the **Mangum** adapter (`handler = Mangum(app)`), behind an API Gateway HTTP API with one catch-all route. Every request and response body is a **Pydantic** model, so FastAPI validates input and generates the **OpenAPI docs** at `/api/docs` automatically. The frontend's TypeScript types are generated from that OpenAPI schema, so the client and server can't drift apart.

| Method | Path | Request → Response (Pydantic models) | Purpose |
|---|---|---|---|
| `GET` | `/api/me` | → `UserOut` | Read profile and consent |
| `PUT` | `/api/me` | `UserUpdate` → `UserOut` | Update birth year and consent |
| `DELETE` | `/api/me` | → `204` | Delete account, Attempts and clips |
| `POST` | `/api/attempts` | `AttemptCreate` (with `list[RepIn]`) → `AttemptOut` | Save a live Attempt; server computes Station Points |
| `GET` | `/api/attempts` | query: `station`, `limit`, `cursor` → `Page[AttemptSummary]` | History |
| `GET` | `/api/attempts/{id}` | → `AttemptDetail` | One Attempt with Reps |
| `POST` | `/api/attempts/{id}/clip` | `ClipRequest` → `PresignedUpload` | Pre-signed S3 upload URL (opt-in) |
| `GET` | `/api/health` | → `Health` | Liveness + DB check |

**How a request flows:**

```mermaid
sequenceDiagram
    participant App as Web app
    participant GW as API Gateway
    participant F as FastAPI (Lambda)
    participant DB as Neon Postgres
    App->>GW: POST /api/attempts + Cognito JWT
    GW->>F: event (Mangum → ASGI request)
    F->>F: verify JWT (Cognito keys) → current user
    F->>F: validate body with Pydantic (AttemptCreate)
    F->>F: compute Station Points
    F->>DB: insert attempt + reps (SQLAlchemy, one transaction)
    F-->>App: 201 AttemptOut
```

**Clip re-scoring Lambda** is not part of the FastAPI app. It's a plain handler triggered by S3 events, using the same SQLAlchemy models and Pydantic schemas from the shared `src/ippt/` package to save its result.

---

## 12. MLOps

### The loop

```mermaid
flowchart LR
    D[DVC data<br/>versioned] --> T[Train<br/>RTX 4060]
    T --> M[MLflow<br/>runs + registry]
    M --> G{Eval gate<br/>§9}
    G -- fail --> T
    G -- pass --> SH[Shadow /<br/>Staging]
    SH --> PR[Production]
    PR --> CI[GitHub Actions<br/>build + deploy]
    CI --> APP[Live app]
    APP --> MON[CloudWatch<br/>drift metrics]
    MON -- alarm --> C[Opt-in clips]
    C --> PL[Teacher labels<br/>+ spot-check]
    PL --> D
```

### Tools

| Need | Tool |
|---|---|
| Data + label versions | DVC (S3 remote) |
| Experiments, model registry | MLflow — tracking/registry DB in **Neon Postgres**, artifacts in **S3**, so both the laptop and GitHub Actions use the same registry. The MLflow UI is run locally when needed (`mlflow ui --backend-store-uri $MLFLOW_DB`) — no always-on server |
| Labelling, spot-checks, Rater labels | Label Studio (local Docker) |
| CI/CD | GitHub Actions |
| Infra as code | AWS SAM |
| Monitoring | CloudWatch metrics + alarms; Evidently drift report (offline, weekly) |
| Code quality | ruff, mypy, pytest, Vitest, pre-commit |

### Model stages in the registry

| Stage | Meaning |
|---|---|
| `candidate` | Trained; waiting for the eval gate |
| `shadow` | Passed the gate; runs in the app but results are only logged |
| `production` | Results shown to users |
| `archived` | Replaced; kept for rollback |

Pose and segmenter models go `candidate → production` after the gate (a canary on your own phone first). The learned judge always goes through `shadow` first (§5 ⑤).

### CI/CD (GitHub Actions)

| Workflow | Trigger | Steps |
|---|---|---|
| `ci.yml` | Every PR | lint, type-check, unit tests, Python↔TypeScript parity tests on shared fixtures, build web app |
| `eval.yml` | Model registered as `candidate` | Download frozen test sets + model → run eval gate → post a results table on the PR |
| `deploy.yml` | Merge to `main` | Build Lambda image → push to ECR → `sam deploy` → upload web app → invalidate CloudFront |
| `model-release.yml` | Model promoted | Copy ONNX to the S3 models bucket with a version tag; update `models/manifest.json` (which the app reads) |

### Drift monitoring

Only numbers are logged per Attempt, never video:

| Signal | What it can mean |
|---|---|
| Mean keypoint confidence | New lighting, clothing or camera setups the model hasn't seen |
| Setup Check failure rate | Users struggle to place the phone, or the check is too strict |
| "Unclear — not judged" rate | Pose quality dropping |
| No-count rate per reason | A threshold is off, or the pose model fails on a joint |
| Rules vs shadow judge disagreement | Where the learned judge sees something the rules don't (or is wrong) |
| Live vs server score gap | Phone-side issues (low fps, dropped frames) |
| fps distribution | Model too heavy for users' phones |

CloudWatch alarms fire when a signal moves outside its normal range for a week.

### Retraining

1. Pull opt-in clips whose owners ticked "help improve the model".
2. Teacher model labels keypoints on sampled frames.
3. Spot-check a random 5% in Label Studio; drop batches with poor label quality.
4. Add as a new DVC version. **Frozen test sets never change.**
5. Retrain → eval gate → promote only if better.

Retraining is started by hand (`make retrain`) after an alarm or monthly. There's no always-on compute.

---

## 13. Privacy and security

People film themselves at home, often shirtless. Treat clips as personal data under Singapore's **PDPA**.

- **Clips stay on the phone by default.** Upload is opt-in per Attempt, with two separate choices: "re-score" and "also use to improve the model".
- Uploaded clips **auto-delete after 30 days**. Users can delete any clip sooner.
- Attempts store **numbers only** (counts, angles, reasons), never images.
- S3 buckets are private and encrypted, accessed only through pre-signed URLs. Each Lambda has least-privilege IAM.
- Cognito handles passwords. FastAPI verifies the Cognito token on every request; users can only read their own rows.
- Neon database in the Singapore region, encrypted at rest, TLS-only connections. Connection strings live in AWS Secrets Manager or SSM Parameter Store (SecureString), never in code; they're loaded through `pydantic-settings`.
- `DELETE /api/me` removes profile, Attempts, Reps and clips.
- **v1.1 Fault Recordings:** written consent, stored offline, faces blurred in shared copies, never published as a dataset unless each person agrees.
- The app shows a plain notice: practice tool, not an official IPPT result; stop if you feel pain.

---

## 14. Repository layout

```
ippt-rep-scoring/
├── GLOSSARY.md
├── SPEC.md
├── README.md                 # demo GIF, results tables, architecture diagram
├── docs/adr/                 # decision records
├── configs/
│   ├── pose/*.yaml
│   ├── segmenter/*.yaml
│   ├── judge/*.yaml
│   ├── setup_check.yaml
│   └── rulebook.yaml         # all Scoring Rulebook thresholds
├── data/                     # DVC-tracked, not in git
│   └── LICENSES.md
├── src/ippt/                 # Python package (src layout)
│   ├── data/                 # download, filter, joint mapping, frame sampling, splits
│   ├── labeling/             # teacher labelling, Label Studio import/export, kappa
│   ├── pose/                 # stage ②: fine-tune, export ONNX
│   ├── tracking/             # stage ③: Subject Lock (ByteTrack wrapper)
│   ├── segmenter/            # stage ④: features, TCN, state machine
│   ├── judge/                # stage ⑤: rules judge + learned judge
│   ├── points/               # stage ⑥: IPPT tables + lookup
│   ├── setup_check.py        # stage ①
│   ├── eval/                 # metrics, eval gate, E1 experiment
│   ├── db/                   # SQLAlchemy models, session factory
│   ├── schemas/              # Pydantic models shared by API + re-score
│   ├── settings.py           # pydantic-settings: env vars, secrets
│   └── exceptions.py         # custom exception hierarchy
├── services/
│   ├── api/                  # FastAPI app
│   │   ├── main.py           # app + Mangum handler
│   │   ├── routers/          # me.py, attempts.py, clips.py, health.py
│   │   ├── auth.py           # Cognito JWT verification dependency
│   │   └── deps.py           # DB session dependency
│   └── rescore/              # re-scoring Lambda container (Dockerfile)
├── migrations/               # Alembic
├── web/                      # React + Vite PWA; TS port of stages ①, ③–⑥
├── infra/template.yaml       # AWS SAM
├── tests/
│   ├── fixtures/             # shared keypoint sequences for Python + TS parity tests
│   └── ...
├── .github/workflows/
├── dvc.yaml                  # prepare → label → train → eval → export
└── Makefile                  # make data / train / eval / export / deploy / retrain
```

---

## 15. Frameworks

Every framework here is widely used in industry and shows up in CV/ML engineer job descriptions. Each one has one clear job.

### 15.1 At a glance

```mermaid
flowchart TB
    subgraph ML["Machine learning (laptop)"]
        PT[PyTorch] --- UL[Ultralytics YOLO26-pose]
        UL --- ONNX[ONNX export]
        CV2[OpenCV] --- NP[NumPy]
    end
    subgraph Browser["Browser app"]
        R[React + TypeScript + Vite] --- ORT[ONNX Runtime Web]
    end
    subgraph API["Backend (Lambda)"]
        FA[FastAPI] --- PY[Pydantic]
        FA --- SA[SQLAlchemy + Alembic]
        SA --- PG[(Neon Postgres)]
    end
    subgraph Ops["MLOps + delivery"]
        DVC --- MLF[MLflow]
        GHA[GitHub Actions] --- SAM[AWS SAM]
    end
    ONNX --> ORT
    ONNX --> API
    R -- HTTPS + JWT --> FA
```

### 15.2 Machine learning and computer vision

| Framework | Used for | Where | Why this one |
|---|---|---|---|
| **PyTorch** | Training the Rep Segmenter (TCN) and learned judge | `src/ippt/segmenter/`, `src/ippt/judge/` | Industry default for research and production DL |
| **Ultralytics** (YOLO26-pose) | Pose fine-tuning, teacher labelling, ByteTrack tracking, evaluation | `src/ippt/pose/`, `src/ippt/tracking/` | One API for train / val / track / export; AGPL-3.0 ([ADR 0002](./docs/adr/0002-yolo26-pose-agpl.md)) |
| **ONNX** | One model format for browser and server | `export` stage | Runs anywhere; no PyTorch needed at inference |
| **ONNX Runtime** (Python, CPU) | Server re-scoring and eval of exported models | `services/rescore/`, `src/ippt/eval/` | Fast CPU inference in Lambda; same model files as the browser |
| **OpenCV** | Reading video, sampling frames, drawing debug overlays | `src/ippt/data/` | Standard video/image I/O |
| **NumPy** | Angle and feature maths for stages ①, ④, ⑤ | `src/ippt/` | Simple, fast array maths |
| **scikit-learn** | Precision/recall/F1, Cohen's kappa, confusion matrices | `src/ippt/eval/` | Well-tested metric functions |

### 15.3 Backend API and data

| Framework | Used for | Where | Why this one |
|---|---|---|---|
| **FastAPI** | The REST API (§11) | `services/api/` | Async, fast, automatic OpenAPI docs, dependency injection for auth and DB sessions |
| **Pydantic v2** | Request/response models, validation | `src/ippt/schemas/` | Built into FastAPI; one set of models shared by the API and the re-score Lambda |
| **Pydantic** (configs) | Loading and validating `rulebook.yaml`, `setup_check.yaml` and training configs | `src/ippt/` | A wrong threshold or typo fails loudly at start-up, not silently mid-Attempt |
| **pydantic-settings** | Environment variables and secrets (DB URL, Cognito IDs) | `src/ippt/common/settings.py` | Typed settings, same code locally and on Lambda |
| **SQLAlchemy 2.x** | ORM models and queries for Postgres | `src/ippt/db/` | Industry-standard Python ORM; portable across any Postgres host |
| **Alembic** | Database migrations | `migrations/` | Versioned, reviewable schema changes; run in CI before deploy |
| **psycopg 3** | Postgres driver under SQLAlchemy | — | Modern, maintained driver |
| **Mangum** | Runs the FastAPI (ASGI) app inside Lambda | `services/api/main.py` | One line: `handler = Mangum(app)` |
| **Neon Postgres** | Hosted database for app data + MLflow | external | Free plan, scale-to-zero, no expiry ([ADR 0004](./docs/adr/0004-neon-postgres-for-app-data-and-mlflow.md)) |

### 15.4 Frontend

| Framework | Used for | Why this one |
|---|---|---|
| **React + TypeScript** | UI, live overlay, history pages | Most common frontend stack; types catch bugs |
| **Vite** | Build tool, dev server, PWA plugin | Fast builds; simple config |
| **ONNX Runtime Web** | Running pose, segmenter and learned judge in the browser (WebGPU / WASM) | Same ONNX files as the server |
| **Web Workers** | Running inference off the UI thread | UI never freezes |
| **openapi-typescript** | Generating TS types from FastAPI's OpenAPI schema | Client and API types always match |
| **AWS Amplify Auth** (library only) | Cognito sign-in flow in the browser | Official Cognito client; no Amplify hosting needed |

### 15.5 MLOps, infrastructure and quality

| Framework | Used for |
|---|---|
| **DVC** | Versioning datasets, labels and pipeline stages (`dvc.yaml`) |
| **MLflow** | Experiment tracking, model registry (`candidate → shadow → production`) |
| **Label Studio** | Hand-checking test frames, spot-checks, Rater labelling |
| **Evidently** | Weekly offline drift reports |
| **GitHub Actions** | CI, eval gate, deploy, model release |
| **AWS SAM** | Infrastructure as code for Lambda, API Gateway, S3, CloudFront, Cognito |
| **Docker** | Lambda container images; local Label Studio |
| **Loguru** | Structured logs → stdout → CloudWatch |
| **pytest + httpx** | Python unit tests; FastAPI endpoint tests with `TestClient` |
| **Vitest** | TypeScript unit and parity tests |
| **ruff, mypy, pre-commit** | Lint, types, checks before every commit |
| **uv** | Fast Python dependency and virtual-env management |

### 15.6 Testing the backend

- **Unit tests:** Pydantic schemas, Station Points lookup, rules judge (pure functions, no DB).
- **API tests:** FastAPI `TestClient` with a temporary Postgres. Each CI run gets a fresh **Neon branch** (a copy-on-write database) that is deleted afterwards, so tests hit real Postgres, not a mock.
- **Migration test:** `alembic upgrade head` then `alembic downgrade -1` on the branch in CI.

**Licence note:** because Ultralytics is AGPL-3.0, the whole repo is published open source under AGPL-3.0.

---

## 16. Milestones

Each milestone ends with something you can demo.

| # | Milestone | Done when |
|---|---|---|
| **v1** | | |
| M0 | Repo skeleton | src layout, CI green, glossary/spec/ADRs in place |
| M1 | Baseline | Off-the-shelf `yolo26n-pose` + simple angle counter on a laptop webcam; baseline metrics in MLflow |
| M2 | Data pipeline | Penn Action mapped, RepCount filtered and teacher-labelled, split by video, test set hand-checked and frozen, all in DVC with licences |
| M3 | Pose fine-tune | ≥ +5 PCK points over baseline; COCO drop ≤ 2; n vs s table |
| M4 | Subject Lock + Rep Segmenter | MAE ≤ 1, OBO ≥ 0.85; 0 ID switches on walk-through clips |
| M5 | Rules judge + Setup Check | All 8 rules implemented with measurements shown; E1 first pass on the Multi-View dataset |
| M6 | Browser app | All stages on device at ≥ 20 fps on a mid-range Android phone |
| M7 | Backend | FastAPI + Pydantic API on Lambda, Neon Postgres with Alembic migrations, Cognito sign-in, history, Station Points, deployed by GitHub Actions |
| M8 | Re-scoring | Opt-in upload → Lambda re-score in ≤ 60 s; live vs server shown |
| M9 | MLOps loop | Eval gate in CI, drift alarms, one full retraining cycle |
| M10 | v1 showcase | README with demo GIF, results tables, architecture diagram, blog post |
| **v1.1** | | |
| M11 | Fault Recordings | 15–20 people recorded with the protocol (§7.3), two angles, consent on file |
| M12 | Rater labels | Two Raters label all Reps; kappa ≥ 0.8 |
| M13 | Learned judge | Trained on Fault Recordings, deployed in shadow mode |
| M14 | Agreement report | System vs Rater kappa, per-reason F1, Bland–Altman, E1 final result; rules retuned; learned judge promoted per reason where it wins |

---

## 17. Risks and honest limits

| Risk / limit | Impact | Mitigation |
|---|---|---|
| **v1 can't prove ELISS agreement** | Can't claim "scores like ELISS" with numbers in v1 | Say so in README; v1.1 adds the Rater agreement test |
| Rulebook comes from unofficial guides | Thresholds may be off | All thresholds in config; tuned with v1.1 data; "practice tool" notice |
| Public videos rarely match "phone on the floor" | Fine-tuning data doesn't match real use | Filter for side/diagonal; augmentation; v1.1 own data |
| Penn Action / RepCount are academic-use | Licence limits | Portfolio only; cite papers; record licences; don't redistribute |
| Teacher labels have errors | Student learns teacher mistakes | Human-labelled Penn Action + hand-checked test frames; 5% spot-checks |
| Raters disagree | Test labels are unreliable | Measure kappa; fix Rulebook wording; mark ambiguous Reps |
| Low-end phones too slow | Bad experience | Smaller input, WASM fallback, fps warning; upload-and-re-score backup |
| Camera can't "feel" the pad | Borderline Reps may disagree with ELISS | Show the measurement that failed; let users replay the Rep |
| Someone walks through | Fake Reps | Subject Lock; pause judging when the Subject is lost |
| AGPL licence | No closed-source commercial use | Accepted for portfolio |
| AWS Free plan closes after 6 months | Demo goes offline | Upgrade to Paid plan; Budgets alarm at $1 |

---

## 18. Future: agentic coach

Not in v1 or v1.1. The design is shaped so it can plug in later without changing the scoring pipeline.

- **Seam:** every Attempt and Rep is stored as structured data (counts, reasons, measurements, model versions). An agent reads this through the API and never needs the video.
- **Possible design:** a LangGraph agent with tools like `get_attempt_history`, `get_no_count_breakdown` and `get_points_gap`, which builds a weekly plan aimed at the user's most common No-count Reason and their target award (Pass / Silver / Gold).
- Could also be exposed as an **MCP server** so any agent can query a user's IPPT progress.

---

## 19. How this maps to CV engineer job descriptions

| Common JD requirement | Where this project shows it |
|---|---|
| Fine-tune detection / pose models | YOLO26-pose fine-tune with measured gain over baseline (§5 ②, §8.1) |
| Multi-object tracking | ByteTrack / Kalman Subject Lock with ID-switch metric (§5 ③) |
| Temporal / video understanding | TCN Rep Segmenter + learned Rep judge on keypoint sequences (§5 ④⑤) |
| Data pipelines and labelling | Joint mapping, teacher labelling, Label Studio, two-Rater protocol with kappa (§7) |
| Real-time, on-device inference | ONNX Runtime Web, WebGPU, ≥ 20 fps on a phone (§10.1) |
| Rigorous evaluation | Frozen test sets, OKS mAP, PCK, MAE, OBO, per-class F1, kappa, Bland–Altman, camera experiment (§9) |
| Safe model rollout | Registry stages, shadow mode, per-reason promotion (§12) |
| MLOps | DVC, MLflow, CI eval gate, drift monitoring, retraining (§12) |
| Backend engineering | FastAPI + Pydantic API with OpenAPI docs, SQLAlchemy + Alembic on Postgres, JWT auth (§11, §15.3) |
| Cloud deployment | Lambda containers, API Gateway, S3, CloudFront, Cognito, SAM, Neon Postgres (§11) |
| Responsible AI / privacy | Opt-in data, PDPA-minded design, honest claims (§13, §17) |

---

## 20. Decision log

| Decision | Record |
|---|---|
| Real-time inference on the phone; AWS uses only pay-per-use services | [ADR 0001](./docs/adr/0001-on-device-inference-with-always-free-backend.md) |
| YOLO26-pose, accepting AGPL-3.0 | [ADR 0002](./docs/adr/0002-yolo26-pose-agpl.md) |
| Rules judge in production; learned judge replaces it per reason only after beating it in shadow mode | [ADR 0003](./docs/adr/0003-rules-first-learned-judge-in-shadow.md) |
| Neon Postgres (via SQLAlchemy) for app data and the MLflow registry, instead of DynamoDB; Supabase rejected | [ADR 0004](./docs/adr/0004-neon-postgres-for-app-data-and-mlflow.md) |
| RTMPose-s compared with YOLO26n-pose on the same Scorer; YOLO stays in production | [ADR 0005](./docs/adr/0005-compare-rtmpose-with-yolo26.md) |
| FastAPI + Pydantic on Lambda via Mangum | §11, §15.3 |
| Subject Lock: ByteTrack on server, simple tracker in browser, no ReID | §5 ③ |
| Camera angle (side vs diagonal) decided by experiment E1 | §9.4 — becomes an ADR when settled |
| v1 public data only; v1.1 adds own Fault Recordings with two Raters | §2, §7.3 |
| Clips opt-in only, auto-delete after 30 days | §13 |
| Training on local GPU, not SageMaker | §8 |

---

## Sources

- [Penn Action dataset](https://dreamdragon.github.io/PennAction)
- [RepCount dataset](https://svip-lab.github.io/dataset/RepCount_dataset.html) · [TransRAC GitHub](https://github.com/SvipRepetitionCounting/TransRAC)
- [Multi-View Raw Video Dataset of Seven Fitness Exercises with Good/Bad Form Labels](https://data.mendeley.com/datasets/kgbb3yn47p/3)
- [PushupBench (Hugging Face)](https://huggingface.co/datasets/anonymousatom/pushupbench)
- [Ultralytics pose docs](https://docs.ultralytics.com/tasks/pose) · [Ultralytics tracking docs](https://docs.ultralytics.com/modes/track)
- [JMIR mHealth 2026 — camera angle and distance in smartphone pose estimation](https://mhealth.jmir.org/2026/1/e82412/PDF)
- [Fora Soft — AI fitness app engineering playbook](https://www.forasoft.com/learn/ai-for-video-engineering/articles-ai/fitness-app-development-company-ai-engineering-playbook)
- [Republic Polytechnic — Intelligent Calisthenics Assistant II](https://www.rp.edu.sg/industry/solutions/technologies-for-licensing/intelligent-calisthenics-assistant-ii/)
- [AWS Free Tier FAQs](https://aws.amazon.com/free/faqs/)
- [Neon Free plan](https://neon.com/docs/introduction/free-plan) · [Supabase project pausing](https://supabase.com/kb/faqs/platform/free-project-pausing)
- [AWS Builder Center — Deploy FastAPI to AWS Lambda (Mangum)](https://builder.aws.com/content/3KHzA4aOtupX6ZZg04EwGFUpRX4/deploy-fastapi-to-aws-lambda-in-minutes)
- [The IPPT Calculator — push-up no-counts](https://theipptcalculator.com/how-to-stop-getting-no-counts-in-push-ups/) · [IPPT Calculator NS — push-up and sit-up training](https://ipptcalculatorns.com/ippt-push-up-sit-up-training/)
