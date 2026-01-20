
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
AGENT v6.2 (Improved)
- Default model: mistral-small3.2 (fast + capable)
- Dataset is NOT copied; LLM scripts load via ../../data.csv
- Adds “Essence from errors” memory to stop repeated mistakes
- Adds deterministic decoding (temperature decay)
- Auto-installs pandas / plotly / numpy / kaleido
- Absolute paths everywhere
- venv-safe (no -I)
- Progress bar + full logging
"""

import argparse
import json
import os
import re
import subprocess
import sys
import textwrap
from datetime import datetime
from pathlib import Path
from typing import Optional, Tuple
from urllib.request import Request, urlopen
from tqdm import tqdm


############################################################
# PNG VALIDATION (IHDR PARSER)
############################################################
def read_png_size(p: Path) -> Optional[Tuple[int, int]]:
    try:
        with p.open("rb") as f:
            sig = f.read(8)
            if sig != b"\x89PNG\r\n\x1a\n":
                return None

            length = int.from_bytes(f.read(4), "big")
            if f.read(4) != b"IHDR":
                return None

            ihdr = f.read(length)
            w = int.from_bytes(ihdr[0:4], "big")
            h = int.from_bytes(ihdr[4:8], "big")
            return w, h
    except:
        return None


def png_is_target(p: Path, w: int, h: int) -> bool:
    size = read_png_size(p)
    return size == (w, h)


############################################################
# LOGGING
############################################################
def log(logfile: Path, text: str, also_print: bool = True):
    ts = datetime.now().strftime("%H:%M:%S")
    line = f"[{ts}] {text}"
    if also_print:
        print(line)
    logfile.write_text(logfile.read_text() + line + "\n", encoding="utf-8")


############################################################
# EXTRACT ESSENCE FROM LOG (DO-NOT-REPEAT MEMORY)
############################################################
def extract_essence_from_log(log_path: Path, max_iters: int = 10) -> str:
    if not log_path.exists():
        return ""

    raw = log_path.read_text(encoding="utf-8", errors="ignore")
    chunks = [c for c in raw.split("=== ITERATION ") if "STDERR:" in c or "Return code:" in c]
    chunks = chunks[-max_iters:]

    bullets = []
    for c in chunks:
        low = c.lower()

        if "no module named 'pandas'" in low or '"pandas"' in low:
            bullets.append("Always import pandas as pd.")

        if "no module named 'plotly'" in low or '"plotly"' in low:
            bullets.append("Always import plotly and plotly.express as px.")

        if "kaleido" in low or "image export using the 'kaleido' engine" in low:
            bullets.append("Always export PNG using kaleido: fig.write_image('output.png', engine='kaleido').")

        if "file not found" in low and "data.csv" in low:
            bullets.append("Always load dataset using script-relative path join via __file__.")

        if "keyerror" in low and ("item" in low or "2005" in low):
            bullets.append("Ensure the dataframe cleaning correctly handles 'item' and YYYYMM columns.")

        if "timeout" in low:
            bullets.append("Keep runtime simple and efficient (<60s).")

        if "invalid" in low and "width" in low:
            bullets.append("Output must be exactly 3840x2160 PNG.")

    # De-duplicate
    out = []
    seen = set()
    for b in bullets:
        if b not in seen:
            seen.add(b)
            out.append(f"- {b}")

    return "DO-NOT-REPEAT RULES:\n" + "\n".join(out) if out else ""


def essence_message(essence: str) -> dict:
    if not essence.strip():
        return {}
    content = textwrap.dedent(f"""
    The following rules were extracted from previous errors. You MUST obey them:

    {essence}

    Produce a corrected, complete Python script in one ```python fenced block.
    """).strip()
    return {"role": "user", "content": content}


############################################################
# OLLAMA API (WITH TEMPERATURE + SEED)
############################################################
OLLAMA_URL = "http://127.0.0.1:11434/api/chat"

def ollama_chat(model: str, messages: list, temperature: float = 0.15, seed: int = 42) -> str:
    payload = {
        "model": model,
        "messages": messages,
        "stream": False,
        "options": {
            "temperature": temperature,
            "seed": seed
        }
    }
    req = Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"}
    )
    with urlopen(req, timeout=180) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
        obj = json.loads(raw)
        return obj["message"]["content"]


############################################################
# CODE EXTRACTION
############################################################
CODE_RE = re.compile(r"```(?:python)?\s*(.*?)```", re.DOTALL)

def extract_code(txt: str) -> str:
    m = CODE_RE.search(txt)
    if m:
        return m.group(1).strip()
    return txt.strip()


############################################################
# SCRIPT EXECUTION (NO -I)
############################################################
def run_script(script: Path, timeout: int):
    cmd = [sys.executable, str(script.resolve())]
    proc = subprocess.run(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=str(script.parent),
        text=True,
        timeout=timeout
    )
    return proc.returncode, proc.stdout, proc.stderr


############################################################
# SAFE AUTO-INSTALL (pandas, numpy, plotly, kaleido)
############################################################
ALLOWED = {
    "pandas": "pandas",
    "plotly": "plotly",
    "numpy": "numpy",
    "kaleido": "kaleido",
}

def maybe_install_deps(stderr: str) -> bool:
    installed = False

    # Case A: Missing modules
    missing = re.findall(r"No module named ['\"]([]", stderr)
    for m in missing:
        pkg = m.split(".")[0]
        if pkg in ALLOWED:
            print(f"[auto-install] Installing {pkg} …")
            subprocess.call([sys.executable, "-m", "pip", "install", ALLOWED[pkg]])
            installed = True

    # Case B: Plotly PNG export needs kaleido
    if "kaleido" in stderr.lower():
        print("[auto-install] Installing kaleido for plotly PNG export …")
        subprocess.call([sys.executable, "-m", "pip", "install", "kaleido"])
        installed = True

    return installed


############################################################
# PROMPTS
############################################################
def system_prompt():
    return (
        "You are a senior Python engineer.\n"
        "Return ONLY one Python script in ONE ```python fenced block.\n"
        "\nDATASET:\n"
        "- Dataset is at '../../data.csv' relative to this script.\n"
        "- Load it via:\n"
        "    import os\n"
        "    data_path = os.path.join(os.path.dirname(__file__), '..', '..', 'data.csv')\n"
        "\nCOLUMNS:\n"
        "- Column 0: 'item'\n"
        "- Rows 2–13 contain 12 inflation index subgroups.\n"
        "- Columns 2..N have headers like 200501..202511.\n"
        "- Cleaned columns must remain YYYYMM as strings (e.g., '200501').\n"
        "\nPLOTTING RULES:\n"
        "- Use pandas for data cleaning.\n"
        "- Use plotly or plotly.express.\n"
        "- Export a 4K PNG (3840x2160) as 'output.png'.\n"
        "- Must use kaleido for PNG export.\n"
        "- Code must run headless.\n"
    )


