import time
import threading
import queue
import os
import requests


USE_REAL_TTS = False   

tts_queue = queue.Queue()
interrupt_flag = False


def stream_llm_response():
    text = (
        "You should explore product roles. "
        "They fit your strengths."
    )

    for word in text.split():
        yield word + " "
        time.sleep(0.12)



def is_sentence_complete(text):
    text = text.strip()
    return text.endswith((".", "!", "?"))




def mock_tts(sentence):
    print(f"\n[MOCK TTS] Generating audio for: {sentence}")
    time.sleep(0.6) 
    return "mock_audio"




def real_tts(sentence):
    api_key = os.getenv("ELEVEN_API_KEY")

    if not api_key:
        raise Exception("ELEVEN_API_KEY not set!")

    url = "https://api.elevenlabs.io/v1/text-to-speech/21m00Tcm4TlvDq8ikWAM"

    headers = {
        "Accept": "audio/mpeg",
        "Content-Type": "application/json",
        "xi-api-key": api_key
    }

    data = {
        "text": sentence,
        "model_id": "eleven_monolingual_v1",
    }

    response = requests.post(url, json=data, headers=headers)

    if response.status_code != 200:
        raise Exception(f"Error from ElevenLabs: {response.text}")

    filename = f"output_{int(time.time()*1000)}.mp3"

    with open(filename, "wb") as f:
        f.write(response.content)

    return filename



def generate_tts(sentence):
    if USE_REAL_TTS:
        return real_tts(sentence)
    else:
        return mock_tts(sentence)



def play_audio(audio):
    if USE_REAL_TTS:
        print(f"[PLAYING REAL AUDIO] {audio}")
        os.startfile(audio)
    else:
        print("[PLAYING MOCK AUDIO]")



def tts_worker():
    global interrupt_flag

    while True:
        sentence = tts_queue.get()

        if sentence is None:
            break

        if interrupt_flag:
            tts_queue.task_done()
            continue

        try:
            audio = generate_tts(sentence)
            if not interrupt_flag:
                play_audio(audio)
        except Exception as e:
            print(f"[ERROR] {e}")

        tts_queue.task_done()



def run_baseline():
    print("\n========== BASELINE ==========\n")

    start_time = time.time()

    full_response = ""
    for token in stream_llm_response():
        full_response += token

    first_audio_time = time.time() - start_time

    audio = generate_tts(full_response)
    play_audio(audio)

    total_time = time.time() - start_time

    print("\n--- BASELINE METRICS ---")
    print(f"Time to First Audio: {first_audio_time:.2f} sec")
    print(f"Total Time: {total_time:.2f} sec")



def run_streaming():
    global interrupt_flag

    print("\n========== STREAMING ==========\n")

    interrupt_flag = False
    buffer = ""
    start_time = time.time()
    first_audio_time = None

    worker = threading.Thread(target=tts_worker)
    worker.start()

    for token in stream_llm_response():
        print(f"[LLM] {token}", end="")
        buffer += token

        if is_sentence_complete(buffer):
            if first_audio_time is None:
                first_audio_time = time.time() - start_time

            tts_queue.put(buffer)
            buffer = ""

    tts_queue.join()

    tts_queue.put(None)
    worker.join()

    total_time = time.time() - start_time

    print("\n--- STREAMING METRICS ---")
    print(f"Time to First Audio: {first_audio_time:.2f} sec")
    print(f"Total Time: {total_time:.2f} sec")



if __name__ == "__main__":
    run_baseline()
    print("\n====================================\n")
    run_streaming()
