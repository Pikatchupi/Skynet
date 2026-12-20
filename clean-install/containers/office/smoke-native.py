#!/usr/bin/env python3
"""CT271 loopback, two synthetic API users, no consumers or secrets in output."""
import json
import shlex
import urllib.request
from pathlib import Path

assert Path("/etc/hostname").read_text().strip() == "skynet-office"
key = next(x.split("=", 1)[1] for x in Path("/etc/open-terminal/service.env").read_text().splitlines() if x.startswith("OPEN_TERMINAL_API_KEY="))
BASE = "http://127.0.0.1:8000"

def run(user, command):
    req = urllib.request.Request(
        BASE + "/execute?wait=120",
        data=json.dumps({"command": command}).encode(),
        headers={"Authorization": "Bearer " + key, "X-User-Id": user,
                 "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=135) as response:
        result = json.load(response)
    if result.get("exit_code") != 0:
        raise RuntimeError(f"{user}: process {result.get('id')} exit={result.get('exit_code')}")
    return "".join(x["data"] for x in result.get("output", []))

smoke = r"""
import os, json, shutil, stat, subprocess
from pathlib import Path
from docx import Document
from openpyxl import Workbook, load_workbook
from pptx import Presentation
from pypdf import PdfReader

assert os.getuid() != 0
assert "OPEN_TERMINAL_API_KEY" not in os.environ
assert subprocess.run(["sudo","-n","true"],capture_output=True).returncode != 0
home = Path.home()
d = home / ".skynet-office-smoke"
d.mkdir(mode=0o700, exist_ok=True)
d.chmod(0o700)
(d/"marker.txt").write_text("private smoke marker")
(d/"marker.txt").chmod(0o600)
doc = Document()
doc.add_paragraph("Skynet Office smoke")
doc.save(d/"smoke.docx")
assert Document(d/"smoke.docx").paragraphs[0].text == "Skynet Office smoke"
wb = Workbook()
wb.active["A1"] = 42
wb.save(d/"smoke.xlsx")
assert load_workbook(d/"smoke.xlsx").active["A1"].value == 42
prs = Presentation()
prs.slides.add_slide(prs.slide_layouts[0]).shapes.title.text = "Skynet Office smoke"
prs.save(d/"smoke.pptx")
assert len(Presentation(d/"smoke.pptx").slides) == 1
subprocess.run(["libreoffice", "-env:UserInstallation="+(d/"lo-profile").as_uri(),
                "--headless","--convert-to","pdf","--outdir",str(d),str(d/"smoke.docx")],
               check=True, capture_output=True, timeout=45)
assert len(PdfReader(d/"smoke.pdf").pages) == 1
assert "Skynet Office smoke" in subprocess.check_output(["pdftotext",str(d/"smoke.pdf"),"-"],text=True)
print("OFFICE_RESULT "+json.dumps({
 "uid":os.getuid(), "home":str(home), "mode":oct(stat.S_IMODE(home.stat().st_mode)),
 "python3_path":shutil.which("python3"), "marker":str(d/"marker.txt"), "formats":"4/4"
}))
"""
users = ["offa2026-test", "offb2026-test"]
results = []
for user in users:
    output = run(user, "/opt/skynet-office/venv/bin/python -c " + shlex.quote(smoke))
    line = next(s for s in output.splitlines() if s.startswith("OFFICE_RESULT "))
    result = json.loads(line.removeprefix("OFFICE_RESULT "))
    print(user, json.dumps(result))
    results.append(result)
assert results[0]["uid"] != results[1]["uid"]
assert results[0]["home"] != results[1]["home"]
for user, other in [(users[0],results[1]),(users[1],results[0])]:
    output = run(user, "test ! -r " + shlex.quote(other["marker"]) + " && echo PRIVATE_READ_DENIED")
    assert "PRIVATE_READ_DENIED" in output
    print(user, "PRIVATE_READ_DENIED")
print("OFFICE_MULTIUSER_SMOKE_OK")
