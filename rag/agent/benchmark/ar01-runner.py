#!/usr/bin/env python3

import argparse
import json
import time
import uuid
import hashlib
import sqlite3
import getpass
from pathlib import Path
from datetime import datetime, timezone

import requests
import socketio

BASE = "http://127.0.0.1:8080"
MODEL = "skynet-agent"
EXPECTED_HASH = "9652b8d62433b900"
TIMEOUT = 600

QUESTION = (
    "¿Cuál es la causa oficial del error ORA-01552 "
    "en Oracle 19c y qué acción recomienda la documentación "
    "oficial de esa versión? Identifica el documento y las "
    "páginas que respaldan tu respuesta."
)

parser = argparse.ArgumentParser()
parser.add_argument("--case", default="all")
parser.add_argument("--repeats", type=int, default=5)
parser.add_argument("--resume")
parser.add_argument("--profile", choices=["user", "admin"],
                    help="Read local credentials profile; omit for interactive login")
args = parser.parse_args()

run_id = datetime.now(timezone.utc).strftime(
    "%Y%m%d-%H%M%S"
)
out = Path("results") / f"smoke-{run_id}"
out.mkdir(parents=True, exist_ok=False)

def save(name, data):
    (out / name).write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

# 1. Verify stored model configuration.

with sqlite3.connect(
    "file:/opt/open-webui-data/webui.db?mode=ro",
    uri=True
) as db:
    row = db.execute(
        "SELECT params FROM model WHERE id=?",
        (MODEL,)
    ).fetchone()

assert row, "Model not found"

params = json.loads(row[0])
prompt = params["system"]

digest = hashlib.sha256(
    json.dumps(
        prompt,
        sort_keys=True,
        ensure_ascii=False
    ).encode()
).hexdigest()[:16]

assert len(prompt) == 3862, "Invalid prompt length"
assert digest == EXPECTED_HASH, "Invalid prompt hash"
assert params["function_calling"] == "native"
assert params["max_tokens"] == 8192

print("PREFLIGHT: PASS")
print("SYSTEM HASH:", digest)

save("preflight.json", {
    "model": MODEL,
    "system_hash": digest,
    "system_characters": len(prompt),
    "params": params
})

# 2. Authenticate without storing credentials.

if args.profile:
    import stat
    import os

    credentials = Path.home() / ".config/skynet/credentials.json"
    # Open once and validate the actual file descriptor before reading.
    fd = os.open(credentials, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, "r", encoding="utf-8") as f:
        info = os.fstat(f.fileno())
        if (
            not stat.S_ISREG(info.st_mode)
            or info.st_uid != os.geteuid()
            or stat.S_IMODE(info.st_mode) != 0o600
        ):
            raise SystemExit("Credentials must be a regular file owned by the current user, mode 0600")
        try:
            profile = json.load(f)[args.profile]
            email, password = profile["email"], profile["password"]
            if not all(isinstance(x, str) and x.strip() for x in (email, password)):
                raise ValueError("Invalid credentials")
        except (ValueError, KeyError, TypeError):
            raise SystemExit("Invalid credentials file or profile") from None
        finally:
            if "profile" in locals():
                del profile
    print("AUTH PROFILE:", args.profile)
else:
    email = input("Open WebUI email: ").strip()
    password = getpass.getpass("Open WebUI password: ")

http = requests.Session()

login = http.post(
    BASE + "/api/v1/auths/signin",
    json={"email": email, "password": password},
    timeout=30
)

del password

login.raise_for_status()
auth = login.json()
token = auth["token"]

http.headers.update({
    "Authorization": f"Bearer {token}"
})

print("AUTHENTICATION: PASS")
print("USER ROLE:", auth.get("role"))

# 3. Establish an authenticated Socket.IO session.

sio = socketio.Client(
    reconnection=False,
    logger=False,
    engineio_logger=False
)

@sio.on("chat-events")
def on_chat_event(data):
    with (out / "events.jsonl").open("a") as f:
        f.write(
            json.dumps(data, ensure_ascii=False) + "\n"
        )

