# HOW THIS WORKS
# Explainer diagrams for the Lighthouse write-up, drawn as inline SVG with the helpers from ../diagrams.py,
# so they share the first write-up's look and follow its light/dark theme.
# Every quoted line is copied from v2/chat.jsonl; every number is passed in by build.py from the result files.
import sys
from pathlib import Path
from html import escape
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from diagrams import _box, _arrow, _svg  # noqa: E402


def mechanism():
    """How Lighthouse Memory works: remember, batch, recall."""
    m = "mc-ah"
    rows = [("1 · REMEMBER", ["A message", "\"my new manager is Olivia\""], ["MiniLM, on the laptop", "text becomes an embedding"],
             ["Memory + embedding", "added to the index"]),
            ("2 · BATCH", ["Queue", "new memories wait"], ["Every 10 memories", "packed into one batch file"],
             ["Batch file", "named by its CID"]),
            ("3 · RECALL", ["A question", "\"Who is Andy's manager now?\""], ["Every memory scored", "0.7 × meaning + 0.3 × keywords"],
             ["Top 5 memories", "go to the answering model"])]
    b, y = [], 0
    for lab, a, c, d in rows:
        b.append(f'<text x="0" y="{y + 14}" class="lbl">{lab}</text>')
        y0 = y + 24
        b.append(_box(0, y0, 200, 58, a) + _arrow(200, y0 + 29, 236, y0 + 29, m))
        b.append(_box(240, y0, 200, 58, c, "box acc") + _arrow(440, y0 + 29, 476, y0 + 29, m))
        b.append(_box(480, y0, 200, 58, d))
        y = y0 + 58 + 18
    return _svg("mc", 680, y, "How Lighthouse Memory works, in three steps",
                "Remember: a small local model, MiniLM, turns each memory into an embedding. Batch: every 10 memories are "
                "packed into one file named by its CID. Recall: each memory is scored 70% on meaning and 30% on keywords, "
                "and the top 5 go to the answering model.", "".join(b))


def grain(day_score, msg_score, day_lines, hi):
    """One memory per day vs one memory per message, using the real 3 August messages."""
    b = ['<text x="0" y="14" class="lbl">ONE MEMORY PER DAY</text>',
         '<text x="360" y="14" class="lbl">ONE MEMORY PER MESSAGE</text>']
    top, rh = 26, 15
    H = top + rh * len(day_lines) + 4
    b.append(f'<rect x="0" y="{top - 6}" width="170" height="{H - top + 8}" rx="8" class="box"/>')
    for i, t in enumerate(day_lines):
        y = top + i * rh
        b.append(f'<rect x="10" y="{y}" width="150" height="9" rx="3" class="{"trip" if i == hi else "ghost"}"/>')
        r = 360
        b.append(f'<rect x="{r}" y="{y}" width="150" height="9" rx="3" class="{"trip" if i == hi else "ghost"}"/>')
        b.append(_arrow(r + 154, y + 4.5, r + 180, y + 4.5, "gr-ah"))
        b.append(f'<rect x="{r + 184}" y="{y}" width="9" height="9" rx="2" class="{"trip" if i == hi else "ghost"}"/>')
    mid = (top + H) / 2
    b.append(_arrow(170, mid, 196, mid, "gr-ah"))
    b.append(_box(200, mid - 36, 130, 72, ["1 embedding", f"for {len(day_lines)} messages", "the fact is blurred"], "box bad"))
    b.append(_box(560, mid - 36, 120, 72, [f"{len(day_lines)} embeddings", "one per message", "the fact stays sharp"], "box acc"))
    b.append(f'<text x="0" y="{H + 34}" class="b">Score {day_score} / 60</text>')
    b.append(f'<text x="360" y="{H + 34}" class="b">Score {msg_score} / 60</text>')
    return _svg("gr", 680, H + 42, "One memory per day versus one memory per message",
                f"Left: the {len(day_lines)} messages of 3 August saved as one memory share one embedding, so Andy's line "
                f"about his new manager is blended with the rest (score {day_score}/60). Right: each message gets its own "
                f"embedding (score {msg_score}/60).", "".join(b))


def restore_forget(n, secs, same, forgot):
    """Restore from a snapshot, and what forget does and does not remove."""
    m = "rf-ah"
    b = ['<text x="0" y="14" class="lbl">RESTORE</text>']
    rows = [[["Index", f"{n:,} memories"], ["Snapshot", "the whole index"], ["One file", "one CID"],
             ["Brand-new", "empty index"], [f"{n:,} / {n:,} back", f"in {secs} s"]],
            [["forget()", f"{forgot} memories"], ["Gone from", f"index + search ({forgot}/{forgot})"], ["Batch files", f"still hold them ({forgot}/{forgot})"],
             ["Rebuild, or", "older snapshot"], ["Back again", f"({forgot}/{forgot})"]]]
    cls = [["box", "box", "box acc", "box", "box acc"], ["box", "box acc", "box bad", "box", "box bad"]]
    y = 24
    for r, row in enumerate(rows):
        if r == 1:
            b.append(f'<text x="0" y="{y + 14}" class="lbl">FORGET</text>')
            y += 24
        for i, lines in enumerate(row):
            x = i * 140
            b.append(_box(x, y, 120, 58, lines, cls[r][i]))
            if i < 4:
                b.append(_arrow(x + 120, y + 29, x + 136, y + 29, m))
        y += 58 + 18
    b.append(f'<text x="0" y="{y + 4}" class="sm">After the restore, search returned the same top 5 memories for {same} questions.</text>')
    return _svg("rf", 680, y + 12, "Restore from a snapshot, and what forget does",
                f"Restore: the index is saved as one snapshot file with one CID, and a brand-new empty index rebuilt from it got "
                f"all {n} memories back in {secs} seconds. Forget: {forgot} memories left the index and search, but stayed in "
                f"the batch files and came back after a rebuild or a restore from an older snapshot.", "".join(b))
