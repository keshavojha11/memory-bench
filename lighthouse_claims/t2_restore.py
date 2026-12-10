# HOW THIS WORKS
# Test 2. Claim: the whole store "can be restored on a brand-new machine from just a snapshot CID".
# 1. Machine A (built by t1_messages.py): snapshotIndex() -> CID, saved to results/snapshot.json.
# 2. Machine B: a brand-new empty index folder, same "network" folder. rebuildLocal(CID), timed.
# 3. Machine C: brand-new, restores WITHOUT a snapshot via rebuild() (re-reads every batch blob), timed.
# 4. For all 60 questions, recall (limit 5) on A, B and C; PASS only if every memory id is back and the
#    same 5 memories are returned for all 60 (exact order is recorded too: near-tied scores can swap). Writes results/t2_restore.json.
# Usage (from lighthouse_claims/, after t1_messages.py):  ../.venv/bin/python t2_restore.py
import json, shutil, time
from lh import Bridge

questions = json.load(open("../v2/questions.json"))
a = Bridge("work/machineA", "work/network")
st_a = a.call(op="status")
snap = a.call(op="snapshot")
json.dump(snap, open("results/snapshot.json", "w"), indent=1)
ids_a = {m["id"] for m in a.call(op="list", limit=200000)}
recall_a = {q["id"]: [m["id"] for m in a.call(op="recall", query=q["question"], limit=5)] for q in questions}

out = {"machineA_memories": st_a["memories"], "snapshot": snap}
for name, op in (("machineB", "rebuildLocal"), ("machineC", "rebuild")):
    shutil.rmtree(f"work/{name}", ignore_errors=True)  # brand-new machine every run
    m = Bridge(f"work/{name}", "work/network")
    assert m.call(op="status")["memories"] == 0
    start = time.time()
    res = m.call(op="rebuildLocal", cid=snap["cid"]) if op == "rebuildLocal" else m.call(op="rebuild")
    secs = round(time.time() - start, 2)
    ids = {x["id"] for x in m.call(op="list", limit=200000)}
    rec = {q["id"]: [x["id"] for x in m.call(op="recall", query=q["question"], limit=5)] for q in questions}
    same = sum(rec[q] == recall_a[q] for q in recall_a)
    same_set = sum(set(rec[q]) == set(recall_a[q]) for q in recall_a)
    out[name] = {"method": op, "result": res, "seconds": secs, "memories_restored": len(ids),
                 "all_ids_back": ids == ids_a, "identical_recall_order": f"{same}/{len(questions)}",
                 "identical_recall_set": f"{same_set}/{len(questions)}",
                 "status": m.call(op="status")}
    m.close()
    print(name, json.dumps(out[name])[:400], flush=True)
a.close()
out["verdict"] = "PASS" if all(out[n]["all_ids_back"] and out[n]["identical_recall_set"] == "60/60"
                                for n in ("machineB", "machineC")) else "PARTIAL/FAIL"
json.dump(out, open("results/t2_restore.json", "w"), indent=1)
print("verdict", out["verdict"])
