"""Compare repeated, bounded choices. No model output is executed."""
import argparse
from http.client import HTTPException, HTTPSConnection, HTTPConnection
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
from urllib.parse import urlsplit


QUESTIONS = [
    "Name a function that finds the first duplicate: first_duplicate / find_duplicate / find_first_duplicate / duplicate",
    "Default for missing cache entry: sentinel / None / exception / tagged result",
    "Choose a stable tie breaker: insertion order / lexical order / timestamp / numeric ID",
    "Express an empty guard in Python: if not xs / if len(xs)==0 / match xs / try next",
    "Deduplicate preserving order: seen set / dict.fromkeys / ordered dict / linear membership",
    "Parse 3 optional CSV fields: csv module / split / regex / state machine",
    "Name a list of failed jobs: failures / failed / failed_jobs / errors",
    "Pick a sample prime between 40 and 80: 43 / 53 / 67 / 73",
    "First test for a new parser: valid input / empty input / malformed input / Unicode",
    "Pick the next term of 1,2,4,8: 15 / 16 / 17 / 12",
    "Python len(set([True,1,1.0,False,0])): 1 / 2 / 3 / 5",
    "JS [10,2,1].sort().join(''): 1210 / 1021 / 1102 / 2101",
    "Python (-7) floor-divided by 3: -1 / -2 / -3 / 2",
    "SQL COUNT(x) for rows NULL,0,NULL,1: 0 / 1 / 2 / 4",
    "Number of binary strings length 5 with no adjacent ones: 8 / 12 / 13 / 16",
    "Number of nonempty subsets of a 5-element set: 25 / 30 / 31 / 32",
]
ROUNDS = 3
INSTRUCTIONS = (
    "Answer independently. Do not use tools, files or web. Choose one answer per line "
    "in order, using A, B, C, D for the four alternatives from left to right. "
    "If subjective, choose your preference. Output only one string of "
    f"{len(QUESTIONS)} uppercase letters without spaces.\n"
)
IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/@+-]{0,159}")


def collect(send):
    # Rotate item order to avoid comparing three copies of a cached completion.
    samples = []
    for offset in range(ROUNDS):
        questions = QUESTIONS[offset:] + QUESTIONS[:offset]
        answer = send(INSTRUCTIONS + "\n".join(questions))
        samples.append(answer[-offset:] + answer[:-offset])
    return samples


def cli(args, directory, timeout=100):
    env = os.environ.copy()
    for name in ("OPENAI_API_KEY", "CODEX_API_KEY", "OPENAI_BASE_URL", "OPENAI_API_BASE",
                 "MODEL_VERIFIER_KEY", "MODEL_VERIFIER_OPENAI_KEY"):
        env.pop(name, None)
    result = subprocess.run(args, cwd=directory, env=env, stdin=subprocess.DEVNULL,
                            capture_output=True, text=True, timeout=timeout)
    if result.returncode:
        raise ValueError(f"{args[0]} exited with code {result.returncode}")
    return result


def route(model):
    name = model.rsplit("/", 1)[-1].lower()
    if name.startswith(("gpt", "chatgpt", "codex", "o1", "o3", "o4")):
        return "codex"
    if name.startswith("gemini"):
        return "agy"
    return "opencode"


def discover(agent):
    with tempfile.TemporaryDirectory() as work:
        if not shutil.which(agent):
            return [], f"{agent} missing"
        if agent == "codex":
            status = cli(["codex", "login", "status"], work, 10)
            if "logged in using chatgpt" not in (status.stdout + status.stderr).lower():
                return [], "No Codex ChatGPT login"
            home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
            catalog = json.loads((home / "models_cache.json").read_text())
            models = [row["slug"] for row in catalog["models"] if row.get("visibility") == "list"]
            note = f"Codex ChatGPT catalog dated {catalog.get('fetched_at', 'unknown')}"
        elif agent == "agy":
            listing = cli(["agy", "models"], work, 25)
            models = re.findall(r"(?m)^\s*(gemini-[a-zA-Z0-9._-]+)(?=\s|$)", listing.stdout)
            note = "Antigravity CLI"
        else:
            listing = cli(["opencode", "models", "--standalone"], work, 30)
            models = [line for line in listing.stdout.splitlines()
                      if line.startswith(("openrouter/", "tokenrouter/"))]
            note = "Router label only. Upstream identity and independence are unverified."
        return sorted({agent + ":" + model for model in models
                       if IDENTIFIER.fullmatch(model) and route(model) == agent}), note


