"""Write the settings your app needs on the web, ready to paste into the hosting service's Secrets box.

    python deploy/make_secrets.py                  (from the projects/3 folder)
    python deploy/make_secrets.py a-code-I-chose   (to choose the access code yourself)

It writes outputs/streamlit_secrets.toml and prints no keys. That file holds your two keys.
Git ignores the outputs folder, so the file cannot be committed. Delete it once the app is running.
"""
import json
import secrets
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
NEEDED = ["AZURE_OPENAI_ENDPOINT", "AZURE_OPENAI_API_KEY", "AZURE_OPENAI_CHAT_DEPLOYMENT",
          "AZURE_SEARCH_ENDPOINT", "AZURE_SEARCH_API_KEY", "AZURE_SEARCH_INDEX"]
OPTIONAL = ["AZURE_OPENAI_EMBEDDING_DEPLOYMENT"]       # only if you gave your embedding deployment another name

if __name__ == "__main__":
    from bootcamp import settings

    have = settings()
    missing = [name for name in NEEDED if not have.get(name)]
    if missing:
        raise SystemExit("Missing settings: " + ", ".join(missing) + ". Run  python deploy/selfcheck.py  to see what is wrong.")
    code = sys.argv[1] if len(sys.argv) > 1 else secrets.token_hex(4)
    names = NEEDED + [name for name in OPTIONAL if have.get(name)]
    lines = [f"{name} = {json.dumps(have[name])}" for name in names] + [f"APP_ACCESS_CODE = {json.dumps(code)}"]
    file = PROJECT / "outputs" / "streamlit_secrets.toml"
    file.parent.mkdir(exist_ok=True)
    file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {file.relative_to(PROJECT)}: {len(lines)} lines, two of them keys. No key is printed here.")
    print("1. Open that file, select everything and copy it. Stop sharing your screen first.")
    print("2. Paste it into the Secrets box when you deploy the app. The README has the steps.")
    print("3. Delete the file.")
    print(f"Visitors will need this access code: {code}")
