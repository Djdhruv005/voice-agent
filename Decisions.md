# Design and Architecture Decisions

This document explains **why** certain choices were made in the project.

The goal was not to build a production system, but to clearly demonstrate
how sentence-level streaming improves voice agent responsiveness.

---

## 1. Sentence-Level Streaming

### What was done

Instead of waiting for the LLM to finish the entire response, the system checks
during streaming if a full sentence is completed.

A sentence is considered complete if it ends with:
- `.`
- `!`
- `?`

Once a sentence is complete, it is immediately sent to TTS.

### Example

If the LLM generates:"You should explore product roles. They fit your strengths."


The system will:
1. Send `"You should explore product roles."` to TTS
2. Start playing audio
3. Continue generating the next sentence

### Why this was done

- Reduces silence before the agent starts speaking
- Makes conversations feel more natural
- Matches how humans speak in real life

---

## 2. Using a Queue and Worker Thread

### What was done

- The LLM puts completed sentences into a queue
- A separate TTS worker thread reads from the queue
- LLM and TTS run independently

### Why a queue is needed

Without a queue:
- LLM would wait for TTS to finish
- Everything would become slow and blocking

With a queue:
- LLM keeps generating text
- TTS processes sentences one by one
- Nothing blocks

This follows a **producer–consumer pattern**:
- LLM = producer
- TTS = consumer

---

## 3. Mock TTS for Testing

### What was done

A mock TTS function was added that:
- Waits for a fixed amount of time
- Prints logs instead of generating real audio

### Why mock TTS was important

- Real TTS APIs have rate limits and quotas
- Benchmarks should be repeatable
- We want to test architecture, not API reliability

Real ElevenLabs TTS is implemented but disabled by default.

---

## 4. Latency Metrics

### What is measured

- **Time to First Audio**  
  How long the user waits before hearing anything.

- **Total Time**  
  Full response completion time.

### Why Time to First Audio matters more

Even if total time is the same:
- Earlier audio makes the system feel faster
- Users perceive less delay
- Conversation feels smoother

This project optimizes for **perceived latency**, not total compute time.

---

## Edge Cases Considered

- Sentence splits with abbreviations (e.g., "Dr.")
- Decimal numbers like `3.14`
- LLM stopping mid-sentence
- User interrupting while audio is playing
- TTS being slower than LLM (queue buildup)

These are documented even if not fully implemented.

---

## Possible Improvements

- Better sentence detection (regex or NLP-based)
- True streaming TTS (audio chunks instead of full sentences)
- Queue size limits and backpressure
- Real LLM streaming integration
- Stronger interrupt cancellation logic