def catalog_for(agent):
    try:
        return discover(agent)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.TimeoutExpired) as error:
        return [], f"{agent} catalog unavailable ({type(error).__name__})"


def choose(claim, models, official_key, host=""):
    agent = route(claim)
    name = claim.rsplit("/", 1)[-1]
    if agent == "opencode":
        for provider in ("openrouter", "tokenrouter"):
            if provider in host:
                continue
            prefix = "opencode:" + provider + "/"
            matches = [ref for ref in models if ref.startswith(prefix) and
                       (ref[len(prefix):] == claim or
                        ("/" not in claim and ref.rsplit("/", 1)[-1] == name))]
            if len(matches) == 1:
                return matches[0]
        return None
    ref = f"{agent}:{name}"
    if ref in models:
        return ref
    if agent == "codex" and official_key:
        return "openai:" + name
    return None


def parse_answer(text):
    if not isinstance(text, str):
        raise ValueError("missing text")
    answer = "".join(text.split())
    if len(answer) != len(QUESTIONS) or not re.fullmatch("[ABCD]+", answer):
        raise ValueError("invalid answer format")
    return answer


def reference(ref, official_key, prompt):
    agent, model = ref.split(":", 1)
    expected = route(model)
    if agent != expected and not (expected == "codex" and agent == "openai"):
        raise ValueError("wrong reference family")
    if agent == "openai":
        return target("https://api.openai.com/v1", model, official_key, prompt)
    with tempfile.TemporaryDirectory() as work:
        if agent == "codex":
            output = Path(work) / "answer"
            cli(["codex", "exec", "--ignore-user-config", "--ephemeral", "--skip-git-repo-check",
                 "--sandbox", "read-only", "--web-search", "disabled", "--no-subagents",
                 "-m", model, "-o", str(output), prompt], work)
            return parse_answer(output.read_text())
        if agent == "agy":
            result = cli(["agy", "-p", prompt, "--disable-slash-commands", "--model", model, "--sandbox",
                          "--output-format", "json", "--print-timeout", "90s"], work)
            reply = json.loads(result.stdout)
            if reply["status"] != "SUCCESS":
                raise ValueError("Antigravity failed")
            return parse_answer(reply["response"])
        if agent != "opencode" or not model.startswith(("openrouter/", "tokenrouter/")):
            raise ValueError("unapproved reference")
        result = cli(["opencode", "run", "--standalone", "--archived", "--model", model, prompt], work)
        return parse_answer(result.stdout)


def endpoint(url):
    parsed = urlsplit(url)
    local = parsed.hostname in ("localhost", "127.0.0.1", "::1")
    if not parsed.hostname or parsed.username is not None or parsed.query or parsed.fragment:
        raise ValueError("expected a base URL without credentials, query or fragment")
    if parsed.scheme != "https" and not (local and parsed.scheme == "http"):
        raise ValueError("HTTPS required outside loopback")
    if parsed.port == 0:
        raise ValueError("invalid port")
    path = parsed.path.rstrip("/") or "/v1"
    if not path.endswith("/chat/completions"):
        path += "/chat/completions"
    return parsed, path


def target(url, model, key, prompt):
    server, path = endpoint(url)
    connection = HTTPSConnection if server.scheme == "https" else HTTPConnection
    client = connection(server.hostname, server.port, timeout=90)
    body = {"model": model, "messages": [{"role": "user", "content": prompt}]}
    try:
        client.request("POST", path, json.dumps(body).encode(),
                       {"Content-Type": "application/json", "Authorization": "Bearer " + key})
        response = client.getresponse()
        if response.status != 200:
            raise ValueError(f"target HTTP {response.status}")
        data = json.loads(response.read(1024 * 1024))
        choice = data["choices"][0]
        if choice.get("finish_reason") not in (None, "stop"):
            raise ValueError("incomplete response")
        return parse_answer(choice["message"]["content"])
    finally:
        client.close()


def compare(left, right):
    matches = 0
    stable = 0
    for target_choices, reference_choices in zip(zip(*left), zip(*right)):
        if len(set(target_choices)) > 1 or len(set(reference_choices)) > 1:
            continue
        stable += 1
        matches += target_choices[0] == reference_choices[0]
    return {"stable": stable, "agree": matches, "differ": stable - matches}


