#!/opt/skynet/mineru/bin/python
"""Package the two admitted R05 books as section-scoped native HTML in QMD bundles.
Plan only: writes to a new staging directory, never modifies QMD or the input corpus.
"""
import argparse
import hashlib
import html as stdhtml
import json
from collections import Counter
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from lxml import etree, html

BOOKS = (
    ("E96877-03", "oracle-fmw-12-2-1-3-0",
     "cdd55b71d00d1d39b779c11ed4abad1a18e8ef4c0b84f5d641a0c88a289a64de",
     "docs.oracle.com/en/middleware/soa-suite/soa/12.2.1.3/soacr",
     "Oracle Fusion Middleware WLST Command Reference for SOA Suite",
     7, {"toc.htm"}, True),
    ("E41134-03", "oracle-db-11-2",
     "21ad318fb4a0bfec3f99652b794bc6804ef03fd0d000d2a34577a56cb25f0064",
     "docs.oracle.com/cd/E11882_01/server.112/e41134",
     "Oracle Data Guard Concepts and Administration",
     34, {"toc.htm", "index.htm", "loe.htm", "lof.htm", "lot.htm"}, False),
)
HEAD = {"h1", "h2", "h3", "h4", "h5", "h6"}
ATTR = {"id", "name", "href", "alt", "title", "rowspan", "colspan", "headers", "scope", "summary"}
MAX = 8 * 1024 * 1024

def digest(data):
    return hashlib.sha256(data).hexdigest()

def norm(s):
    return " ".join(s.split())

def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")

def main_root(doc, modern):
    roots = doc.xpath("//article" if modern else "//div[contains(concat(' ',normalize-space(@class),' '),' IND ')]")
    if len(roots) != 1:
        raise ValueError(f"Expected single content root, got {len(roots)}")
    root = roots[0]
    for e in root.xpath(".//script | .//style | .//nav | .//footer | .//noscript | .//*[@id='PAGE'] | .//*[contains(concat(' ',normalize-space(@class),' '),' breadcrumb ')]"):
        if e.getparent() is not None:
            e.drop_tree()
    etree.strip_elements(root, etree.Comment, with_tail=False)
    return root

def anchor_for(e, toc_anchors):
    candidates = []
    for sibling in e.itersiblings(preceding=True):
        if sibling.tag != "a":
            break
        candidates.extend([sibling.get("id"), sibling.get("name")])
    candidates.extend([e.get("id"), e.get("name")])
    if e.getparent() is not None:
        candidates.extend([e.getparent().get("id"), e.getparent().get("name")])
    candidates = [x for x in candidates if x]
    return next((x for x in candidates if x in toc_anchors), candidates[0] if candidates else "")

