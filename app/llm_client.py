import requests

MODEL = "gemma3:4b"

def ask_llm(prompt):
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False,
            "keep_alive": "30m",
            "options": {"temperature": 0, "num_predict": 300},
        },
        timeout=600,
    )
    response.raise_for_status()
    return response.json()["response"].strip()

if __name__ == "__main__":
    print(ask_llm("In one sentence, what is a university?"))