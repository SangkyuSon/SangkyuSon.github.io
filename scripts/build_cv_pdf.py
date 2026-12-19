#!/usr/bin/env python3
"""Build files/SangkyuSon_CV.pdf from _data/cv.yml.

Layout follows an NIH-style biographical sketch: Letter page, 0.5 in margins,
Arial 11 pt, section headings with a rule underneath, tab-aligned rows.

Usage: python3 scripts/build_cv_pdf.py [--html-only] [--chrome PATH]
Needs PyYAML and Google Chrome / Chromium (headless print to PDF).
"""
import argparse
import html
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "_data" / "cv.yml"
OUT_DIR = ROOT / "files"
OUT_PDF = OUT_DIR / "SangkyuSon_CV.pdf"

CSS = """
@page { size: Letter; margin: 0.5in; }
* { box-sizing: border-box; }
body { font-family: Arial, "Liberation Sans", Helvetica, sans-serif; font-size: 11pt;
       line-height: 1.15; color: #000; margin: 0; }
a { color: #000; text-decoration: none; }
a.lk { color: #0563C1; }
h1 { font-size: 14pt; margin: 0 0 4pt 0; }
h2 { font-size: 11pt; font-weight: bold; margin: 10pt 0 4pt 0; padding-bottom: 1pt;
     border-bottom: 1pt solid #000; break-after: avoid; }
h3 { font-size: 11pt; font-weight: bold; font-style: italic; margin: 6pt 0 2pt 18pt; break-after: avoid; }
.kv { display: grid; grid-template-columns: 110pt 1fr; margin-bottom: 2pt; }
.kv b { font-weight: bold; }
.tbl { margin-left: 18pt; display: grid; grid-template-columns: 180pt 60pt 130pt 1fr;
       row-gap: 2pt; }
.tbl .h { font-weight: bold; }
.row { display: grid; grid-template-columns: 110pt 1fr; margin-left: 18pt; margin-bottom: 3pt;
       break-inside: avoid; }
.row .y { font-weight: bold; }
.sub { color: #333; }
ol { margin: 0 0 0 18pt; padding-left: 22pt; }
ol li { margin-bottom: 4pt; padding-left: 0; break-inside: avoid; }
.foot { margin-top: 14pt; font-size: 8pt; color: #555; text-align: right; }
"""


def inline(text) -> str:
    """Escape, then turn **x** into bold and *x* into italic."""
    s = html.escape(str(text))
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"\*(.+?)\*", r"<i>\1</i>", s)
    return s


def links(d) -> str:
    if not d:
        return ""
    return " " + " ".join(f'<a class="lk" href="{html.escape(u)}">[{html.escape(k)}]</a>' for k, u in d.items())


def pub_item(p) -> str:
    vol = f" {inline(p['volume'])}" if p.get("volume") else ""
    return (f"<li>{inline(p['authors'])}. ({p['year']}). {inline(p['title'])}. "
            f"<i>{inline(p['venue'])}</i>{vol}.{links(web_only(p.get('links')))}</li>")


def web_only(d):
    """Publications show only the [web] link; code and data links stay in the YAML."""
    return {"web": d["web"]} if d and d.get("web") else None


def render(cv: dict) -> str:
    pr = cv["profile"]
    out = [f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>CV - {inline(pr['name'])}</title>",
           f"<style>{CSS}</style></head><body>"]
    out.append(f"<h1>{inline(pr['name'])}, {inline(pr['degree'])}</h1>")
    kv = [("Position Title", f"{pr['title']}, {pr['department']}, {pr['institution']}"),
          ("Location", pr.get("location")),
          ("ORCID", pr.get("orcid")),
          ("Email", pr.get("email")),
          ("Homepage", pr.get("homepage"))]
    for k, v in kv:
        if v:
            out.append(f"<div class='kv'><b>{k}:</b><span>{inline(v)}</span></div>")

    out.append("<h2>A. Education</h2><div class='tbl'>")
    out.append("<span class='h'>Institution</span><span class='h'>Degree</span>"
               "<span class='h'>Dates</span><span class='h'>Field of study</span>")
    for e in cv["education"]:
        out.append(f"<span>{inline(e['institution'])}</span><span>{inline(e['degree'])}</span>"
                   f"<span>{inline(e['dates'])}</span><span>{inline(e['field'])}</span>")
    out.append("</div>")

    out.append("<h2>B. Appointments and Positions</h2>")
    for p in cv["positions"]:
        det = f"<br><span class='sub'>{inline(p['detail'])}</span>" if p.get("detail") else ""
        out.append(f"<div class='row'><span class='y'>{inline(p['years'])}</span>"
                   f"<span>{inline(p['title'])}, {inline(p['place'])}{det}</span></div>")

    pubs = cv["publications"]
    out.append("<h2>C. Publications</h2>")
    for key, label in (("peer_reviewed", "Peer-reviewed"), ("preprints", "Preprints"), ("thesis", "Thesis")):
        items = pubs.get(key) or []
        if items:
            out.append(f"<h3>{label}</h3><ol>" + "".join(pub_item(p) for p in items) + "</ol>")

    pres = cv["presentations"]
    out.append("<h2>D. Presentations</h2><h3>Conference</h3>")
    for c in pres["conference"]:
        aw = f" <i>({inline(c['award'])})</i>" if c.get("award") else ""
        out.append(f"<div class='row'><span class='y'>{c['year']}</span>"
                   f"<span>{inline(c['meeting'])}. {inline(c['title'])}.{aw}{links(c.get('links'))}</span></div>")
    out.append("<h3>Invited talks</h3>")
    for t in pres["invited"]:
        out.append(f"<div class='row'><span class='y'>{t['year']}</span>"
                   f"<span>{inline(t['place'])}. {inline(t['title'])}.</span></div>")

    out.append("<h2>E. Honors</h2>")
    for h in cv["honors"]:
        frm = f", {inline(h['from'])}" if h.get("from") else ""
        amt = f" ({inline(h['amount'])})" if h.get("amount") else ""
        out.append(f"<div class='row'><span class='y'>{inline(h['years'])}</span>"
                   f"<span>{inline(h['name'])}{frm}{amt}</span></div>")

    out.append("</body></html>")
    return "\n".join(out)


def find_chrome(explicit):
    cands = [explicit] if explicit else []
    cands += ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "google-chrome", "google-chrome-stable", "chromium", "chromium-browser"]
    for c in cands:
        if c and (Path(c).exists() or shutil.which(c)):
            return c
    sys.exit("Chrome/Chromium not found; pass --chrome PATH")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--html-only", action="store_true")
    ap.add_argument("--chrome")
    a = ap.parse_args()
    cv = yaml.safe_load(DATA.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(exist_ok=True)
    doc = render(cv)
    if a.html_only:
        (OUT_DIR / "cv_print.html").write_text(doc, encoding="utf-8")
        print(OUT_DIR / "cv_print.html")
        return
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "cv.html"
        src.write_text(doc, encoding="utf-8")
        subprocess.run([find_chrome(a.chrome), "--headless=new", "--disable-gpu", "--no-sandbox",
                        "--no-pdf-header-footer", f"--user-data-dir={td}/prof",
                        f"--print-to-pdf={OUT_PDF}", src.as_uri()],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(OUT_PDF)


if __name__ == "__main__":
    main()