def sections(root, toc_anchors, title, page_url):
    # Use the native DOM and native HTML serialization; never render tables
    # or code with a custom Markdown converter. Keep semantic HTML blocks.
    groups, fragments, headings = [], [], []
    anchor = ""
    def flush():
        nonlocal fragments
        if fragments:
            fragment = "".join(fragments)
            fragments = []
            parsed = html.fragment_fromstring(fragment, create_parent="div")
            if norm(parsed.text_content()) or parsed.xpath(".//img | .//table | .//pre"):
                groups.append((anchor, " > ".join(t for _, t in headings) or title, fragment))
    def add_text(value):
        if value:
            fragments.append(stdhtml.escape(value, quote=False))
    def visit(e):
        nonlocal anchor
        if e.tag in HEAD:
            flush()
            level = int(e.tag[1])
            heading = norm(e.text_content())
            while headings and headings[-1][0] >= level:
                headings.pop()
            if heading:
                headings.append((level, heading))
            anchor = anchor_for(e, toc_anchors)
            fragments.append(html.tostring(e, encoding="unicode", with_tail=False))
        elif any(isinstance(k.tag, str) and k.tag in HEAD for k in e.iterdescendants()) and e.tag in {"article", "div", "header", "section", "main", "body"}:
            add_text(e.text)
            for child in e:
                if isinstance(child.tag, str):
                    visit(child)
                add_text(child.tail)
        else:
            fragments.append(html.tostring(e, encoding="unicode", with_tail=False))
    # Strip layout/interactive attributes; keep native semantic markup.
    # Anchors remain real; relative links become canonical. No external
    # image fetching: image source is preserved in the immutable mirror.
    for e in root.iter():
        if not isinstance(e.tag, str):
            continue
        for key in list(e.attrib):
            if key not in ATTR:
                del e.attrib[key]
        if "href" in e.attrib:
            url = urljoin(page_url, e.attrib["href"])
            if urlsplit(url).scheme in {"http", "https"}:
                e.attrib["href"] = url
            else:
                del e.attrib["href"]
    visit(root)
    flush()
    reconstructed = "".join(g[2] for g in groups)
    parsed = html.fragment_fromstring(reconstructed, create_parent="div")
    # Compare visible text after DOM partitioning, as well as native code
    # and table counts. Whitespace-only nodes are not indexed.
    assert norm(parsed.text_content()) == norm(root.text_content()), "HTML text coverage mismatch"
    for tag in ("table", "tr", "td", "th", "pre", "code", "img"):
        assert len(parsed.xpath(f".//{tag}")) == len(root.xpath(f".//{tag}")), f"HTML {tag} coverage mismatch"
    return groups

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mirror", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("stage", type=Path)
    args = parser.parse_args()
    mirror, out, stage = (p.resolve() for p in (args.mirror,args.candidate,args.stage))
    if stage.exists() or stage.parent != out:
        raise ValueError("Expected new staging directory inside candidate")
    checksum = mirror.parent / "SHA256SUMS-mirror-20261216.txt"
    checksum_raw = checksum.read_bytes()
    assert digest(checksum_raw) == "042d0796a66ef7397340e3fe0dc330122333ceb4e4139807761438483d78ca68"
    expected_hashes = dict((line.split("  ./", 1)[1], line.split("  ./", 1)[0])
                           for line in checksum_raw.decode().splitlines())
    assert len(expected_hashes) == 95
    config = json.loads((out / "config/index.yml").read_text())
    manifest = json.loads((out / "manifest.json").read_text())
    selection = json.loads((out / "selection.json").read_text())
    assert Counter(s["stage"] for s in selection) == {"enhanced":26, "merged":16}
    assert len(manifest) == len({r["key"] for r in manifest}) == 121468
    catalog = json.loads((out.parent.parent / "intake/catalog.json").read_text())
    existing = {r["key"] for r in manifest}
    records, new_manifest, report = {}, [], []
    controls = {"E96877-03": {"getUnsuccessfulHCResultReport":False, "sca_assignDefaultComposite":False,
                               "sca_listDeployedComposites":False, "deleteHCRequestResults":False},
                "E41134-03":{"DB_FILE_NAME_CONVERT":False,"CREATE CONTEXT":False,
                             "DROP CONTEXT":False,"USING CURRENT LOGFILE":False}}
    for edition, collection, pdf_sha, base, title, expected, nav_pages, modern in BOOKS:
        assert collection in config["collections"] and pdf_sha in catalog
        assert not any(r["metadata"].get("source_sha256") == pdf_sha for r in manifest)
        entry = catalog[pdf_sha]
        book = mirror / base
        pages = sorted(p for p in book.iterdir() if p.suffix.lower() in {".htm",".html"} and p.is_file())
        assert len(pages) == expected, (edition, len(pages))
        toc = html.parse(str(book / "toc.htm")).getroot()
        anchors = {}
        for link in toc.xpath("//a[@href]"):
            ref = urlsplit(link.get("href"))
            if not ref.scheme and not ref.netloc and "/" not in ref.path and ref.fragment:
                anchors.setdefault(ref.path, set()).add(ref.fragment)
        records[collection] = []
        for page in pages:
            raw = page.read_bytes()
            page_sha = digest(raw)
            assert page_sha == expected_hashes[str(page.relative_to(mirror))], page
            url = "https://" + base + "/" + page.name
            if page.name in nav_pages:
                report.append(dict(edition=edition, page=page.name, url=url, sha256=page_sha,
                                   status="mirror_only_navigation"))
                continue
            doc = html.document_fromstring(raw)
            root = main_root(doc, modern)
            real_anchors = set(doc.xpath("//@id | //@name"))
            groups = sections(root, anchors.get(page.name, set()), norm(doc.findtext(".//title") or title), url)
            assert groups, (edition, page.name)
            for i,(anchor, section, fragment) in enumerate(groups):
                assert not anchor or anchor in real_anchors
                # A book's original PDF hash is its catalog identity, not
                # the hash of the HTML. The latter is recorded separately.
                meta = dict(source=title, product=entry["product"], version=entry["version"],
                            source_sha256=pdf_sha, artifact_stage="official_html_r05",
                            quality_status="approved_html_r05", source_type="html",
                            edition=edition, html_sha256=page_sha, section=section,
                            source_url=url + ("#" + anchor if anchor else ""), anchor=anchor)
                front = "---\nqmd:\n  metadata:\n" + "".join(
                    "    "+k+": "+json.dumps(v,ensure_ascii=False)+"\n" for k,v in meta.items()) + "---\n\n"
                body = front + "## " + section + "\n\n<div>" + fragment + "</div>\n"
                key = "html-" + pdf_sha[:24] + "-" + digest((page.name+"#"+str(i)).encode())[:20] + ".md"
                assert key not in existing
                existing.add(key)
                records[collection].append(dict(key=key, markdown=body))
                new_manifest.append(dict(key=key, collection=collection, sha256=digest(body.strip().encode()),
                                         metadata=meta, artifact=str(page)))
                plain = norm(html.fragment_fromstring(fragment,create_parent="div").text_content())
                for term in controls[edition]:
                    if term in plain:
                        controls[edition][term] = True
            report.append(dict(edition=edition, page=page.name, url=url, sha256=page_sha,
                               status="prepared", sections=len(groups),
                               anchored=sum(bool(g[0]) for g in groups)))
    assert all(all(c.values()) for c in controls.values()), controls
    stage.mkdir()
    (stage / "sources").mkdir()
    for collection, entries in records.items():
        dest = stage / "sources" / collection
        dest.mkdir()
        shard, size, serial = [], 64, 0
        def flush():
            nonlocal size, serial
            if not shard:
                return
            serial += 1
            raw = json.dumps({"documents":shard},ensure_ascii=False).encode()
            assert len(raw) < MAX and len(shard)<=500
            (dest/f"r05-html-{serial:04d}.json").write_bytes(raw)
            shard.clear()
            size = 64
        for r in entries:
            size_r = len(json.dumps(r,ensure_ascii=False).encode())+2
            assert size_r < MAX-64
            if len(shard)>=500 or size+size_r>=MAX:
                flush()
            shard.append(r)
            size += size_r
        flush()
        print(collection, "HTML_RECORDS", len(entries), "BUNDLES", serial)
    write_json(stage/"manifest-additions.json",new_manifest)
    write_json(stage/"html-pages.json",report)
    write_json(stage/"controls.json",controls)
    print("R05_PAGE_INVENTORY",dict(Counter(r["status"] for r in report)))
    print("R05_TERM_PRESENCE",controls)
    print("R05_HTML_STAGE_READY",len(new_manifest),"TOTAL_EXPECTED",len(manifest)+len(new_manifest))
if __name__ == "__main__":
    main()
