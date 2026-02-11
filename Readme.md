# Sentence-Level TTS Streaming Voice Agent

## What is this project?

This project is a small demo of how a voice agent can respond **faster** by speaking as soon as it has *something useful to say*, instead of waiting for the full response.

In a normal voice agent:
- The LLM first generates the full response
- Then Text-to-Speech (TTS) converts everything to audio
- The user hears silence during this time

In this project:
- The LLM response is streamed word by word
- As soon as a full sentence is completed, it is sent to TTS
- Audio starts playing earlier

This improves how fast and natural the conversation feels.

---

## Why does this matter?

Humans are very sensitive to silence in conversations.

Even if the total response time is the same, starting audio earlier makes the system feel:
- Faster
- More responsive
- More natural

This project focuses on reducing **Time to First Audio**.

---

## How the system works

### Pipeline

User Input  
→ Streaming LLM (mocked)  
→ Sentence Buffer  
→ Queue  
→ TTS Worker (separate thread)  
→ Audio Playback  

### Simple explanation

- The LLM streams text word by word
- Words are added to a buffer
- When the buffer ends with `.`, `!`, or `?`, we treat it as a full sentence
- That sentence is sent to TTS immediately
- While TTS is working, the LLM keeps generating more text

---

## Baseline vs Streaming

### Baseline approach

- Wait for full LLM response
- Send entire text to TTS
- Audio starts late

### Streaming approach

- Detect sentence during streaming
- Send sentence to TTS immediately
- Audio starts earlier

---

## Example Results

| Mode       | Time to First Audio| Total Time |
|------------|--------------------|------------|
| Baseline   | 1.09 sec           | 1.70 sec   |
| Streaming  | 0.48 sec           | 1.69 sec   |

**Key observation:**
- Total time is almost the same
- First audio starts much earlier in streaming mode

---

## Real vs Mock TTS

The project supports two TTS modes:

- **Mock TTS (default)**  
  Uses `sleep()` to simulate TTS delay.  
  This is used for stable testing and benchmarking.

- **Real ElevenLabs TTS (optional)**  
  Can be enabled with a config flag.  
  Disabled by default due to API quota limits.

---

## What this project demonstrates

- Streaming text handling
- Sentence boundary detection
- Queue-based architecture
- Running TTS in a separate thread
- Measuring latency
- Improving perceived performance
