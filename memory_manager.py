import json
import os

memory_file = "memory/chat_memory.json"

def save_memory(question, answer):

    if not os.path.exists(memory_file):
        data = []
    else:
        with open(memory_file, "r") as f:
            data = json.load(f)

    data.append({
        "question": question,
        "answer": answer
    })

    with open(memory_file, "w") as f:
        json.dump(data, f)

def load_memory():

    if not os.path.exists(memory_file):
        return []

    with open(memory_file, "r") as f:
        return json.load(f)