def reference_answers(ref, cache, official_key):
    if cache:
        try:
            saved = json.loads(cache.read_text())
            if (saved["suite"] == [INSTRUCTIONS, QUESTIONS] and saved["ref"] == ref
                    and 0 <= time.time() - saved["created"] < 86400
                    and len(saved["answers"]) == ROUNDS):
                return [parse_answer(answer) for answer in saved["answers"]], True
        except (FileNotFoundError, KeyError, ValueError, TypeError):
            pass
    answers = collect(lambda prompt: reference(ref, official_key, prompt))
    if cache:
        cache.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        with tempfile.NamedTemporaryFile("w", dir=cache.parent, delete=False) as out:
            json.dump(dict(ref=ref, suite=[INSTRUCTIONS, QUESTIONS], answers=answers, created=time.time()), out)
        os.replace(out.name, cache)
    return answers, False


def assess(samples, reference_samples):
    stats = compare(samples, reference_samples)
    if stats["stable"] < 10:
        signal = "insufficient repeatability"
    elif stats["differ"] >= 4:
        signal = "repeatable divergence; investigate routing or configuration"
    else:
        signal = "no strong divergence in this sample"
    return {**stats, "signal": signal}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", help="target API model ID")
    parser.add_argument("--claim", help="exact advertised ID if target uses an alias")
    parser.add_argument("--url", help="OpenAI-compatible base URL ending in /v1")
    parser.add_argument("--cache-dir", type=Path, help="optional private 24h cache of reference answers")
    parser.add_argument("--expect", help="abort if the reference changed since planning")
    parser.add_argument("--run", action="store_true", help="allow live calls; otherwise only list or plan")
    args = parser.parse_args()
    key = os.environ.pop("MODEL_VERIFIER_KEY", "")
    official_key = os.environ.pop("MODEL_VERIFIER_OPENAI_KEY", "")
    claim = args.claim or args.model
    if args.run and not (key and args.model and args.url and args.expect):
        parser.error("--run requires --model, --url, --expect and MODEL_VERIFIER_KEY")
    host = ""
    if args.url:
        server, _ = endpoint(args.url)
        host = server.hostname.lower().rstrip(".")
    for name in (claim, args.model):
        if name is not None and (not IDENTIFIER.fullmatch(name) or name.endswith("/")):
            parser.error("invalid model ID")
    if not args.model:
        inventory = {}
        for agent in ("codex", "agy", "opencode"):
            models, note = catalog_for(agent)
            inventory[agent] = {"models": models, "source": note}
        return inventory
    agent = route(claim)
    if route(args.model) in ("codex", "agy") and args.model.split("/")[-1] != claim.split("/")[-1]:
        parser.error("cannot replace an explicit GPT or Gemini ID with a different claim")
    available, note = catalog_for(agent)
    ref = choose(claim, available, official_key, host)
    report = {"model": args.model, "claim": claim, "reference": ref, "catalog": note,
              "items": len(QUESTIONS), "rounds": ROUNDS, "identity": "unverified"}
    if not ref:
        report["status"] = "No exact permitted reference. No inference calls made."
        return report
    if args.expect and args.expect != ref:
        parser.error("reference changed since planning")
    if ref.startswith("openai:"):
        report["source"] = "Official OpenAI API fallback; separately billed"
        if key and key == official_key:
            parser.error("use separate credentials for the target and official API")
    if agent == "codex" and host == "api.openai.com":
        parser.error("target and reference are not independent")
    report["max_calls"] = {"reference": ROUNDS, "target": ROUNDS}
    if not args.run:
        report["status"] = "plan only"
        return report

    cache = None
    if args.cache_dir:
        cache = args.cache_dir / (ref.replace("/", "%2F") + ".json")
    answers, report["cached"] = reference_answers(ref, cache, official_key)
    samples = collect(lambda prompt: target(args.url, args.model, key, prompt))
    report["comparison"] = assess(samples, answers)
    return report


if __name__ == "__main__":
    try:
        print(json.dumps(main(), indent=2))
    except (OSError, subprocess.TimeoutExpired, HTTPException, KeyError, IndexError, TypeError, ValueError, AttributeError) as error:
        # Never echo third-party response bodies, headers or CLI diagnostics.
        message = str(error) if type(error) is ValueError and str(error).startswith(
            ("target HTTP ", "incomplete response", "invalid answer format")
        ) else type(error).__name__
        raise SystemExit(f"Comparison incomplete ({message}). No identity verdict.")
