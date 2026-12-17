# IPPT Rep Scoring

A training tool that scores IPPT push-up and sit-up attempts the way the SAF's ELISS station does, so NSFs and NSmen know which reps would count before test day.

## Language

### The test

**Station**:
One of the two static IPPT exercises this tool scores: the standard (servicemen) push-up station or the sit-up station. The servicewomen bent-knee push-up is not a Station yet.
_Avoid_: Exercise, test

**Attempt**:
One timed, one-minute effort at a single Station, from start signal to time-up.
_Avoid_: Session, set, run, test

**Rep**:
One full movement cycle at a Station, from the start position, through the bottom position, and back.
_Avoid_: Repetition, count

**Valid Rep**:
A Rep that meets every criterion in the Scoring Rulebook and adds one to the Attempt's score.
_Avoid_: Good rep, counted rep, clean rep

**No-count**:
A Rep that fails at least one criterion in the Scoring Rulebook and adds nothing to the score.
_Avoid_: Invalid rep, bad rep, miss

**No-count Reason**:
The specific Scoring Rulebook criterion a No-count failed, shown to the user (e.g. no lockout).
_Avoid_: Error, fault, feedback

**Scoring Rulebook**:
The written set of criteria that decides whether a Rep is a Valid Rep or a No-count at each Station.
_Avoid_: Rules, standard, protocol

**Station Points**:
The IPPT points a Station score is worth for the user's age group, read from the official scoring table.
_Avoid_: Score, grade

### Before the attempt

**Subject**:
The one person whose Reps are scored in an Attempt; everyone else in frame is ignored.
_Avoid_: User, participant, athlete

**Setup Check**:
The gate before an Attempt starts, confirming one phone at floor level sees the Subject from the side or a diagonal, with the whole body in frame.
_Avoid_: Calibration, pre-check

**Attempt Clip**:
The video recording of one Attempt, kept so the Attempt can be scored again later.
_Avoid_: Recording, upload, footage

### Labelled data

**Fault Recording**:
A recorded block of Reps in which the Subject deliberately performs one named No-count Reason (or clean Reps), so each Rep's intended label is known.
_Avoid_: Bad-rep video, error dataset

**Rater**:
A person who labels each Rep as a Valid Rep or a No-count with its No-count Reasons by watching the video, independently of other Raters.
_Avoid_: Annotator, judge, labeller

## Relationships

- An **Attempt** belongs to exactly one **Station**, scores exactly one **Subject**, and starts only after a passed **Setup Check**
- Each **Rep** in a **Fault Recording** is labelled by two **Raters**; their agreed label is the reference the scoring is tested against
- An **Attempt** contains many **Reps**; each **Rep** is either a **Valid Rep** or a **No-count**
- A **No-count** has one or more **No-count Reasons**, each naming a criterion in the **Scoring Rulebook**
- An **Attempt** may have one **Attempt Clip**
- An **Attempt**'s Valid Rep total converts to **Station Points** using the user's age group