def user_prompt(width, height, outfile):
    return (
        f"Write a complete Python script that:\n"
        f"- Loads '../../data.csv' using script-relative path join.\n"
        f"- Cleans and normalizes the year-month columns (200501..202511).\n"
        f"- Prints the cleaned dataframe.\n"
        f"- Creates a Plotly figure.\n"
        f"- Saves a {width}x{height} PNG to '{outfile}' using kaleido.\n"
        f"- Uses pandas + plotly only.\n"
    )


def fix_prompt(prev, out, err, width, height, outfile):
    return (
        "Fix the script. Return only ONE ```python block.\n"
        "The script must load '../../data.csv' using script-relative path join.\n"
        "Then print the dataframe before plotting.\n"
        "Previous code:\n" + prev +
        "\n---STDOUT---\n" + out +
        "\n---STDERR---\n" + err +
        f"\nRequirements:\n- Output {width}x{height} PNG '{outfile}'.\n"
        "- Use pandas + plotly.\n"
        "- Use kaleido for PNG export.\n"
    )


############################################################
# MAIN
############################################################
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="mistral-small3.2")
    ap.add_argument("--outfile", default="output.png")
    ap.add_argument("--width", type=int, default=3840)
    ap.add_argument("--height", type=int, default=2160)
    ap.add_argument("--data", default="data.csv")
    ap.add_argument("--max-iters", type=int, default=100)
    ap.add_argument("--timeout", type=int, default=200)
    ap.add_argument("--auto-install", action="store_true")
    args = ap.parse_args()

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_dir = Path("agent_runs") / f"run_{ts}"
    run_dir.mkdir(parents=True, exist_ok=True)

    logfile = run_dir / "run.log"
    logfile.write_text("=== RUN START ===\n", encoding="utf-8")

    log(logfile, f"Python: {sys.executable}")
    log(logfile, f"Model: {args.model}")
    log(logfile, f"Run directory: {run_dir.resolve()}")

    dataset_path = Path(args.data).expanduser().resolve()
    if not dataset_path.exists():
        log(logfile, f"ERROR: Dataset not found: {dataset_path}")
        print("Tip: use --data /full/path/to/data.csv")
        return 2

    log(logfile, f"Dataset found: {dataset_path}")

    messages = [
        {"role": "system", "content": system_prompt()},
        {"role": "user", "content": user_prompt(args.width, args.height, args.outfile)}
    ]

    temperature = 0.18

    for i in tqdm(range(1, args.max_iters + 1), desc="Agent Progress", ncols=100):
        log(logfile, f"=== ITERATION {i} ===")

        # Inject essence (derived from previous failures)
        essence = extract_essence_from_log(logfile, max_iters=10)
        if essence:
            messages.append(essence_message(essence))

        response = ollama_chat(args.model, messages, temperature=temperature)
        code = extract_code(response)

        script = run_dir / f"candidate_{i:02d}.py"
        script.write_text(code, encoding="utf-8")

        log(logfile, f"Script saved: {script.resolve()}")
        log(logfile, f"---CODE START---\n{code}\n---CODE END---")

        try:
            rc, out, err = run_script(script, args.timeout)
        except subprocess.TimeoutExpired:
            rc, out, err = 124, "", "TimeoutExpired"

        log(logfile, f"Return code: {rc}")
        log(logfile, f"STDOUT:\n{out}")
        log(logfile, f"STDERR:\n{err}")

        png = run_dir / args.outfile
        if rc == 0 and png_is_target(png, args.width, args.height):
            log(logfile, f"SUCCESS: {png.resolve()}")
            print("\nSUCCESS:", png.resolve())
            return 0

        # Auto-install deps
        if args.auto_install and "No module named" in err or "kaleido" in err.lower():
            if maybe_install_deps(err):
                log(logfile, "Retrying after auto-install…")
                rc2, out2, err2 = run_script(script, args.timeout)
                log(logfile, f"Return code: {rc2}")
                log(logfile, f"STDOUT:\n{out2}")
                log(logfile, f"STDERR:\n{err2}")
                if rc2 == 0 and png_is_target(png, args.width, args.height):
                    log(logfile, f"SUCCESS AFTER INSTALL: {png.resolve()}")
                    print("\nSUCCESS:", png.resolve())
                    return 0

        # Reduce temperature to stop repetition
        temperature = max(0.05, temperature - 0.015)

        fixmsg = fix_prompt(code, out, err, args.width, args.height, args.outfile)
        messages.append({"role": "assistant", "content": response})
        messages.append({"role": "user", "content": fixmsg})

    log(logfile, "FAILED after max iterations.")
    print("\nFAILED — see log:", logfile.resolve())
    return 1


if __name__ == "__main__":
    sys.exit(main())
