"""Writing the screenplay into a .docx based on a template.

The template's formatting is kept: styles (Scéna, Zoznam postáv, Info, Akcia,
POSTAVA, Dialóg, prestrih, Koniec – the built-in template's style names),
headers, footers, the title page and the table of contents field (TOC).
Only the content is replaced:
  * title page fields (content controls tagged N, S, D, V.V) and the episode title,
  * the entries of the table of contents (list of scenes),
  * the summary,
  * all scenes between the summary and the END paragraph.
For screenplays in other languages than Slovak, the labels of the built-in
template (title page, headings, END) are translated.
"""
from __future__ import annotations

import copy
from pathlib import Path

import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

from . import i18n
from .i18n import AppError

W_P = qn("w:p")


def _style_id(p) -> str:
    el = p.find(qn("w:pPr") + "/" + qn("w:pStyle"))
    return el.get(qn("w:val")) if el is not None else ""


def _text(el) -> str:
    return "".join(t.text or "" for t in el.iter(qn("w:t")))


def _run(text: str, page_break: bool = False):
    r = OxmlElement("w:r")
    if page_break:
        br = OxmlElement("w:br")
        br.set(qn("w:type"), "page")
        r.append(br)
        return r
    t = OxmlElement("w:t")
    t.set(qn("xml:space"), "preserve")
    t.text = text
    r.append(t)
    return r


def _para(style_id: str | None, text: str = "", page_break_after: bool = False):
    p = OxmlElement("w:p")
    if style_id:
        ppr = OxmlElement("w:pPr")
        ps = OxmlElement("w:pStyle")
        ps.set(qn("w:val"), style_id)
        ppr.append(ps)
        p.append(ppr)
    if text:
        p.append(_run(text))
    if page_break_after:
        p.append(_run("", page_break=True))
    return p


def _set_sdt(body, tag: str, value: str) -> None:
    for sdt in body.iter(qn("w:sdt")):
        t = sdt.find(qn("w:sdtPr") + "/" + qn("w:tag"))
        if t is not None and t.get(qn("w:val")) == tag:
            content = sdt.find(qn("w:sdtContent"))
            ts = list(content.iter(qn("w:t")))
            if ts:
                ts[0].text = value
                for extra in ts[1:]:
                    extra.text = ""
            return


def _replace_runs(p, text: str) -> None:
    for r in p.findall(qn("w:r")):
        p.remove(r)
    for pe in p.findall(qn("w:proofErr")):
        p.remove(pe)
    p.append(_run(text))


def _set_text(el, text: str) -> None:
    """Put `text` into the first text node of `el` (keeps its formatting) and clear the others."""
    ts = list(el.iter(qn("w:t")))
    if not ts:
        el.append(_run(text))
        return
    ts[0].text = text
    ts[0].set(qn("xml:space"), "preserve")
    for extra in ts[1:]:
        extra.text = ""


def _sdt_tag(sdt) -> str:
    t = sdt.find(qn("w:sdtPr") + "/" + qn("w:tag"))
    return t.get(qn("w:val")) if t is not None else ""


def _localize(body, lang: str) -> None:
    """Translate the Slovak labels of the built-in template."""
    if lang == "sk":
        return
    for p in body.iter(W_P):
        sdts = [c for c in p if c.tag == qn("w:sdt") and _sdt_tag(c) in ("S", "D")]
        if sdts:  # "1. séria" / "1. diel": number in a content control + text after it
            sdt = sdts[0]
            n = _text(sdt).strip()
            fmt = (i18n.SEASON if _sdt_tag(sdt) == "S" else i18n.EPISODE)[lang]
            _set_text(sdt, fmt.format(n=n))
            for r in p.findall(qn("w:r")):
                for t in r.iter(qn("w:t")):
                    t.text = ""
            continue
        text = _text(p).strip()
        if text in i18n.TEMPLATE_LABELS:
            _set_text(p, i18n.TEMPLATE_LABELS[text][lang])


