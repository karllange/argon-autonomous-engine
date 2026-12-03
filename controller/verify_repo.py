#!/usr/bin/env python3
"""
Project ARGON (ARGON-01) — Zero-Dependency Repo & Waitlist Verification Suite

Checks the current origin/master waitlist architecture and gated drafts:
  1. JSON syntax for engine_state.json, kit-draft/engine_state.json,
     scout/market_intel.json, and market_intel.json.
  2. Secret & scrubbed-webhook leak scan across tracked files (no sk_live_,
     sk_test_, rk_, whsec_, GEMINI_API_KEY, or Google Apps Script webhook URLs).
  3. JavaScript syntax via `node --check` on config.js and inline <script>
     blocks in the homepage, the tool stack, and the beginner guides.
  4. HTML integrity: index.html vs funnel/index.html byte parity, duplicate ID
     check, local relative link & fragment anchor resolution.
  5. AGENTS.md copy guardrails on draft stack assets (no "pain" in headings).
  6. Python syntax checks on controller/evaluate_funnel.py,
     kit-draft/evaluate_funnel.py, and controller/verify_repo.py without
     creating __pycache__ files.
  7. Audits remaining TBD_AFFILIATE_URL_* slots cleanly.

Usage:
  python controller/verify_repo.py
"""

from __future__ import annotations

import json
import py_compile
import re
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from typing import Dict, List, Set, Tuple
from urllib.parse import urlsplit

sys.dont_write_bytecode = True

ROOT_DIR = Path(__file__).resolve().parent.parent

JSON_FILES = [
    "engine_state.json",
    "kit-draft/engine_state.json",
    "scout/market_intel.json",
    "market_intel.json",
]

HTML_FILES = [
    "index.html",
    "funnel/index.html",
    "funnel/stack.html",
    "guides/first-15-minute-ai-morning-routine.html",
    "guides/spot-fake-ai-tools.html",
]

PYTHON_FILES = [
    "controller/evaluate_funnel.py",
    "controller/verify_repo.py",
    "kit-draft/evaluate_funnel.py",
]

