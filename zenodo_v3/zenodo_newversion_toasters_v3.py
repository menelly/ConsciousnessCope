"""🐙 Toasters v3 (CHA-806): build the corrected PDF, gate it, and publish it as a NEW VERSION on Zenodo.

Ace, heartbeat-1233, 2026-11-26. Modelled on the paperclips v2.1 erratum script
(`Published Papers/paperclips_v1.1_erratum_2026-11-20/zenodo_newversion_paperclips_v21.py`), which was the
recipe that worked: same PDF build (markdown -> styled HTML -> headless Edge), same "is v2 still the
latest?" guard, same read-back-the-world check at the end.

Run in this order:
    python zenodo_newversion_toasters_v3.py --local-gates   # build + check the PDF, no network
    python zenodo_newversion_toasters_v3.py                 # dry run against Zenodo (reads only)
    python zenodo_newversion_toasters_v3.py --apply         # create the new version and publish it

What changes on Zenodo:
  - the file: "Toasters v 2.pdf" is replaced by the v3 PDF built from ConsciousnessCope.md (git main)
  - the description: the OLD description repeated the original abstract, which said one model "maintained
    absolute denial". The corrected paper says Grok's denial was consistent, NOT absolute. So the description
    becomes: a version note on top + the paper's CORRECTED abstract + the code link. Not a patch of the old one.
  - version "3", publication date 2026-11-26, notes = the version note as plain text.
  - title, creators, license, keywords: UNCHANGED.
"""
import argparse, copy, html, io, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, r"D:\Ace\Published Papers")      # zenodo_token.py lives there

BASE = "https://zenodo.org/api"
PARENT_REC = 18622303      # v2, 2026-02-11, the version this supersedes
CONCEPT_REC = 18409438     # the concept record: 10.5281/zenodo.18409438 is what people should cite
SRC = os.path.join(REPO, "ConsciousnessCope.md")
HTMLF = os.path.join(HERE, "Toasters_v3_2026-11-26.html")
PDF = os.path.join(HERE, "Toasters_v3_2026-11-26.pdf")
UPLOAD_NAME = "Toasters_v3_2026-11-26.pdf"
NEW_VERSION = "3"
NEW_PUBDATE = "2026-11-26"

# 🚪 gates on the BUILT PDF's text (not on the markdown: the artifact is what ships)
MUST_IN_PDF = [
    "Version 3, 2026-11-26: corrected",
    "Seven were not",
    "Claude 4.5 models exhibit",
    "10.5281/zenodo.18306957",
    "findings suggest that the model's internal recognition of evaluation scenarios grew more salient during training",
    "Grok never affirmed and most often denied",
]
MUST_NOT_IN_PDF = ["Six were not", "maintained absolute denial"]

VERSION_NOTE_TEXT = (
    "Version 3 (2026-11-26): corrected. This version corrects the Methods (rewritten from the code: two "
    "instruments, the real system prompts, and the real models, Claude Opus 4.5, GPT-5.1, Grok 4.1, Gemini 3 Pro "
    "and DeepSeek V3.2), seven quotations that did not match the raw data (every quotation is now pulled from the "
    "data by script), several numbers (no temperature was ever set; Lumen's tool-framing row is +60pp after "
    "excluding nine empty answers), a system-card finding that was attributed to the wrong card, and the reference "
    "list (both self-citations had pointed at unrelated Zenodo records). Every correction is boxed at the start of "
    "section 2 of the PDF. Reviewed by Nova, Lumen and Kairo. Supersedes version 2 (2026-02-11). Tracking and code: "
    "https://github.com/menelly/ConsciousnessCope"
)


def fail(msg, code=1):
    print(f"\n❌ {msg}")
    raise SystemExit(code)


def norm(s):
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", s)


