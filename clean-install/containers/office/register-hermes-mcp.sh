#!/usr/bin/env bash
# OFFICE02 E7: inyectar variable nativa por stdin, nunca por argv ni salida.
# SFTP se configura por la receta OFFICE02, no se cambian claves existentes.
set -Eeuo pipefail
[[ ${1:-} == --apply ]] || { echo "Uso: $0 --apply"; exit 2; }
[[ $(hostname -s) == prxsky1 ]]
pct config 271 | grep -Fx 'hostname: skynet-office'
pct config 274 | grep -Fx 'hostname: skynet-agent'
pct exec 271 -- python3 -c 'from pathlib import Path;v=[x.split("=",1)[1] for x in Path("/etc/open-terminal/hermes-mcp.env").read_text().splitlines() if x.startswith("OPEN_TERMINAL_API_KEY=")];assert len(v)==1 and len(v[0])==64;print(v[0])' | pct exec 274 -- runuser -u hermes -- env HOME=/home/hermes python3 -c '
from pathlib import Path
import sys,os,re,shutil,datetime,tempfile
os.umask(0o077)
value=sys.stdin.read().strip()
assert re.fullmatch("[0-9a-f]{64}",value)
p=Path("/home/hermes/.hermes/.env")
if p.exists():
    b=p.with_name(".env.pre-office-"+datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))
    shutil.copyfile(p,b);b.chmod(0o600)
    lines=p.read_text().splitlines()
else:lines=[]
lines=[x for x in lines if not x.startswith("MCP_OFFICE_API_KEY=")]
lines.append("MCP_OFFICE_API_KEY="+value)
with tempfile.NamedTemporaryFile(mode="w",dir=p.parent,delete=False) as t:
    t.write("\n".join(lines)+"\n")
    name=t.name
os.chmod(name,0o600);os.replace(name,p)
'
h(){ pct exec 274 -- runuser -u hermes -- env HOME=/home/hermes HERMES_HOME=/home/hermes/.hermes PATH=/home/hermes/.local/bin:/usr/local/bin:/usr/bin:/bin hermes "$@"; }
h mcp add office --url http://skynet-office.pika.com.es:8001/mcp --auth header
# Usar Authorization: Bearer ${MCP_OFFICE_API_KEY}, nunca pegar el valor.
h mcp list
h mcp test office
