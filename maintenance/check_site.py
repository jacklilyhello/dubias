"""Verify Lily's public surfaces before accepting an update or publishing a Pages build."""
import argparse
import hashlib
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

OWNER = "https://www.lily.lat/"
ORIGIN = "https://dubias.lily.lat"
REPO = "https://github.com/jacklilyhello/dubias"
LOGO = "6536cfcfd78ce23a24dc257367be678d2b0b4feb976d181f457206226f1d5420"
# Keep the upstream reference out of the product. This list is only read by maintainers and CI.
RETIRED = re.compile(
    r"ikale(?:io|\.io)|\bika\.zip|isif\.net|kohakudama|rybbit|6cf9c2f050cc|modeltrace|xqy2006|"
    r"affiliation_code|sponsor[-_ ]?(?:link|view|click|slot)|fp-sponsor|adsbygoogle|googlesyndication|"
    r"star[-_]?prompt|manual[-_]?poll|fp-disclaimer|disclaimer[-_]?dialog|zhDisclaimerCheck|"
    r"detection[-_]?stats|cdn\.jsdmirror\.com|jacklilyhello/dubias-(?:sampling|collections)", re.I | re.ASCII)
AD_COPY = re.compile(r"\b(?:sponsored|sponsor|advertisement|adslot|adserver|affiliate)\b|赞助|贊助|广告|廣告", re.I)
# New public destinations require an explicit decision in the fork.
HOSTS = set("""
www.lily.lat dubias.lily.lat github.com raw.githubusercontent.com token.actions.githubusercontent.com
www.w3.org localhost 127.0.0.1 192.168.1.10 example.com api.example.com
api.anthropic.com api.openai.com openrouter.ai generativelanguage.googleapis.com api.kimi.com
workers.cloudflare.com deploy.workers.cloudflare.com developers.cloudflare.com
dubias-api-proxy.example.workers.dev dubias-api-proxy
developers.openai.com help.openai.com platform.claude.com support.claude.com
docs.cloud.google.com learn.microsoft.com api-docs.deepseek.com
arxiv.org proceedings.mlr.press www.semanticscholar.org link.springer.com bun.com
192.168.1.20 203.0.113.10 nas console.cloud.google.com entra.microsoft.com platform.openai.com
my-resource.openai.azure.com portal.azure.com
""".split())
SOURCES = [Path(p) for p in (
    "web/src", "web/public", "web/index.html", "web/vite.config.ts", "web/scripts",
    "docs/app", "docs/content", "docs/site.config.ts", "api", "worker", "shared",
)]
TEXT = {".js", ".mjs", ".jsx", ".ts", ".tsx", ".css", ".md", ".mdx", ".html", ".json", ".svg", ".xml"}
issues = []


def require(condition, message):
    if not condition:
        issues.append(str(message))


def check_urls(path, text):
    for match in re.finditer(r"https?://([a-z0-9.-]+)", text, re.I):
        host = match[1].lower().rstrip(".")
        require(host in HOSTS, f"{path}: review external host {host}")
        if host in ("github.com", "raw.githubusercontent.com"):
            tail = text[match.end():]
            require(re.match(r"/(?:jacklilyhello/dubias(?:\.git)?(?![\w.-])|\$\{REPOSITORY\})", tail),
                    f"{path}: GitHub URL outside {REPO}")


def check_text(path, text, source=False):
    match = RETIRED.search(text)
    require(not match, f"{path}: retired identity, ad or prompt ({match[0] if match else ''})")
    if source:
        check_urls(path, text)
        require(not AD_COPY.search(text), f"{path}: promotional copy needs review")


def check_sources():
    for root in SOURCES:
        for path in root.rglob("*") if root.is_dir() else [root]:
            if path.suffix in TEXT and path.is_file() and "web/public/data" not in path.as_posix():
                check_text(path, path.read_text(), source=True)
    for path in Path(".").glob("README*.md"):
        check_text(path, path.read_text(), source=True)
    for path in ("web/src/components/app-shell.tsx", "docs/app/components/site-header.tsx"):
        text = Path(path).read_text()
        require('className="fp-brand" href={OWNER_URL}' in text and "{BYLINE}" in text
                and "src={brandLogo}" in text, f"{path}: brand link or avatar changed")
    identity = Path("shared/site.ts").read_text()
    for token in (OWNER, "by Lily", "dubias.lily.lat", "jacklilyhello", "'dubias'"):
        require(token in identity, f"shared/site.ts: missing {token}")
    require(hashlib.sha256(Path("web/public/branding/logo.png").read_bytes()).hexdigest() == LOGO,
            "Check the replacement logo before changing its expected digest")
    require(not Path("web/telemetry.json").exists(), "Review the reintroduced tracking configuration")


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path, self.brand, self.repo = path, False, False

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag == "a":
            href = attr.get("href") or ""
            if "fp-brand" in attr.get("class", "").split():
                self.brand = href == OWNER
            if href == REPO:
                self.repo = True
            if href.startswith(("https:", "http:", "//")):
                url = urlsplit(href)
                require(url.hostname in HOSTS, f"{self.path}: unreviewed destination {url.hostname}")
                if url.hostname == "github.com":
                    require(href == REPO or href.startswith(REPO + "/"), f"{self.path}: foreign repository")
        if tag == "script" and attr.get("src"):
            require(not urlsplit(attr["src"]).netloc, f"{self.path}: third-party script")
        if tag == "meta" and attr.get("property") in ("og:url", "og:image"):
            require(attr.get("content", "").startswith(ORIGIN + "/"), f"{self.path}: unexpected preview URL")


def check_build():
    dist = Path("web/dist")
    for name in ("index.html", "_worker.js", "data/bundle.json", "docs/api/search", "docs/llms.txt",
                 "docs/llms-full.txt", "docs/index.html", "docs/en/index.html", "docs/og/detector.png"):
        require((dist / name).is_file(), f"Missing built file {name}")
    pages = 0
    for path in dist.rglob("*"):
        if not path.is_file() or path.suffix not in {".js", ".css", ".html", ".txt", ".md", ".data", ".json", ""}:
            continue
        text = path.read_text()
        check_text(path, text)
        if path.name == "content.md":
            require("Generated by `bun run --cwd docs openapi`" not in text and len(text.strip()) > 200,
                    f"{path}: incomplete Markdown export")
        if path.name == "index.html":
            page = Page(path)
            page.feed(text)
            if '<meta http-equiv="refresh"' in text:
                require('href="/docs/' in text and 'url=/docs/' in text, f"{path}: unsafe redirect")
            elif "docs" in path.parts:
                pages += 1
                require(page.brand and page.repo and "by Lily" in text, f"{path}: missing header links")
    require(pages >= 2, "Both documentation editions must be built")
    print(f"Checked {pages} rendered documentation pages and the public build.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", action="store_true", help="also check the production output")
    args = parser.parse_args()
    check_sources()
    if args.dist:
        check_build()
    if issues:
        raise SystemExit("\n".join(sorted(set(issues))))
    print("Site identity and link checks passed.")
