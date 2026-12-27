# Jo Padha So Hua | 90-second demo

**Book:** चाँद का दोस्त  
**Track:** Read More Books  
**Submission target:** Tuesday, 29 December, afternoon IST  
**Deadline:** Midnight, 30 December IST

## The moment to land

The judge should see the printed word **सोने**, hear the presenter say **रोने**, and watch the moon cry.

Let the judge notice the difference before explaining it.

Then read the printed sentence and let the moon fall asleep.

That contrast is the product.

## Before recording

- Start the server with `python3 server.py`.
- Confirm that `SARVAM_HELPER` or `SARVAM_API_KEY` is configured.
- Open the book and grant microphone permission.
- Check live Saaras recognition using the actual demonstration microphone.
- Confirm that all six WAV files load and play.
- Check the crying and snoring audio levels.
- Confirm the browser can play reaction audio after user interaction.
- Verify that the recording captures both microphone and browser audio.
- Keep the printed Hindi sentence visible while reading.
- Test the clearly labelled judge tap fallback.
- Return to page 1 before starting.
- Close terminals, notifications, and anything that might expose credentials.

Use a quiet room. Speak naturally and clearly. Do not exaggerate the changed consonant.

## Exact reading sheet

Read the complete Hindi sentence each time, not just the changed word.

| Page | Unexpected reading first | Printed reading second |
|---|---|---|
| 1 | चाँद रोने लगा। | चाँद सोने लगा। |
| 2 | तारा धूल लाया। | तारा फूल लाया। |
| 3 | चाँद नाचने लगा। | चाँद हँसने लगा। |

### Expected reactions

| Reading | What the judge should see and hear |
|---|---|
| चाँद रोने लगा। | Moon cries, tears fall, crying audio |
| चाँद सोने लगा। | Moon sleeps, Zzz appears, snoring audio |
| तारा धूल लाया। | Star brings dust, moon sneezes |
| तारा फूल लाया। | Star brings a flower |
| चाँद नाचने लगा। | Moon dances and the star joins |
| चाँद हँसने लगा। | Moon laughs and the stars sparkle |

## 90-second timed script

The plan uses two passes through the story. The first pass demonstrates the unexpected readings. The second pass demonstrates the printed readings.

The timings are rehearsal targets, not claims about API latency. If live recognition runs long, use the disclosed fallback rather than rushing the reactions.

### 00:00 to 00:07 | Open on the book

**Screen:** Page 1. Keep the moon and printed sentence clearly visible.

**Say:**

> This is Jo Padha So Hua. A Hindi storybook where whatever a child reads aloud happens. Even the mistakes.

### 00:07 to 00:20 | Page 1, the mistake

**Screen:** Point briefly to सोने in the printed sentence.

**Say:**

> The page says the moon is falling asleep. Listen to what I read.

**Tap the microphone. Read:**

> चाँद रोने लगा।

Wait for transcription. Let the moon cry. Leave the sobbing audible.

Do not speak over the first reaction.

### 00:20 to 00:33 | Page 2, the dust cloud

**Screen:** Show तारा फूल लाया।

**Say:**

> One letter changed the story. Let's try another.

**Tap the microphone. Read:**

> तारा धूल लाया।

Let the star bring the dust cloud. Give the sneeze room to land.

### 00:33 to 00:46 | Page 3, the dance

**Screen:** Show चाँद हँसने लगा।

**Tap the microphone. Read:**

> चाँद नाचने लगा।

Let the moon dance and the star join in.

**Say:**

> No red crosses. The story itself is the feedback.

### 00:46 to 00:51 | Restart

**Screen:** Show the completion message.

> वाह! तुमने कहानी को ज़िंदा कर दिया!

Select **कहानी शुरू से पढ़ें**.

**Say:**

> Now I'll read what's actually printed.

### 00:51 to 01:03 | Page 1, the correction

**Tap the microphone. Read:**

> चाँद सोने लगा।

Let the moon close its eyes. Show Zzz and let the judge hear the snore.

**Say:**

> Same page. Different word. Different result.

### 01:03 to 01:14 | Page 2, the flower

**Tap the microphone. Read:**

> तारा फूल लाया।

Let the star bring the flower.

**Say:**

> A flower instead of dust.

### 01:14 to 01:25 | Page 3, the laughter

**Tap the microphone. Read:**

> चाँद हँसने लगा।

Let the moon laugh and the stars sparkle.

During the recognition wait, if there is room, say:

> Saaras listens live. The Bulbul reactions were generated in advance.

### 01:25 to 01:30 | Close

**Screen:** Hold on the completion message and both reading buttons.

**Say:**

> What if a mistake made a child want to read the page again?

End on the book, not a slide.

## If time gets tight

Protect the crying and sleeping contrast above everything else.

The essential demonstration is:

1. Show **चाँद सोने लगा।**
2. Read **चाँद रोने लगा।**
3. Let the moon cry.
4. Return to the first page.
5. Read **चाँद सोने लगा।**
6. Let the moon snore.

If necessary, demonstrate the remaining reactions through the labelled judge preview. Say explicitly when live recognition is being bypassed.

Do not sacrifice the reaction audio to fit more narration.

## Microphone and network fallback

### If microphone permission is blocked

1. Check the browser's site permissions.
2. Allow microphone access.
3. Reload and retry once.
4. If access remains blocked, use the judge tap fallback.

**Say:**

> The microphone isn't available here, so I'll use the labelled judge preview to show the authored reactions. This bypasses speech recognition.

### If Saaras is slow or the network fails

Do not repeatedly submit recordings while a request is pending.

**Say:**

