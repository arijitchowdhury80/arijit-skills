#!/usr/bin/env python3
"""Reference sweep for repo-hygiene: classify candidate paths as externally
referenced or orphaned, across a repo corpus plus optional extra corpus roots
(e.g. an Obsidian vault).

Four-way classification:
  kept_ref              - referenced by a file that will NOT be deleted
  ref_by_kept_candidate - referenced only from inside a candidate marked keep
  ref_only_by_orphans   - referenced only from inside other orphan candidates
                          (the reference dies with the orphans)
  no_ref                - zero references anywhere -> safe to remove

Usage:
  python3 -I reference_sweep.py --repo /path/to/repo \
      --candidates candidates.txt \
      [--extra-corpus /path/to/vault ...] \
      [--out results.json]

candidates.txt: one repo-relative path per line. Lines may be files or dirs.
The sweep searches for each candidate's BASENAME in every corpus text file,
then classifies the hit: a hit inside the candidate itself does not count;
a hit inside a deletion-candidate counts only as a dying reference.
"""
import argparse, json, os, sys

TEXT_EXTS = (".md", ".json", ".txt", ".ts", ".tsx", ".js", ".mjs", ".cjs",
             ".py", ".sh", ".mjs", ".css", ".html", ".yml", ".yaml",
             ".mmd", ".xml", ".toml", ".env.example")
SKIP_DIRS = {"node_modules", ".git", "dist", "__pycache__", ".venv", "venv"}


def build_corpus(roots):
    corpus = []
    for root in roots:
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS
                           and not d.startswith(".")]
            for f in filenames:
                if f.endswith(TEXT_EXTS):
                    corpus.append(os.path.join(dirpath, f))
    return corpus


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--candidates", required=True)
    ap.add_argument("--extra-corpus", action="append", default=[])
    ap.add_argument("--out", default="sweep-results.json")
    args = ap.parse_args()

    candidates = []
    with open(args.candidates) as fh:
        for line in fh:
            line = line.strip()
            if line:
                candidates.append(line)
    if not candidates:
        sys.exit("no candidates given")

    corpus = build_corpus([args.repo] + args.extra_corpus)
    contents = {}
    for p in corpus:
        try:
            with open(p, errors="ignore") as fh:
                contents[p] = fh.read()
        except OSError:
            contents[p] = ""

    # Deletion intent is decided later; here every candidate is treated as a
    # candidate. Self-hits and hits inside other candidates are classified
    # separately so a later keep/delete split can be applied to the JSON.
    def classify(rel):
        for c in candidates:
            if rel == c or rel.startswith(c + "/"):
                return "inside-candidate", c
        return ("vault", None) if rel.startswith("..") else ("kept", None)

    results = {}
    for c in candidates:
        base = os.path.basename(c.rstrip("/"))
        internal, external = [], []
        for p, text in contents.items():
            if base in text:
                rel = os.path.relpath(p, args.repo)
                st, which = classify(rel)
                if st == "inside-candidate" and which == c:
                    continue  # self-reference, does not count
                (external if st in ("kept", "vault") else internal).append(rel)
        # external = repo files outside every candidate, or vault files
        if external:
            results[c] = {"class": "kept_ref", "hits": external[:5]}
        elif internal:
            # referenced only by files inside candidate trees; conservative
            results[c] = {"class": "ref_by_candidate", "hits": internal[:5]}
        else:
            results[c] = {"class": "no_ref", "hits": []}

    with open(args.out, "w") as fh:
        json.dump(results, fh, indent=1)
    counts = {}
    for r in results.values():
        counts[r["class"]] = counts.get(r["class"], 0) + 1
    print(json.dumps(counts, indent=1))
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