def write(episode: dict, template: str | Path, out: str | Path, lang: str = "sk") -> Path:
    lang = i18n.norm(lang)
    doc = docx.Document(str(template))
    styles = {s.name: s.style_id for s in doc.styles}

    def sid(name: str, fallback: str) -> str:
        return styles.get(name, fallback)

    S = {
        "scena": sid("Scéna", "Scna"),
        "postavy": sid("Zoznam postáv", "Zoznampostv"),
        "info": sid("Info", "Info"),
        "akcia": sid("Akcia", "Akcia"),
        "postava": sid("POSTAVA", "POSTAVA"),
        "dialog": sid("Dialóg", "Dialg"),
        "prestrih": sid("prestrih", "prestrih"),
        "toc1": sid("toc 1", "Obsah1"),
        "toc2": sid("toc 2", "Obsah2"),
        "toc3": sid("toc 3", "Obsah3"),
    }
    body = doc.element.body
    kids = list(body)

    # ---- title page -----------------------------------------------------
    for tag, key in (("N", "series"), ("S", "season"), ("D", "episode"), ("V.V", "version")):
        if episode.get(key) not in (None, ""):
            _set_sdt(body, tag, str(episode[key]))
    if episode.get("title"):
        for i, el in enumerate(kids):
            tags = [t.get(qn("w:val")) for t in el.iter(qn("w:tag"))]
            if "D" in tags and i + 1 < len(kids) and kids[i + 1].tag == W_P:
                _replace_runs(kids[i + 1], i18n.QUOTES[lang].format(t=episode["title"]))
                break

    scenes = episode.get("scenes", [])

    # ---- table of contents (TOC field) ----------------------------------
    toc_start = next((el for el in kids if el.tag == W_P and any(
        "TOC" in (it.text or "") for it in el.iter(qn("w:instrText")))), None)
    if toc_start is None:
        raise AppError("template_no_toc")
    idx = kids.index(toc_start)
    toc_end = None
    for el in kids[idx:]:
        if any(fc.get(qn("w:fldCharType")) == "end" for fc in el.iter(qn("w:fldChar"))):
            toc_end = el
            break
    if toc_end is None:
        raise AppError("template_toc_open")
    # remove the old entries between the start and the end of the field
    for el in kids[idx + 1:kids.index(toc_end)]:
        body.remove(el)
    # in the first paragraph keep only the field runs (begin, instrText, separate)
    sep_seen = False
    for r in list(toc_start.findall(qn("w:r"))):
        if sep_seen:
            toc_start.remove(r)
        elif any(fc.get(qn("w:fldCharType")) == "separate" for fc in r.iter(qn("w:fldChar"))):
            sep_seen = True
    entries = []
    for sc in scenes:
        entries += [(S["toc1"], sc["heading"]), (S["toc2"], sc.get("characters_line", "")),
                    (S["toc3"], sc.get("info", ""))]
    if entries:
        toc_start.append(_run(entries[0][1]))
        anchor = toc_start
        for style, text in entries[1:]:
            p = _para(style, text)
            anchor.addnext(p)
            anchor = p

    # ---- summary + scenes -----------------------------------------------
    kids = list(body)
    after_toc = kids[kids.index(toc_end) + 1:]
    heading = next((el for el in after_toc if el.tag == W_P
                    and any(w in _text(el).upper() for w in i18n.SUMMARY_WORDS)), None)
    koniec = next((el for el in reversed(kids) if el.tag == W_P
                   and _text(el).strip().upper() in i18n.END_WORDS), None)
    if heading is None or koniec is None:
        raise AppError("template_no_summary")
    for el in kids[kids.index(heading) + 1:kids.index(koniec)]:
        if el.tag == W_P or el.tag in (qn("w:tbl"), qn("w:sdt")):
            body.remove(el)
        elif el.tag in (qn("w:bookmarkStart"), qn("w:bookmarkEnd"), qn("w:permStart"), qn("w:permEnd")):
            body.remove(el)

    new: list = []
    summary = [s for s in episode.get("summary", []) if s.strip()] or [""]
    for i, s in enumerate(summary):
        new.append(_para(S["akcia"], s, page_break_after=(i == len(summary) - 1)))

    for n, sc in enumerate(scenes):
        if n > 0:
            new.append(_para(None, "", page_break_after=True))
        new.append(_para(S["scena"], sc["heading"]))
        new.append(_para(S["postavy"], sc.get("characters_line", "")))
        new.append(_para(S["info"], sc.get("info", "")))
        for b in sc.get("blocks", []):
            kind = b.get("type")
            text = (b.get("text") or "").strip()
            if kind == "dialogue":
                who = " ".join(x for x in (b.get("character", ""), b.get("extension", "")) if x).strip()
                new.append(_para(S["postava"], who))
                new.append(_para(S["dialog"], text))
            elif kind == "transition":
                new.append(_para(S["prestrih"], text))
            elif text:
                new.append(_para(S["akcia"], text))
    anchor = heading
    for p in new:
        anchor.addnext(p)
        anchor = p

    _localize(body, lang)
    out = Path(out)
    doc.core_properties.title = f"{episode.get('series', '')} {episode.get('episode', '')} {episode.get('title', '')}".strip()
    if episode.get("comment"):
        doc.core_properties.comments = episode["comment"]
    doc.save(str(out))
    return out
