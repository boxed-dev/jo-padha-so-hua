# Sarvam Bulbul v4 Pro: TTS feedback

**Project:** Jo Padha So Hua  
**Builder:** Rishabh Kumar  
**Language:** Hindi  
**Voice:** `mukul_hi_suspense`  
**Audio:** 9 pre-rendered clips

## What I built

Jo Padha So Hua is a Hindi storybook where whatever a child reads aloud happens on the page.

That includes misreadings.

If a child reads *rone* (to cry) instead of *sone* (to sleep), the moon starts crying instead of falling asleep.

The story has three pages built around these word pairs:

| Page | Printed word | Misreading | Story outcome |
|---|---|---|---|
| 1 | सोने (sone) | रोने (rone) | The moon sleeps or cries. |
| 2 | फूल (phool) | धूल (dhool) | A star flower appears, or dust triggers a sneeze. |
| 3 | हँसने (hansne) | नाचने (naachne) | The moon laughs or dances. |

## How I used Bulbul v4 Pro

I generated 9 Hindi audio clips covering correct-reading reactions, misreading reactions and narration across the three pages.

I used `mukul_hi_suspense` throughout.

Every possible story reaction was known in advance, so I pre-rendered the audio instead of generating it during reading.

This removes TTS generation latency from the moment a child misreads a word. The story can play the corresponding clip immediately.

I did not time TTS generation itself.

## What worked

### Emotion tags produced actual sounds

The moon crying reaction was the most useful example.

I needed a crying sound when the child read *rone*. Bulbul rendered the cry tag as a cry rather than reading the tag aloud.

That distinction matters in a storybook. The child should hear the consequence of the word they just read.

### Hindi pronunciation was clear

The Hindi story lines sounded clear across the three pages.

This was a small vocabulary test, not a broad evaluation of Hindi pronunciation.

### The narrator stayed consistent

Using the same voice across all 9 clips made the different story branches feel like they belonged to one narrator.

The suspense in the voice also worked well before an unexpected reaction.

## What did not work as well

- **Voice fit:** The suspense voice suited the surprise reactions better than the quieter bedtime narration. A dedicated children's storyteller voice was not obvious to me.
- **Emotion control:** My implementation used tag-level emotion control. I did not establish how precisely I could adjust emotional intensity on individual words.
- **Pace:** I did not measure whether the narration pace was appropriate for early readers.

These are limitations of the setup I tested, not confirmed generation bugs.

## The one thing I would ask Sarvam to improve first

Add a dedicated Hindi children's storyteller voice.

I would like a warm, gentle narrator who can also express surprise, laughter and crying without losing the character of a bedtime storyteller.

The same voice needs to work when the moon falls asleep and when the moon suddenly starts crying.

## Ratings

| Category | Rating | Reason |
|---|---|---|
| Sounds like a real person | 4/5 | The emotional reactions helped the narrator sound human. |
| Pronunciation | 4/5 | Clear Hindi within the story's limited vocabulary. |
| Emotion | 5/5 | The cry tag produced an actual cry. |
| Pace | 3/5 | Suitable for short reactions. Not evaluated with early readers. |
| Audio quality | 4/5 | Speech and emotional sounds were distinct. |
| Speed | 3/5 | Neutral rating. Playback was pre-rendered and generation latency was not timed. |
| Ease of use | 5/5 | Sound and emotion tags worked without being spoken literally. |

## Testing and limitations

The speech recognition side used Sarvam Saaras live verbatim mode.

- The exact synthetic `sone` and `rone` clips were transcribed correctly.
- The clip test passed 12/12.
- All testing used synthetic clips or synthetic adult speech.
- Real child microphone input remains untested.

These are STT results. They do not measure TTS generation speed or establish recognition accuracy for children's voices.

The lack of real child testing is a limitation of my evaluation.

## Would I use it in production?

Yes, for pre-rendered story reactions.

A fixed set of clips can be generated, reviewed and shipped with the story. No TTS request is needed while the child is reading.

Before using live, per-child generation, I would measure generation latency and test the complete reading loop with real children using microphones.

## Links

- [Public repository](https://github.com/boxed-dev/jo-padha-so-hua)
- [Live demo](https://boxed-dev.github.io/jo-padha-so-hua/)
- [Fallback demo](https://raw.githack.com/boxed-dev/jo-padha-so-hua/main/index.html)
- [Sarvam TTS feedback form](https://tally.so/r/jex4QY)
