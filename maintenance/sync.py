"""Prepare a reviewed fork delta in an otherwise clean, disposable GitHub Actions checkout."""
import argparse
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

BASELINE = "maintenance/upstream.sha"
# These are owned by the fork, even if an upstream release deletes or renames them.
OWNED = {
    "AGENTS.md", "LICENSE", "shared/site.ts", "web/design.md", "web/public/_headers",
    "web/public/docs-prefetch.json", "web/public/_routes.json", "web/public/404.html", "wrangler.jsonc", "wrangler.proxy.jsonc",
    "worker/wrangler.json", "vercel.json", "data/collections/README.md", "docs/site.config.ts", "docs/scripts/update-batches.ts",
    "web/telemetry.json", "web/src/components/disclaimer-dialog.tsx",
    "web/src/components/manual-poll.tsx", "web/src/components/poll-model-picker.tsx",
    "web/src/components/sponsor-link.tsx", "web/src/components/star-prompt.tsx",
    "web/src/lib/detection-stats.ts", "web/src/lib/star.ts", "web/src/lib/telemetry.ts",
}
OWNED_PREFIXES = (
    ".", "maintenance/", "examples/", "README.", "web/public/branding/", "web/src/assets/branding/",
    "docs/content/docs/quick-start.", "docs/content/docs/disclaimer.", "docs/content/docs/index.", "docs/content/docs/development/design.",
    "docs/content/docs/development/release.", "docs/content/docs/deployment/index.",
)
TEXT = {".md", ".mdx", ".ts", ".tsx", ".js", ".jsx", ".html", ".css", ".json",
        ".jsonc", ".go", ".mod", ".rs", ".toml", ".py", ".yaml", ".yml"}


def git(*args, data=None, env=None):
    return subprocess.run(["git", *args], input=data, stdout=subprocess.PIPE, check=True, env=env).stdout


def files(rev):
    records = {}
    for row in git("ls-tree", "-rz", rev).split(b"\0"):
        if row:
            attrs, name = row.split(b"\t", 1)
            mode, _, oid = attrs.decode().split()
            records[name.decode()] = (mode, oid)
    return records


def content(name, oid):
    data = git("cat-file", "blob", oid)
    if Path(name).suffix not in TEXT or name.startswith(("holdout/", "data/")) or b"\0" in data:
        return data
    # Apply the same mapping to BOTH upstream revisions. This avoids collisions with
    # local links next to a line that changed. Unmapped references fail the site check.
    text = data.decode()
    if name == "docs/content/batches.json":
        records = json.loads(text)
        # Only publish checksum metadata. Historical raw files live outside this fork.
        safe = [{key: row[key] for key in ("name", "date", "bytes", "sha256")} for row in records]
        if not all(isinstance(row["bytes"], int) and row["bytes"] > 0
                   and re.fullmatch(r"[a-zA-Z0-9_.+-]+", row["name"])
                   and re.fullmatch(r"\d{4}-\d{2}-\d{2}", row["date"])
                   and re.fullmatch(r"[a-f0-9]{64}", row["sha256"]) for row in safe):
            raise ValueError("unexpected archive metadata")
        return (json.dumps(safe, ensure_ascii=False, indent=2) + "\n").encode()
    text = re.sub(r"https://ikale\.io/\?utm_[^'\"\s)]+", "https://www.lily.lat/", text)
    text = text.replace("lm.ikale.io", "dubias.lily.lat").replace("by Ikaleio", "by Lily")
    text = re.sub(r"Ikaleio/dubias(?![\w-])", "jacklilyhello/dubias", text, flags=re.I)
    if name.endswith((".mdx", ".md")):
        text = text.replace("npx lmfpd@latest", "bun run fpd")
        # New historical entries can retain an archive filename and checksum, but never
        # advertise a download on the fork unless a maintainer actually publishes it.
        text = re.sub(r"\[([^\]]+)\]\(https://github\.com/Ikaleio/dubias-collections/releases/download/[^/]+/([^/)]+)\)",
                      r"\1 (`\2`)", text, flags=re.I)
    return text.encode()


def combine(name, before, after, local, temp):
    if local == after or (before and not local):
        return local  # A local removal must stay removed.
    if not after:
        if before != local:
            raise ValueError("upstream deletes a locally changed file")
        return None
    mode, oid = after
    incoming = content(name, oid)
    if local != before:
        if not before or not local or before[0] != local[0] or mode != before[0]:
            raise ValueError("file creation or mode conflict")
        current = git("cat-file", "blob", local[1])
        base = content(name, before[1])
        if incoming == base:
            return local
        if current != base:
            if Path(name).suffix not in TEXT or b"\0" in current + base + incoming:
                raise ValueError("locally customized binary or generated file")
            for key, value in (("ours", current), ("base", base), ("theirs", incoming)):
                (temp / key).write_bytes(value)
            result = subprocess.run(["git", "merge-file", "-p", "ours", "base", "theirs"],
                                    cwd=temp, stdout=subprocess.PIPE)
            if result.returncode:
                raise ValueError("overlapping edits")
            incoming = result.stdout
    return mode, git("hash-object", "-w", "--stdin", data=incoming).decode().strip()


def prepare(target):
    base = Path(BASELINE).read_text().strip()
    if not all(re.fullmatch(r"[a-f0-9]{40}", sha) for sha in (target, base)):
        raise SystemExit("Expected two full Git commit IDs")
    if git("status", "--porcelain", "--untracked-files=normal"):
        raise SystemExit("Use a clean checkout for synchronization")
    if target == base:
        return git("rev-parse", "HEAD^{tree}").decode().strip()
    old, new, local = files(base), files(target), files("HEAD")
    errors, changes = [], {}
    with tempfile.TemporaryDirectory() as tmp:
        for name in sorted(set(old) | set(new)):
            if old.get(name) == new.get(name) or name in OWNED or name.startswith(OWNED_PREFIXES):
                continue
            if (any(part.startswith(".") or part in ("node_modules", "dist") for part in name.split("/"))
                    or not name.isprintable() or "\\" in name
                    or any(tree[name][0] not in ("100644", "100755") for tree in (new, old, local) if name in tree)):
                errors.append(f"{name!r}: review path, symlink or submodule")
                continue
            try:
                entry = combine(name, old.get(name), new.get(name), local.get(name), Path(tmp))
                if entry != local.get(name):
                    changes[name] = entry
            except ValueError as error:
                errors.append(f"{name!r}: {error}")
        if errors:
            raise SystemExit("Upstream update requires review:\n" + "\n".join(errors))
        changes[BASELINE] = ("100644", git("hash-object", "-w", "--stdin",
                                          data=(target + "\n").encode()).decode().strip())
        # Assemble the whole tree first. No partially resolved merge reaches the working copy.
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(tmp) / "index"))
        git("read-tree", "HEAD", env=env)
        entries = []
        for name, entry in changes.items():
            mode, oid = entry or ("0", "0" * 40)
            entries.append(f"{mode} {oid}\t{name}\0".encode())
        git("update-index", "-z", "--index-info", env=env, data=b"".join(entries))
        tree = git("write-tree", env=env).decode().strip()
        git("read-tree", "-m", "-u", "HEAD", tree)
        if git("write-tree").decode().strip() != tree:
            raise SystemExit("Staging did not reproduce the candidate tree")
        return tree


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", help="Full upstream commit ID, already fetched and checked for ancestry")
    print(prepare(parser.parse_args().target))
