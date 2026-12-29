# Jo Padha So Hua

![Jo Padha So Hua storybook page](screenshot.png)

A Hindi storybook where what a child reads aloud happens on the page, mistakes included.

[Live demo](https://boxed-dev.github.io/jo-padha-so-hua/) | [Fallback](https://raw.githack.com/boxed-dev/jo-padha-so-hua/main/index.html)

### Try it in 60 seconds

Read each word aloud, then try the misreading.

| Printed word | Say instead | What happens |
|---|---|---|
| sone (sleep) | rone (cry) | The moon cries. |
| phool (flower) | dhool (dust) | Dust blows in with a sneeze. |
| hansne (laugh) | naachne (dance) | The moon dances. |

### Sarvam products used

- **Saaras:** Live verbatim speech-to-text. It transcribes what was said without autocorrecting to the printed word.
- **Bulbul v4 Pro:** 9 pre-rendered reaction clips using `mukul_hi_suspense`. Emotion and sound tags render as sound, not spoken instructions.

**Verified:** Exact transcriptions of synthetic sone and rone clips. Clip test: 12/12. Real child microphone input is untested.

**Bulbul feedback:** [FEEDBACK.md](FEEDBACK.md) | [TTS feedback form](https://tally.so/r/jex4QY)

---

**A Hindi storybook where what a child reads aloud happens. Even the mistakes.**

Sarvam Hackathon · Read More Books track

## What happens when a child reads?

A child opens **चाँद का दोस्त** and sees a sleepy moon.

The page says:

> चाँद सोने लगा।

The child reads:

> चाँद रोने लगा।

The moon starts crying. Tears roll down its cheeks. The child hears it sob.

There's no red cross. Nobody says, "That's wrong."

The child looks at the sentence again, notices the first letter of सोने, and reads it aloud. This time, the moon closes its eyes and starts snoring.

The story is the feedback.

## The book

**चाँद का दोस्त** has three pages. Each page has two authored outcomes.

| Page | Printed sentence | What the child reads | What happens |
|---|---|---|---|
| 1 | चाँद सोने लगा। | चाँद सोने लगा। | The moon falls asleep. Zzz appears. We hear snoring. |
| 1 | चाँद सोने लगा। | चाँद रोने लगा। | The moon cries. Tears fall. We hear sobbing. |
| 2 | तारा फूल लाया। | तारा फूल लाया। | The star brings a flower. |
| 2 | तारा फूल लाया। | तारा धूल लाया। | The star brings a cloud of dust. The moon sneezes. |
| 3 | चाँद हँसने लगा। | चाँद हँसने लगा। | The moon laughs. The stars sparkle. |
| 3 | चाँद हँसने लगा। | चाँद नाचने लगा। | The moon dances. The star joins in. |

Every path ends with the same celebration:

> वाह! तुमने कहानी को ज़िंदा कर दिया!

- **फिर से पढ़ें**
- **कहानी शुरू से पढ़ें**

There is no preferred ending and no score.

## Run locally

### Requirements

- Python 3
- A browser with microphone access and audio playback
- An internet connection for live speech recognition
- Sarvam API access through an API key or a configured helper
- The six pre-generated reaction clips in `audio/`

### Start the server

From the project directory, configure one authentication option.

**Option A: Sarvam API key**

```bash
export SARVAM_API_KEY="your-sarvam-api-key"
python3 server.py
```

**Option B: Sarvam helper**

If you already use a Sarvam helper, set `SARVAM_HELPER` to your configured helper executable.

```bash
export SARVAM_HELPER="/path/to/your/sarvam-helper"
python3 server.py
```

Open the local URL printed by the server.

Keep credentials on the server. Do not put an API key in browser code or commit it to the repository.

### Read the story

1. Allow microphone access when prompted.
2. Open **चाँद का दोस्त**.
3. Tap the microphone and read the complete sentence aloud.
4. Wait for the story to respond.
5. Try changing one word and see what happens.

For the quickest demonstration, try **चाँद रोने लगा।** on the first page.

## How it works

The speech recognition is live. The reaction audio is pre-generated. The story logic is deterministic.

```text
Child reads aloud
        |
        v
Browser microphone
        |
        v
Local Python server
        |
        v
Sarvam Saaras v4
Live Hindi transcription
        |
        v
Hindi text normalization
        |
        v
Current-page story router
        |
        +-- Recognized reading
        |       |
        |       v
        |   Authored animation
        |   + preloaded Bulbul reaction
        |
        +-- Unknown or ambiguous reading
                |
                v
        एक बार फिर पढ़ोगे?
```

### Saaras v4: Listen to what was actually said

| Setting | Value |
|---|---|
| Model | `saaras:v4` |
| Language | `hi-IN` |
| Mode | `verbatim` |
| When it runs | Live, when the child reads |

Verbatim transcription matters because the unexpected word is part of the experience.

If the child says रोने and the system silently changes it to सोने, the most interesting part of the story disappears.

### Bulbul v4 Pro: Give the story a voice

| Setting | Value |
|---|---|
| Model | `bulbul:v4-pro` |
| Language | `hi-IN` |
| Live-verified speaker | `mukul_hi_suspense` |
| When it runs | Build time |
| Runtime playback | Six preloaded WAV reaction clips |

Bulbul generates the reactions in advance. The browser preloads the resulting files from `audio/*.wav`.

When the router selects an outcome, the corresponding animation and audio play together. The child does not have to wait for a second speech API request.

This is not live text-to-speech. The six reactions are authored and pre-generated.

On 25 December, a Bulbul cry test using `mukul_hi_suspense` passed. The emotional and sound cues, including `<sad>[CRY]`, produced a crying performance without the tags being spoken aloud.

Other documented personas available for exploration are:

- `chhavi_hi_kids`
- `roopa_hi_companion`
- `simran_hi_latenight`
- `ishita_hi_ads_informal`

These four personas have not been independently verified live in this project. The successful cry test does not establish that every persona or reaction will perform identically.

### Story engine: No LLM, no fuzzy matching

The router only needs to answer one question:

**Which authored reading did the child say on this page?**

It does not generate a story, grade pronunciation, or calculate a similarity score.

Fuzzy matching would be especially harmful here. सोने and रोने differ by a single character, but they describe completely different events.

#### Normalization

Before matching, the router:

1. Applies Unicode NFC normalization.
2. Removes punctuation, including Hindi danda.
3. Collapses repeated whitespace.
4. Normalizes chandrabindu and anusvara spelling variants for matching.

For example, चाँद and चांद are treated alike, as are हँसने and हंसने.

The printed book retains its original spelling.

#### Page-specific rules

| Page | Required context words | Recognized slot words |
|---|---|---|
| 1 | चाँद, लगा | सोने, रोने |
| 2 | तारा, लाया | फूल, धूल |
| 3 | चाँद, लगा | हँसने, नाचने |

The router:

- Considers only the current page.
- Requires the page's context words to be present.
- Matches whole, normalized words.
- Uses the slot word to determine the outcome.
- Uses the last recognized slot word when the child self-corrects.
- Requests another reading when the result is unknown or ambiguous.

It never chooses the closest-looking word.

#### Example decisions

| Current page | Transcript | Decision |
|---|---|---|
| 1 | चांद सोने लगा | Moon sleeps |
| 1 | चाँद रोने लगा। | Moon cries |
| 1 | चाँद सोने रोने लगा | Moon cries, following the self-correction |
| 1 | चाँद रोने सोने लगा | Moon sleeps, following the self-correction |
| 1 | रोने | Retry: missing context |
| 1 | चाँद खाने लगा | Retry: unknown slot word |
| 1 | चाँद नाचने लगा | Retry: not an outcome on this page |
| 2 | तारा धूल लाया | Dust cloud and sneeze |
| 3 | चांद हंसने लगा | Moon laughs |

When the router cannot confidently select an authored outcome, the book simply asks:

> एक बार फिर पढ़ोगे?

No guessed misread. No penalty.

## Judge fallback: Tap to preview

The demo includes a **clearly labelled judge tap fallback** for situations where microphone permissions, recognition, or network access prevent a live demonstration.

A judge can select an authored reading to trigger its corresponding story reaction.

This fallback demonstrates:

- The alternate story outcomes
- The animations
- The pre-generated Bulbul audio

It bypasses live speech recognition. It should not be presented as evidence that Saaras heard or recognized a reading.

The microphone is the primary interaction.

## Privacy and learning ethics

This is a reading experience for children, not a pronunciation examination.

- Microphone audio is used for transcription and deleted locally after processing.
- Live recognition sends audio to Sarvam. Provider-side handling is governed by Sarvam's applicable data policies.
- The experience does not need a permanent collection of children's recordings.
- No reading score, accuracy percentage, leaderboard, or red cross is shown.
- A recognition failure is not treated as a child's mistake.
- Unexpected authored readings receive the same care and delight as the printed reading.

The aim is to give a child a reason to look at the words again, without making them afraid to read aloud.

## What has been verified

| Component | Status |
|---|---|
| Bulbul v4 Pro crying performance | Passed on 25 December using `mukul_hi_suspense` |
| Emotional and sound cue handling | Tested cues were not spoken aloud in the verified cry test |
| Saaras v4 Hindi verbatim transcription | 12/12 on the tested clip |
| Observed Saaras response time | Approximately 6 seconds on that test |
| Real child reading through a microphone | Not yet tested |
| Other documented Bulbul personas | Documented, not independently verified live here |

The Saaras result is from a specific clip test. It is not a child-speech accuracy benchmark or a guarantee of live latency.

## Current limitations

- The book contains three pages and six authored outcomes.
- The router supports the specified variations, not arbitrary Hindi sentences.
- Real child speech, background noise, microphone quality, and different speaking styles still need testing.
- Live transcription depends on network availability and Sarvam response time.
- The observed transcription delay may interrupt the reading rhythm.
- Pre-generated reactions cannot respond to an unlimited range of new words.
- Whether children naturally reread after an unexpected outcome remains a question for real reading sessions.

## File map

| Path | Purpose |
|---|---|
| `server.py` | Local server, microphone transcription requests, and server-side Sarvam access |
| `audio/*.wav` | Six pre-generated Bulbul reaction clips, one per authored outcome |
| `README.md` | Product experience, setup, architecture, and limitations |
| `DEMO.md` | Timed demonstration, fallback plan, and submission checklist |
| `DAY-POST.md` | Build-in-public post and shorter variant |

## Why this belongs in Read More Books

A conventional reading exercise might respond to रोने by telling the child to try again.

This book lets the moon cry.

Now the child has a reason to find out what the sentence actually says.
