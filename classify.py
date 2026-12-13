"""HW8: classify every .txt file in a folder with a local LLM (Ollama).

Usage: python3 classify.py books
Output: results.json, a list of {"path": ..., "category": ...}
"""
import json
import sys
import urllib.request
from pathlib import Path

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen3:8b"
CATEGORIES = {  # category name -> description given to the model
    "fiction": "novels and short stories written in prose",
    "poetry": "poems and verse, including collections of poems",
    "drama": "plays and scripts",
    "history": "history, biography, memoir, and political documents",
    "science": "science, mathematics, and nature",
    "philosophy_religion": "philosophy, ethics, and religion",
    "other": "anything else",
}
MAX_WORDS = 1500  # only the start of each book is sent to the model
OUTPUT_FILE = "results.json"


def read_excerpt(path):
    """Return the first MAX_WORDS words, skipping the Gutenberg header."""
    text = path.read_text(encoding="utf-8", errors="replace")

    # The real book starts on the line after "*** START OF THE PROJECT GUTENBERG..."
    marker = text.find("*** START OF")
    if marker != -1:
        end_of_line = text.find("\n", marker)
        text = text[end_of_line + 1:]

    # Keep line breaks: they are how the model can tell poetry from prose.
    lines = []
    word_count = 0
    for line in text.splitlines():
        lines.append(line)
        word_count += len(line.split())
        if word_count >= MAX_WORDS:
            break
    return "\n".join(lines).strip()


def classify(excerpt):
    """Ask the local model to choose one category for the excerpt."""
    category_list = "\n".join(f"- {name}: {meaning}"
                              for name, meaning in CATEGORIES.items())
    prompt = (
        "Classify the document below into exactly one category:\n"
        f"{category_list}\n\nDOCUMENT:\n{excerpt}\n\nEND OF DOCUMENT\n"
        "First describe in one short sentence what kind of writing this is. "
        "Then choose the one category that best describes the whole document."
    )
    request_body = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,  # send back one complete answer
        "think": False,   # skip the model's reasoning step, which is slow
        "options": {"temperature": 0, "num_ctx": 4096},
        # This schema forces the category to be one from our list. Writing the
        # description first makes the model's choice more accurate.
        "format": {
            "type": "object",
            "properties": {
                "description": {"type": "string"},
                "category": {"type": "string", "enum": list(CATEGORIES)},
            },
            "required": ["description", "category"],
        },
    }
    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(request_body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=300) as response:
        reply = json.load(response)

    # The model's answer is itself a JSON string, e.g.
    # '{"description": "A novel about...", "category": "fiction"}'
    return json.loads(reply["message"]["content"])["category"]


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 classify.py <folder>")

    files = sorted(Path(sys.argv[1]).rglob("*.txt"))  # includes subfolders
    if not files:
        sys.exit(f"No .txt files found in {sys.argv[1]}")

    results = []
    for number, path in enumerate(files, start=1):
        try:
            category = classify(read_excerpt(path))
        except (OSError, ValueError, KeyError) as error:
            print(f"[{number}/{len(files)}] {path}: FAILED ({error})")
            continue
        print(f"[{number}/{len(files)}] {path}: {category}")
        results.append({"path": str(path), "category": category})

    Path(OUTPUT_FILE).write_text(json.dumps(results, indent=2))
    print(f"Saved {len(results)} of {len(files)} results to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