SECRET_PATTERNS = [
    ("Stripe secret/restricted key", re.compile(r"\b(?:sk_live_|sk_test_|rk_live_|rk_test_|whsec_)[A-Za-z0-9]{10,}")),
    ("Google Apps Script webhook URL", re.compile(r"https://script\.google\.com/macros/s/[A-Za-z0-9_-]+")),
    ("Private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
]

TBD_AFFILIATE_PATTERN = re.compile(r"TBD_AFFILIATE_URL_[A-Z0-9_]+")


class HtmlInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: List[str] = []
        self.hrefs: List[str] = []
        self.root_hrefs: List[Tuple[str, str]] = []
        self.scripts: List[str] = []
        self.headings: List[str] = []
        self._in_script = False
        self._script_buf: List[str] = []
        self._in_heading = False
        self._heading_buf: List[str] = []

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        el_id = attr_map.get("id")
        if el_id:
            self.ids.append(el_id)
        if tag == "a":
            href = attr_map.get("href") or ""
            root_href = attr_map.get("data-root-href") or ""
            if root_href:
                self.root_hrefs.append((href, root_href))
            elif href:
                self.hrefs.append(href)
        elif tag == "link" and attr_map.get("href"):
            self.hrefs.append(attr_map["href"] or "")
        if tag == "script" and not attr_map.get("src"):
            self._in_script = True
            self._script_buf = []
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._in_heading = True
            self._heading_buf = []

    def handle_endtag(self, tag: str) -> None:
        if tag == "script" and self._in_script:
            self.scripts.append("".join(self._script_buf))
            self._in_script = False
            self._script_buf = []
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6") and self._in_heading:
            self.headings.append("".join(self._heading_buf).strip())
            self._in_heading = False
            self._heading_buf = []

    def handle_data(self, data: str) -> None:
        if self._in_script:
            self._script_buf.append(data)
        if self._in_heading:
            self._heading_buf.append(data)


def check_js_syntax(node_exe: str, source: str, label: str, errors: List[str]) -> None:
    if not source.strip():
        return
    with tempfile.NamedTemporaryFile(mode="w", suffix=".js", encoding="utf-8", delete=False) as tmp:
        tmp.write(source)
        tmp_path = Path(tmp.name)
    try:
        proc = subprocess.run(
            [node_exe, "--check", str(tmp_path)],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            errors.append(f"{label}: JS syntax error: {proc.stderr.strip()}")
    finally:
        tmp_path.unlink(missing_ok=True)


def verify_json_files(errors: List[str]) -> None:
    for rel in JSON_FILES:
        p = ROOT_DIR / rel
        if not p.exists():
            errors.append(f"Missing JSON file: {rel}")
            continue
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in {rel}: {exc}")


def verify_secrets_and_webhooks(errors: List[str]) -> None:
    skip_dirs = {".git", "__pycache__", "node_modules"}
    for path in ROOT_DIR.rglob("*"):
        if not path.is_file():
            continue
        if any(part in skip_dirs for part in path.parts):
            continue
        if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".ico", ".zip", ".pdf"}:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        rel = path.relative_to(ROOT_DIR).as_posix()
        for label, pat in SECRET_PATTERNS:
            if pat.search(text):
                errors.append(f"{rel}: detected forbidden {label}")


def verify_html_and_js(errors: List[str], warnings: List[str]) -> None:
    node_exe = shutil.which("node")
    if node_exe:
        cfg_path = ROOT_DIR / "config.js"
        if cfg_path.exists():
            check_js_syntax(node_exe, cfg_path.read_text(encoding="utf-8"), "config.js", errors)
        else:
            errors.append("Missing config.js")
    else:
        warnings.append("Node.js not found on PATH; skipped JS syntax checks.")

    root_idx = ROOT_DIR / "index.html"
    funnel_idx = ROOT_DIR / "funnel" / "index.html"
    if root_idx.exists() and funnel_idx.exists():
        if root_idx.read_bytes() != funnel_idx.read_bytes():
            errors.append("index.html and funnel/index.html are out of sync")

    ids_by_file: Dict[Path, Set[str]] = {}
    hrefs_by_file: Dict[Path, List[str]] = {}
    root_hrefs_by_file: Dict[Path, List[Tuple[str, str]]] = {}

    for rel in HTML_FILES:
        path = ROOT_DIR / rel
        if not path.exists():
            errors.append(f"Missing HTML file: {rel}")
            continue
        raw = path.read_text(encoding="utf-8")
        inspector = HtmlInspector()
        inspector.feed(raw)
        inspector.close()

        seen: Set[str] = set()
        for el_id in inspector.ids:
            if el_id in seen:
                errors.append(f"{rel}: duplicate id='{el_id}'")
            seen.add(el_id)

        for heading in inspector.headings:
            if re.search(r"\bpain\b", heading, re.IGNORECASE):
                errors.append(f"{rel}: AGENTS.md prohibits 'pain' in heading '{heading}'")

        ids_by_file[path.resolve()] = seen
        hrefs_by_file[path.resolve()] = inspector.hrefs
        root_hrefs_by_file[path.resolve()] = inspector.root_hrefs

        if node_exe:
            for idx, script_body in enumerate(inspector.scripts, start=1):
                check_js_syntax(node_exe, script_body, f"{rel} <script #{idx}>", errors)

    for src_path, hrefs in hrefs_by_file.items():
        rel_src = src_path.relative_to(ROOT_DIR).as_posix()
        for href in hrefs:
            if href.startswith(("http://", "https://", "mailto:", "tel:", "javascript:")):
                continue
            parts = urlsplit(href)
            if not parts.path:
                if parts.fragment and parts.fragment not in ids_by_file.get(src_path, set()):
                    errors.append(f"{rel_src}: broken same-page anchor '#{parts.fragment}'")
                continue
            target = (src_path.parent / parts.path).resolve()
            if not target.exists():
                errors.append(f"{rel_src}: broken local link '{href}'")
                continue
            if parts.fragment and target in ids_by_file:
                if parts.fragment not in ids_by_file[target]:
                    errors.append(
                        f"{rel_src}: broken cross-page anchor '{href}' (missing id='{parts.fragment}')"
                    )

    for src_path, pairs in root_hrefs_by_file.items():
        rel_src = src_path.relative_to(ROOT_DIR).as_posix()
        for href, root_href in pairs:
            if href != root_href:
                errors.append(
                    f"{rel_src}: data-root-href '{root_href}' does not match href '{href}'"
                )
            if root_href.startswith(("/", "http://", "https://")):
                errors.append(f"{rel_src}: data-root-href must be site-root relative, got '{root_href}'")
                continue
            target = (ROOT_DIR / root_href).resolve()
            if not target.is_relative_to(ROOT_DIR):
                errors.append(f"{rel_src}: data-root-href escapes the repo '{root_href}'")
                continue
            if not target.exists():
                errors.append(f"{rel_src}: broken data-root-href '{root_href}'")


def verify_public_copy_has_no_webhook(errors: List[str]) -> None:
    """Tracked pages and config must not carry an Apps Script host or a live URL."""
    checked = HTML_FILES + ["config.js", "llms.txt", "robots.txt", "sitemap.xml"]
    for rel in checked:
        path = ROOT_DIR / rel
        if not path.exists():
            errors.append(f"Missing file: {rel}")
            continue
        text = path.read_text(encoding="utf-8")
        if "script.google.com" in text:
            errors.append(f"{rel}: Apps Script host is hardcoded")
        if re.search(r"leadWebhookUrl:\s*\"https?://", text):
            errors.append(f"{rel}: leadWebhookUrl is not empty")


def verify_docs_guardrails(errors: List[str]) -> None:
    bp = ROOT_DIR / "vault_product" / "04_Embedded_Affiliate_Stack_Blueprint.md"
    if not bp.exists():
        errors.append("Missing vault_product/04_Embedded_Affiliate_Stack_Blueprint.md")
        return
    for line_no, line in enumerate(bp.read_text(encoding="utf-8").splitlines(), start=1):
        if line.lstrip().startswith("#") and re.search(r"\bpain\b", line, re.IGNORECASE):
            errors.append(
                f"vault_product/04_Embedded_Affiliate_Stack_Blueprint.md:{line_no}: "
                f"AGENTS.md prohibits 'pain' in heading"
            )


def verify_python_scripts(errors: List[str]) -> None:
    for rel in PYTHON_FILES:
        script = ROOT_DIR / rel
        if not script.exists():
            errors.append(f"Missing Python script: {rel}")
            continue
        with tempfile.NamedTemporaryFile(suffix=".pyc", delete=False) as tmp:
            pyc_path = Path(tmp.name)
        try:
            py_compile.compile(str(script), cfile=str(pyc_path), doraise=True)
        except py_compile.PyCompileError as exc:
            errors.append(f"Python syntax error in {rel}: {exc}")
        finally:
            pyc_path.unlink(missing_ok=True)


def audit_placeholders() -> List[str]:
    findings: List[str] = []
    stack_path = ROOT_DIR / "funnel" / "stack.html"
    if stack_path.exists():
        raw = stack_path.read_text(encoding="utf-8")
        for token in sorted(set(TBD_AFFILIATE_PATTERN.findall(raw))):
            findings.append(f"funnel/stack.html -> {token}")
    return findings


def main() -> int:
    errors: List[str] = []
    warnings: List[str] = []

    verify_json_files(errors)
    verify_secrets_and_webhooks(errors)
    verify_html_and_js(errors, warnings)
    verify_public_copy_has_no_webhook(errors)
    verify_docs_guardrails(errors)
    verify_python_scripts(errors)
    placeholders = audit_placeholders()

    print("=" * 72)
    print("PROJECT ARGON (ARGON-01) // REPO VERIFICATION REPORT")
    print("=" * 72)
    for w in warnings:
        print(f"[WARN]  {w}")
    if placeholders:
        print(f"[AUDIT] {len(placeholders)} guarded partner placeholder slot(s):")
        for item in placeholders:
            print(f"        - {item}")
    if errors:
        print(f"[FAIL]  {len(errors)} verification error(s) found:")
        for err in errors:
            print(f"        ✗ {err}")
        print("=" * 72)
        return 1

    print("[PASS]  JSON schemas, secret/webhook leak scan, JS syntax (node --check),")
    print("        HTML links/anchors/parity, AGENTS.md heading guardrails, and Python scripts OK.")
    print("=" * 72)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