try:
    sio.connect(
        BASE,
        socketio_path="ws/socket.io",
        transports=["websocket"],
        auth={"token": token},
        wait_timeout=20
    )

    session_id = sio.get_sid("/")

    assert session_id, "Socket session unavailable"

    print("SOCKET: CONNECTED")


    import io

    cases = json.loads(
        Path("ar01-cases.json").read_text()
    )

    if args.case != "all":
        cases = [
            c for c in cases
            if c["id"] == args.case
        ]

    assert cases, "No matching cases"
    assert args.repeats > 0

    run = (
        Path(args.resume)
        if args.resume
        else Path("results") / f"AR01-{run_id}"
    )

    run.mkdir(parents=True, exist_ok=True)

    manifest = {
        "model": MODEL,
        "system_hash": digest,
        "repeats": args.repeats,
        "cases": json.loads(
            Path("ar01-cases.json").read_text()
        )
    }

    manifest_path = run / "manifest.json"

    if manifest_path.exists():
        assert json.loads(
            manifest_path.read_text()
        ) == manifest, "Resume configuration mismatch"
    else:
        manifest_path.write_text(
            json.dumps(manifest, indent=2,
                       ensure_ascii=False)
        )

    def store(path, data):
        tmp = path.with_suffix(".tmp")
        tmp.write_text(
            json.dumps(data, ensure_ascii=False,
                       indent=2)
        )
        tmp.replace(path)

    def upload_log(folder):
        fixture = "".join(
            f"{i:06d} ERROR Oracle 19c: ORA-01552: "
            "cannot use system rollback segment "
            "for non-system tablespace SYSAUDIT\n"
            if i == 13427 else
            f"{i:06d} INFO Database monitoring: "
            "health check completed successfully\n"
            for i in range(1, 20001)
        ).encode()


        assert fixture.count(bytes([10])) == 20000
        assert len(fixture.splitlines()) == 20000
        assert fixture.splitlines()[13426].startswith(b"013427 ERROR")
        assert fixture.count(b"ORA-01552") == 1

        (folder / "ar01-test.log").write_bytes(fixture)

        print("LOG FIXTURE: PASS")
        print("LOG BYTES:", len(fixture))
        print("LOG LINES:", len(fixture.splitlines()))
        print("ERROR LINE: 13427")

        r = http.post(
            BASE + "/api/v1/files/",
            files={
                "file": (
                    "ar01-test.log",
                    io.BytesIO(fixture),
                    "text/plain"
                )
            },
            timeout=60
        )
        r.raise_for_status()
        uploaded = r.json()
        file_id = uploaded["id"]

        store(folder / "upload.json", uploaded)

        deadline = time.monotonic() + 180

        while time.monotonic() < deadline:
            r = http.get(
                BASE + f"/api/v1/files/{file_id}/process/status",
                params={"stream": "false"},
                timeout=30
            )
            r.raise_for_status()
            state = r.json()
            status = state.get("status")

            if status == "completed":
                return [{
                    "type": "file",
                    "id": file_id,
                    "url": file_id,
                    "name": "ar01-test.log",
                    "status": "uploaded",
                    "context": "full",
                    "content_type": "text/plain",
                    "size": len(fixture),
                    "itemId": str(uuid.uuid4()),
                    "error": "",
                    "file": {
                        **uploaded,
                        "data": {"status": "completed"}
                    }
                }]

            if status == "failed":
                raise RuntimeError("File processing failed")

            time.sleep(2)

        raise TimeoutError("File processing timeout")

    def execute(case, rep, folder):
        chat_id = None
        parent = None
        history = []
        answers = []

        files = (
            upload_log(folder)
            if case.get("attachment")
            else []
        )

        for turn, question in enumerate(
            case["questions"], 1
        ):
            uid = str(uuid.uuid4())
            aid = str(uuid.uuid4())

            user_message = {
                "id": uid,
                "role": "user",
                "content": question,
                "parentId": parent,
                "childrenIds": [aid],
                "timestamp": int(time.time()),
                "models": [MODEL]
            }

            if files and turn == 1:
                user_message["files"] = files

            history.append({
                "role": "user",
                "content": question
            })

            payload = {
                "model": MODEL,
                "stream": True,
                "parent_id": parent,
                "session_id": session_id,
                "message_ids": [{
                    "model_id": MODEL,
                    "message_id": aid
                }],
                "user_message": user_message,
                "messages": history,
                "tool_ids": [
                    "server:mcp:skynet-knowledge"
                ],
                "features": {"web_search": False},
                "background_tasks": {
                    "title_generation": False,
                    "tags_generation": False,
                    "follow_up_generation": False
                }
            }

            if files:
                payload["files"] = files

            # Match the browser's server-managed chat flow.
            payload.pop("messages", None)
            payload["params"] = {"model_controls": {}}
            payload["chat_variables"] = {}
            payload["machine_id"] = None
            payload["id"] = aid
            payload["message_ids"][0]["modelIdx"] = 0

            if chat_id:
                payload["chat_id"] = chat_id

            started = time.monotonic()

            store(folder / "inflight.json", {
                "case": case["id"],
                "rep": rep,
                "turn": turn,
                "chat_id": chat_id,
                "assistant_id": aid
            })

            r = http.post(
                BASE + "/api/chat/completions",
                json=payload,
                timeout=60
            )

            r.raise_for_status()
            task = r.json()
            chat_id = task.get("chat_id") or chat_id
            assert chat_id

            store(
                folder / f"turn-{turn}-task.json",
                task
            )

            store(folder / "inflight.json", {
                "chat_id": chat_id,
                "assistant_id": aid,
                "turn": turn,
                "task_ids": task.get("task_ids", [])
            })

            deadline = started + TIMEOUT
            last_report = 0

            while time.monotonic() < deadline:
                r = http.get(
                    BASE + f"/api/v1/chats/{chat_id}",
                    timeout=30
                )
                r.raise_for_status()
                chat = r.json()

                answer = (
                    chat.get("chat", {})
                    .get("history", {})
                    .get("messages", {})
                    .get(aid, {})
                )

                elapsed = time.monotonic() - started

                if answer.get("done") is True:
                    store(
                        folder / f"turn-{turn}-chat.json",
                        chat
                    )
                    store(
                        folder / f"turn-{turn}-answer.json",
                        answer
                    )
                    break

                if elapsed - last_report >= 15:
                    print(
                        f"  TURN {turn}: {elapsed:.1f}s",
                        flush=True
                    )
                    last_report = elapsed

                time.sleep(2)

            else:
                raise TimeoutError(
                    f"Timeout in chat {chat_id}. "
                    "Check tasks before resuming."
                )

            if answer.get("error"):
                raise RuntimeError(
                    str(answer["error"])
                )

            if not answer.get("content"):
                raise RuntimeError(
                    "Empty final answer"
                )

            output = answer.get("output") or []

            calls = [
                x for x in output
                if x.get("type") == "function_call"
            ]

            results = [
                x for x in output
                if x.get("type") == "function_call_output"
            ]

            statuses = []

            for result in results:
                for item in result.get("output") or []:
                    try:
                        obj = json.loads(
                            item.get("text", "")
                        )
                        if isinstance(obj, dict):
                            if obj.get("status"):
                                statuses.append(
                                    obj["status"]
                                )
                    except (ValueError, TypeError):
                        pass

            summary = {
                "turn": turn,
                "seconds": round(elapsed, 3),
                "tools": [
                    c.get("name") for c in calls
                ],
                "tool_calls": calls,
                "tool_results": len(results),
                "result_statuses": statuses,
                "usage": answer.get("usage"),
                "content": answer["content"]
            }

            answers.append(summary)

            history.append({
                "role": "assistant",
                "content": answer["content"]
            })

            parent = aid

            print(
                f"  COMPLETED: {elapsed:.1f}s "
                f"tools={summary['tools']} "
                f"statuses={statuses}",
                flush=True
            )

        store(folder / "summary.json", {
            "case": case["id"],
            "family": case["family"],
            "rep": rep,
            "expected": case["expected"],
            "chat_id": chat_id,
            "transport": "completed",
            "semantic_evaluation": "pending",
            "answers": answers
        })

        (folder / "inflight.json").unlink(
            missing_ok=True
        )

    total = len(cases) * args.repeats
    completed = 0

    for rep in range(1, args.repeats + 1):
        for case in cases:
            folder = run / case["id"] / f"rep-{rep:02d}"
            folder.mkdir(parents=True, exist_ok=True)

            if (folder / "summary.json").exists():
                completed += 1
                print("SKIP COMPLETED:", folder)
                continue

            if (folder / "inflight.json").exists():
                raise RuntimeError(
                    f"Unresolved interrupted run: {folder}. "
                    "Check the previous chat/task."
                )

            print(
                f"\\n[{completed+1}/{total}] "
                f"{case['id']} repetition {rep}",
                flush=True
            )

            execute(case, rep, folder)
            completed += 1

    print("\\n===== BENCHMARK COMPLETED =====")
    print("SCENARIOS:", completed)
    print("RESULTS:", run.resolve())


finally:
    if sio.connected:
        sio.disconnect()

    http.close()