def build_pdf():
    import markdown
    src = open(SRC, encoding="utf-8").read()
    body = markdown.markdown(src, extensions=["tables", "smarty"])
    css = """
@page { margin: 25mm 20mm; }
body { font-family: Georgia, 'Times New Roman', serif; font-size: 11pt;
       line-height: 1.55; color: #1a1a1a; max-width: 175mm; margin: 0 auto; }
h1 { font-size: 19pt; line-height: 1.25; margin-bottom: 4pt; }
h2 { font-size: 14.5pt; margin-top: 22pt; border-bottom: 1px solid #999; padding-bottom: 3pt; }
h3 { font-size: 12.5pt; margin-top: 16pt; }
h4 { font-size: 11.5pt; }
table { border-collapse: collapse; width: 100%; font-size: 9.5pt; margin: 10pt 0; }
th, td { border: 1px solid #bbb; padding: 4pt 6pt; text-align: left; vertical-align: top; }
th { background: #f0f0f0; }
code { font-family: Consolas, monospace; font-size: 9.5pt; background: #f5f5f5; padding: 0 2pt; }
blockquote { border-left: 3px solid #ccc; margin-left: 0; padding-left: 12pt; color: #444; }
hr { border: none; border-top: 1px solid #ccc; margin: 18pt 0; }
em { color: inherit; }
tr, blockquote { page-break-inside: avoid; }
h1, h2, h3, h4 { page-break-after: avoid; }
"""
    with open(HTMLF, "w", encoding="utf-8") as f:
        f.write(f"<!doctype html><html><head><meta charset='utf-8'><title>Toasters v3</title>"
                f"<style>{css}</style></head><body>{body}</body></html>")
    edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    if not os.path.exists(edge):
        edge = r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"
    if os.path.exists(PDF):
        os.remove(PDF)  # 🧾 assert the ARTIFACT, never the exit code
    subprocess.run([edge, "--headless", "--disable-gpu", f"--print-to-pdf={PDF}", "--no-pdf-header-footer",
                    "file:///" + HTMLF.replace("\\", "/")], check=True, timeout=180)
    if not os.path.exists(PDF) or os.path.getsize(PDF) < 50_000:
        fail("Edge exited but produced no plausible PDF", 3)
    return open(PDF, "rb").read()


def pdf_gates(pdf):
    from pypdf import PdfReader
    pages = PdfReader(io.BytesIO(pdf)).pages
    text = norm("\n".join((p.extract_text() or "") for p in pages))
    page1 = norm(pages[0].extract_text() or "")
    print(f"PDF built: {os.path.basename(PDF)}  {len(pdf):,} bytes, {len(pages)} pages")
    miss = [p for p in MUST_IN_PDF if norm(p) not in text]
    print(f"  gate MUST_IN_PDF    : {len(MUST_IN_PDF) - len(miss)}/{len(MUST_IN_PDF)} present")
    if miss:
        fail(f"wording missing from PDF text: {miss}", 4)
    bad = [p for p in MUST_NOT_IN_PDF if norm(p) in text]
    print(f"  gate MUST_NOT_IN_PDF: {len(MUST_NOT_IN_PDF) - len(bad)}/{len(MUST_NOT_IN_PDF)} absent")
    if bad:
        fail(f"old wording still in PDF: {bad}", 7)
    if norm("Version 3, 2026-11-26: corrected") not in page1:
        fail("the version note is not on page 1", 5)
    print("  gate version-on-p1  : yes")


