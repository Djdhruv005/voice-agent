# Setup Instructions

## 1. Clone the repository

```bash
git clone <repo-url>
cd voice-agent
```

## 2. Create virtual environment (recommended)

```bash
python -m venv venv
venv\Scripts\activate   # Windows
```

## 3. Install dependencies

```bash
pip install requests
```

## 4. Run the project

```bash
python main.py
```

By default, mock TTS will be used.

---

## Optional: Enable Real ElevenLabs TTS

1. Add your API key as an environment variable:

Windows:
```bash
setx ELEVEN_API_KEY "your_key_here"
```

2. In `main.py`, change:

```python
USE_REAL_TTS = True
```

Note: Real TTS requires available API credits.