> Speech recognition normally runs live through Saaras. The connection is slow, so I'll switch to the judge preview. These reactions are pre-generated with Bulbul.

Select the corresponding reading through the labelled fallback and let the animation and audio play.

### If recognition returns an unexpected transcript

Allow the gentle retry to appear:

> एक बार फिर पढ़ोगे?

Read the full sentence again.

If the second attempt does not produce the intended outcome, switch to the disclosed preview.

**Say:**

> The book doesn't guess which word I meant. If it can't match the reading, it asks me to try again.

### If the reaction audio fails

- Check browser mute and system output.
- Confirm the WAV files are available.
- Check browser playback permissions.
- Retry playback after an explicit user interaction.

If audio remains unavailable, identify the issue rather than describing a silent animation as a successful audio demonstration.

## Technical explanation for judges

Use this if asked how it works:

> Saaras v4 transcribes Hindi speech live in verbatim mode. A deterministic router normalizes the Hindi text, checks the current page's context words, and selects the outcome from the word that changed. There's no LLM and no fuzzy matching. The six Bulbul v4 Pro reactions are generated in advance and preloaded, so playback doesn't need another API call.

### Why not fuzzy matching?

> सोने and रोने are one character apart. A fuzzy matcher could erase exactly the distinction that makes the experience work.

### What happens if a child corrects themselves?

> The last recognized slot word wins when the required context is present. If the reading is unknown or ambiguous, the book asks gently for another reading.

Example:

> चाँद रोने सोने लगा।

Expected outcome: the moon sleeps.

### How much has been tested?

> On 25 December, the Bulbul cry test passed with mukul_hi_suspense. Saaras v4 in Hindi verbatim mode produced a 12/12 result on the tested clip, with an observed response time of about six seconds. We have not yet tested real child microphone input.

Do not describe the clip result as a child-reading accuracy rate.

### Which Bulbul voices have been verified?

> mukul_hi_suspense is the persona verified live in the cry test. chhavi_hi_kids, roopa_hi_companion, simran_hi_latenight, and ishita_hi_ads_informal are documented options, but we haven't independently verified them live here.

### Does it understand any Hindi sentence?

> No. This prototype has three pages and six deliberately authored outcomes. It doesn't invent an interpretation for unsupported readings.

### Is children's audio stored?

> Audio is used for transcription and deleted locally after processing. Live recognition sends it to Sarvam, so provider-side handling follows Sarvam's applicable policies. There's no reading score or permanent recording collection needed for the story.

## Submission checklist

### Before Tuesday, 29 December

#### Product

- [ ] All three printed sentences match the brief exactly.
- [ ] All six authored outcomes trigger the intended animations.
- [ ] All six Bulbul WAV clips are present and preloaded.
- [ ] Crying, snoring, sneezing, and laughter are clearly audible where expected.
- [ ] Live Saaras requests use `saaras:v4`, `hi-IN`, and verbatim mode.
- [ ] Microphone flow works in the intended demo browser.
- [ ] The book never displays a red cross or reading score.
- [ ] Completion text reads **वाह! तुमने कहानी को ज़िंदा कर दिया!**
- [ ] **फिर से पढ़ें** works.
- [ ] **कहानी शुरू से पढ़ें** returns to the beginning.
- [ ] The judge tap fallback is clearly labelled.

#### Routing

- [ ] चाँद and चांद both work.
- [ ] हँसने and हंसने both work.
- [ ] Punctuation and extra spaces do not change the result.
- [ ] सोने and रोने remain distinct.
- [ ] फूल and धूल remain distinct.
- [ ] हँसने and नाचने remain distinct.
- [ ] Context words are required.
- [ ] A word from another page cannot trigger an unintended outcome.
- [ ] A self-correction uses the last recognized slot word.
- [ ] Unknown and ambiguous readings show **एक बार फिर पढ़ोगे?**
- [ ] No fuzzy matching or automatic correction changes an authored outcome.

#### Privacy and reliability

- [ ] Temporary microphone audio is deleted after processing, including error paths.
- [ ] No API keys appear in the client or repository.
- [ ] No credentials appear in the demo recording.
- [ ] No raw microphone recordings are committed.
- [ ] Network failure produces a recoverable experience.
- [ ] The tap preview works without a live transcription request.
- [ ] The README distinguishes live recognition from pre-generated audio.
- [ ] The README accurately reports what has and has not been tested.

### Tuesday, 29 December | Morning IST

- [ ] Start from a clean checkout and follow the README.
- [ ] Test the actual submission environment.
- [ ] Run through all six readings.
- [ ] Verify microphone and browser audio in a sample recording.
- [ ] Rehearse the 90-second script.
- [ ] Record the demo with the printed Hindi text readable.
- [ ] Watch the complete recording with headphones.
- [ ] Check that any fallback use is explicitly disclosed.
- [ ] Verify repository and video sharing permissions.

### Tuesday, 29 December | Afternoon IST

- [ ] Select the **Read More Books** track.
- [ ] Enter the product name: **Jo Padha So Hua**.
- [ ] Add the repository link.
- [ ] Add the demo video link.
- [ ] Add the runnable project link if available.
- [ ] Describe Saaras live transcription and Bulbul pre-generated reactions accurately.
- [ ] Mention the three-page, six-outcome scope.
- [ ] State that real child microphone testing is pending.
- [ ] Open every submitted link in a private browser window.
- [ ] Submit.
- [ ] Save the submission confirmation.
- [ ] Publish the build-in-public post after confirming the links.

**Submission target: Tuesday, 29 December, afternoon IST.**

Treat the midnight 30 December IST deadline as contingency time, not the planned submission window.