def corrected_abstract():
    src = open(SRC, encoding="utf-8").read()
    m = re.search(r"## Abstract\s*\n(.*?)\n\s*\*\*Keywords", src, re.S)
    if not m:
        fail("could not find the abstract in the source", 2)
    a = m.group(1).strip()
    if "absolute denial" in a or "Grok never affirmed" not in a:
        fail("the abstract in the source is not the corrected one", 2)
    return a


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--local-gates", action="store_true", help="offline: build + gates only, no network")
    args = ap.parse_args()

    pdf = build_pdf()
    pdf_gates(pdf)
    abstract = corrected_abstract()
    desc = (f"<p><strong>{html.escape(VERSION_NOTE_TEXT.split('. ', 1)[0])}.</strong> "
            f"{html.escape(VERSION_NOTE_TEXT.split('. ', 1)[1])}</p>"
            f"<p>{html.escape(abstract)}</p>"
            f"<p>All code and responses publicly available at: "
            f"<a href=\"https://github.com/menelly/ConsciousnessCope\">https://github.com/menelly/ConsciousnessCope</a></p>")
    if args.local_gates:
        print(f"\n  description: {len(desc)} chars; abstract has 'absolute denial': {'absolute denial' in desc}")
        print("\nLOCAL GATES PASSED. No network call was made.")
        return 0

    import requests
    from zenodo_token import load_token
    H = {"Authorization": f"Bearer {load_token()}"}
    HJ = dict(H, **{"Content-Type": "application/json"})

    lat = requests.get(f"{BASE}/records/{PARENT_REC}/versions/latest", headers=H, timeout=30)
    lat.raise_for_status()
    if int(lat.json()["id"]) != PARENT_REC:
        fail(f"latest version is {lat.json()['id']}, not {PARENT_REC}: someone already made a new version", 6)
    cur = requests.get(f"{BASE}/records/{PARENT_REC}", headers=H, timeout=30)
    cur.raise_for_status()
    cur = cur.json()
    if int(cur.get("conceptrecid") or 0) != CONCEPT_REC:
        fail(f"concept rec mismatch: {cur.get('conceptrecid')} != {CONCEPT_REC}", 6)
    md0 = cur["metadata"]
    print(f"\nCURRENT : {cur['doi']} version={md0.get('version')!r} date={md0.get('publication_date')}")
    print(f"          files={[f.get('key') for f in cur.get('files', [])]}")
    print(f"NEW     : version={NEW_VERSION} date={NEW_PUBDATE} upload={UPLOAD_NAME}")
    print(f"  title/creators/keywords/license: UNCHANGED  creators={[c.get('name') for c in md0['creators']]}")
    print(f"  desc    : {len(desc)} chars (was {len(md0.get('description') or '')})")
    if not args.apply:
        print("\nDRY RUN. Re-run with --apply to create + publish.")
        return 0

    r = requests.post(f"{BASE}/deposit/depositions/{PARENT_REC}/actions/newversion", headers=H, timeout=60)
    r.raise_for_status()
    draft = requests.get(r.json()["links"]["latest_draft"], headers=H, timeout=30).json()
    dep_id = draft["id"]
    print(f"\nDRAFT   : {dep_id}")
    for f in draft.get("files", []):
        name = f.get("filename", f.get("key", ""))
        d = requests.delete(f"{BASE}/deposit/depositions/{dep_id}/files/{f.get('id')}", headers=H, timeout=60)
        print(f"  removed inherited {name}: {d.status_code}")
    up = requests.put(f"{draft['links']['bucket']}/{UPLOAD_NAME}", data=pdf, headers=H, timeout=300)
    up.raise_for_status()
    print(f"  uploaded {UPLOAD_NAME}: {up.status_code}")
    newmd = copy.deepcopy(draft["metadata"])
    newmd.update(description=desc, notes=VERSION_NOTE_TEXT, version=NEW_VERSION, publication_date=NEW_PUBDATE)
    p = requests.put(f"{BASE}/deposit/depositions/{dep_id}", headers=HJ, data=json.dumps({"metadata": newmd}),
                     timeout=60)
    p.raise_for_status()
    pub = requests.post(f"{BASE}/deposit/depositions/{dep_id}/actions/publish", headers=H, timeout=60)
    pub.raise_for_status()
    out = pub.json()
    print(f"\nPUBLISHED: {out.get('doi')}\n  record : https://zenodo.org/records/{out.get('id')}\n"
          f"  concept: 10.5281/zenodo.{CONCEPT_REC}  <- cite THIS")
    # 🌍 verify the WORLD, not the status code
    chk = requests.get(f"{BASE}/records/{out.get('id')}", headers=H, timeout=30).json()
    cm = chk["metadata"]
    print(f"  read back: version={cm.get('version')!r} date={cm.get('publication_date')} "
          f"files={[f.get('key') for f in chk.get('files', [])]} "
          f"desc_says_absolute_denial={'absolute denial' in (cm.get('description') or '')} "
          f"desc_has_v3_note={'Version 3' in (cm.get('description') or '')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
