# HOW THIS WORKS
# Test 3. Docs warning: on batched, forget "only edits the index - no tombstone"; the record stays readable
# by CID, "comes back on memory_rebuild_index", and remains in earlier snapshots. We check each path.
# 1. Machine D = fresh restore of the t2 snapshot (so machine A stays untouched).
# 2. Pick 5 distinct memories: the top recall result for each of 5 personal questions (dog, breed, job, home,
#    captain), skipping any already picked.
# 3. forget() each, then check: (a) recall no longer returns it, (b) get(id), (c) the batch blob holding it is
#    still readable in the "network" folder, (d) rebuild() from blobs, (e) rebuildLocal(earlier snapshot).
# Writes every raw output to results/t3_forget.json.
# Usage (from lighthouse_claims/, after t2_restore.py):  ../.venv/bin/python t3_forget.py
import glob, json, shutil
from lh import Bridge

QS = ["What is the name of Andy's dog?", "What breed is Andy's dog?", "What does Andy do for work?",
      "Which city does Andy live in now?", "Who is the captain of Andy's football team now?"]
snap = json.load(open("results/snapshot.json"))
shutil.rmtree("work/machineD", ignore_errors=True)
d = Bridge("work/machineD", "work/network")
d.call(op="rebuildLocal", cid=snap["cid"])
targets = []
for q in QS:  # top result for each question, skipping memories already picked, so 5 distinct memories
    top = next(m for m in d.call(op="recall", query=q, limit=10) if m["id"] not in {t["id"] for t in targets})
    targets.append({"question": q, "id": top["id"], "content": top["content"], "cid": top.get("cid")})

out = {"targets": targets, "checks": []}
for t in targets:
    out["checks"].append({"id": t["id"], "forget": d.call(op="forget", id=t["id"])})

def present(bridge):
    ids = {m["id"] for m in bridge.call(op="list", limit=200000)}
    return [t["id"] in ids for t in targets]

out["after_forget_in_index"] = present(d)
out["after_forget_recalled"] = [any(m["id"] == t["id"] for m in d.call(op="recall", query=t["question"], limit=5))
                                for t in targets]
gets = []
for t in targets:
    try:
        gets.append(d.call(op="get", id=t["id"]) is not None)
    except RuntimeError as e:
        gets.append(f"error: {e}"[:200])
out["after_forget_get_by_id"] = gets
blob_text = "\n".join(open(f, errors="ignore").read() for f in glob.glob("work/network/**/*", recursive=True)
                      if not f.endswith("/") and not __import__("os").path.isdir(f))
out["still_in_network_blobs"] = [t["content"] in blob_text for t in targets]
d.call(op="rebuild")
out["back_after_rebuild_from_blobs"] = present(d)
d.close()
shutil.rmtree("work/machineE", ignore_errors=True)
e = Bridge("work/machineE", "work/network")
e.call(op="rebuildLocal", cid=snap["cid"])
out["back_after_restore_from_old_snapshot"] = present(e)
e.close()
json.dump(out, open("results/t3_forget.json", "w"), indent=1)
for k, v in out.items():
    if k not in ("targets", "checks"):
        print(k, v)
