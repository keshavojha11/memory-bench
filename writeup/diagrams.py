# HOW THIS WORKS
# Draws the explainer diagrams for the write-up as inline SVG.
# Colours come from CSS classes in template.html, so every diagram follows the light/dark theme.
# Every quoted chat line and date below is copied from v2/chat.jsonl or v2/answers_*.jsonl (run 1).
from html import escape


def _box(x, y, w, h, lines, cls="box", bold_first=True, size=None):
    """A rounded box with one or more centred lines of text."""
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" class="{cls}"/>']
    lh = 16
    y0 = y + h / 2 - (len(lines) - 1) * lh / 2 + 4.5
    for i, t in enumerate(lines):
        c = "b" if (i == 0 and bold_first) else "sm"
        st = f' style="font-size:{size}px"' if size else ""
        out.append(f'<text x="{x + w / 2}" y="{y0 + i * lh}" text-anchor="middle" class="{c}"{st}>{escape(t)}</text>')
    return "".join(out)


def _arrow(x1, y1, x2, y2, mid):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="arr" marker-end="url(#{mid})"/>'


def _svg(vid, W, H, title, desc, body):
    marker = (f'<defs><marker id="{vid}-ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
              f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="ahd"/></marker></defs>')
    return (f'<svg class="dg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="{vid}t {vid}d" width="100%">'
            f'<title id="{vid}t">{escape(title)}</title><desc id="{vid}d">{escape(desc)}</desc>{marker}{body}</svg>')


def flow():
    """What every memory layer does: store notes as the chat arrives, recall a few when asked."""
    m = "fl-ah"
    b = [
        '<text x="0" y="16" class="lbl">1 · STORE (as the chat arrives)</text>',
        _box(0, 28, 150, 58, ["Andy's chat", "1,000 messages"]),
        _arrow(150, 57, 196, 57, m),
        _box(200, 28, 190, 58, ["Memory layer", "turns messages into notes"], "box acc"),
        _arrow(390, 57, 436, 57, m),
        _box(440, 28, 180, 58, ["Memory store", "notes + embeddings"]),
        '<text x="0" y="146" class="lbl">2 · RECALL (when a question comes)</text>',
        _box(0, 158, 150, 58, ["Question", "“What does Luke", "eat now?”"]),
        _arrow(150, 187, 196, 187, m),
        _box(200, 158, 190, 58, ["Search", "picks the 10 closest notes"], "box acc"),
        _arrow(530, 86, 330, 156, m),
        _arrow(390, 187, 436, 187, m),
        _box(440, 158, 120, 58, ["Model", "reads 10 notes"]),
        _arrow(560, 187, 586, 187, m),
        _box(590, 158, 90, 58, ["Answer", "“lamb”"]),
    ]
    b = [x.replace('class="arr"', 'class="arr flow"') for x in b]  # arrows animate (paused for reduced motion)
    return _svg("fl", 680, 222, "What a memory layer does",
                "Store: the chat goes into the memory layer, which turns messages into notes kept in a store. "
                "Recall: a question goes to search, which picks the 10 closest notes from the store; "
                "the model reads them and answers.", "".join(b))


def pipeline():
    """The six steps of the test, in order."""
    m = "pl-ah"
    steps = [("1  Answer key", "67 facts, 60 questions,", "written before any chat"),
             ("2  Chat", "facts hidden in", "easy + look-alike noise"),
             ("3  Leak check", "rules + model audit,", "117 lines dropped"),
             ("4  Feed", "each system gets the chat", "one day at a time"),
             ("5  Ask", "60 questions × 3 runs,", "same model and prompt"),
             ("6  Score", "keyword rules, no AI judge,", "every failure reviewed")]
    b, w, h = [], 200, 70
    for i, (a, c, d) in enumerate(steps):
        r, col = divmod(i, 3)
        x, y = col * 240, r * 110
        b.append(_box(x, y, w, h, [a, c, d], "box acc" if i in (0, 5) else "box"))
        if col < 2:
            b.append(_arrow(x + w, y + h / 2, x + 236, y + h / 2, m))
    b.append(f'<path d="M580,70 v20 h-480 v16" class="arr" fill="none" marker-end="url(#{m})"/>')
    return _svg("pl", 680, 180, "How the test was built, in six steps",
                "; ".join(f"{a.split()[0]}. {a.split(None, 1)[1]}: {c} {d}" for a, c, d in steps), "".join(b))


def lanes():
    """Four ways to give the model a memory, side by side."""
    m = "ln-ah"
    rows = [("Baseline A", "flip to the pages with", "similar words",
             ["All messages", "kept word for word"], ["Vector search", "10 most similar messages"], ["10 raw", "messages"]),
            ("Baseline B", "re-read the whole", "diary every time",
             ["All messages", "1,000 of them"], None, ["Whole chat", "~20K tokens"]),
            ("Mem0", "a note-taker", "",
             ["Chat, one", "day at a time"], ["Writes short memories", "searches them (default)"], ["10", "memories"]),
            ("Supermemory", "a note-taker", "",
             ["Chat, one", "day at a time"], ["Writes memories", "searches them (hybrid)"], ["10", "memories"])]
    b, rh = [], 66
    for i, (name, an1, an2, inp, proc, pay) in enumerate(rows):
        y = 8 + i * rh
        b.append(f'<text x="0" y="{y + 22}" class="b">{name}</text>'
                 f'<text x="0" y="{y + 39}" class="sm">{escape(an1)}</text><text x="0" y="{y + 54}" class="sm">{escape(an2)}</text>')
        b.append(_box(140, y, 120, 54, inp, bold_first=False))
        if proc:
            b.append(_arrow(260, y + 27, 278, y + 27, m) + _box(282, y, 190, 54, proc, "box acc", bold_first=False))
            b.append(_arrow(472, y + 27, 490, y + 27, m))
        else:
            b.append(f'<text x="377" y="{y + 22}" text-anchor="middle" class="sm">no search, no notes</text>')
            b.append(_arrow(260, y + 30, 490, y + 30, m))
        b.append(_box(494, y, 96, 54, pay, bold_first=False))
        b.append(_arrow(590, y + 27, 608, y + 27, m))
    H = 8 + 4 * rh - 12
    b.append(_box(612, 8, 68, H - 8, ["Same", "model,", "same", "prompt"], "box acc", bold_first=False))
    return _svg("ln", 680, H + 4, "The four systems side by side",
                "Baseline A searches raw messages and passes the 10 most similar. Baseline B passes the whole chat, "
                "about 20,000 tokens. Mem0 and Supermemory turn the chat into memories and pass the 10 best. "
                "All four go to the same model with the same prompt.", "".join(b))


# Day index: 1 June 2026 = 0 ... 30 August 2026 ("today" in the prompt) = 90.
def _d(month, day):
    return {6: 0, 7: 30, 8: 61}[month] + day - 1


def timeline():
    """Meet Andy: what changes over the 90 days. Dates from the planted lines in v2/chat.jsonl."""
    L, R, W = 104, 672, 680
    px = lambda d: L + d / 90 * (R - L)
    tracks = [
        ("Home", [("Liverpool", (6, 1)), ("Camden, London", (6, 12)), ("Hackney, London", (7, 28))]),
        ("Commute", [("bike", (6, 13)), ("tube", (6, 18)), ("bike", (6, 27)), ("bus", (7, 31)), ("bike", (8, 19))]),
        ("Hot drink", [("coffee", (6, 3)), ("tea", (6, 17)), ("coffee", (7, 20))]),
        ("Manager", [("Priya", (6, 6)), ("Tom", (6, 19)), ("Olivia", (8, 3))]),
        ("Luke's food", [("chicken", (6, 10)), ("salmon", (6, 21)), ("lamb", (7, 25))]),
        ("Captain", [("Marcus", (6, 8)), ("Ben", (6, 24)), ("Andy", (8, 11))]),
    ]
    rh, top = 34, 30
    b = []
    for lab, d in [("1 Jun", (6, 1)), ("1 Jul", (7, 1)), ("1 Aug", (8, 1))]:
        x = px(_d(*d))
        b.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{top - 6}" y2="{top + rh * 7 - 4}" class="grid"/>'
                 f'<text x="{x + 3:.1f}" y="{top - 12}" class="tick">{lab}</text>')
    xt = px(90)
    b.append(f'<line x1="{xt:.1f}" x2="{xt:.1f}" y1="{top - 6}" y2="{top + rh * 7 - 4}" class="today"/>'
             f'<text x="{xt:.1f}" y="{top - 12}" class="tick" text-anchor="end">today: 30 Aug</text>')
    for i, (name, segs) in enumerate(tracks):
        y = top + i * rh
        b.append(f'<text x="0" y="{y + 18}" class="b">{name}</text>')
        for j, (val, start) in enumerate(segs):
            x1 = px(_d(*start))
            x2 = px(_d(*segs[j + 1][1])) if j + 1 < len(segs) else px(90)
            now = j == len(segs) - 1
            b.append(f'<g class="seg" style="animation-delay:{(i * 3 + j) * 0.08:.2f}s"><title>{name}: {val}, from '
                     f'{start[1]} {"June" if start[0] == 6 else "July" if start[0] == 7 else "August"}</title>'
                     f'<rect x="{x1 + 1:.1f}" y="{y + 2}" width="{max(2, x2 - x1 - 2):.1f}" height="24" rx="4" '
                     f'class="{"box acc" if now else "box"}"/>'
                     f'<text x="{x1 + 6:.1f}" y="{y + 18.5}" class="{"b" if now else ""}" style="font-size:12px">{escape(val)}</text></g>')
    # trips row (time-bound questions)
    y = top + 6 * rh
    b.append(f'<text x="0" y="{y + 18}" class="b">Trips</text>')
    for name, a, z in [("Lisbon", (6, 25), (6, 27)), ("Crete", (8, 10), (8, 17))]:
        x1, x2 = px(_d(*a)), px(_d(*z) + 1)
        b.append(f'<rect x="{x1:.1f}" y="{y + 2}" width="{x2 - x1:.1f}" height="24" rx="4" class="box trip"/>'
                 f'<text x="{x2 + 5:.1f}" y="{y + 18.5}" style="font-size:12px">{name}</text>')
    H = top + rh * 7 + 4
    return _svg("tl", W, H, "Meet Andy: what changes over 90 days",
                "Home: Liverpool, then Camden from 12 June, then Hackney from 28 July. Commute: bike from 13 June, tube 18 June, "
                "bike 27 June, bus 31 July, bike 19 August. Hot drink: coffee, tea from 17 June, coffee from 20 July. "
                "Manager: Priya, Tom from 19 June, Olivia from 3 August. Luke's food: chicken, salmon from 21 June, lamb from 25 July. "
                "Captain: Marcus, Ben from 24 June, Andy from 11 August. Trips: Lisbon 25 to 27 June, Crete 10 to 17 August.",
                "".join(b))


def needle():
    """Why the long test is hard: Andy's line vs the look-alike gossip that search returned instead (Baseline A, Q01, run 1)."""
    gossip = ["Raj gifts his puppy a squeaky ball at Philadelphia daisies.",
              "Sam's dog Duke is a husky, massive thing",
              "Zara adopts a collie from Detroit, discovering shepherd mixes love crusted bread.",
              "Olly brings his dalmatian to lakefront in Denver, sunset breezes lingering.",
              "Zara trains her gray terrier for agility, sparking joy in Seattle neighborhood."]
    b = ['<text x="0" y="16" class="lbl">QUESTION</text>',
         '<text x="0" y="38" class="b" style="font-size:15px">“What is the name of Andy’s dog?”</text>',
         '<text x="0" y="76" class="lbl">WHAT SEARCH RETURNED (top 5 of 10)</text>']
    for i, g in enumerate(gossip):
        y = 86 + i * 34
        b.append(f'<rect x="0" y="{y}" width="430" height="28" rx="6" class="box bad"/>'
                 f'<text x="10" y="{y + 18.5}" style="font-size:12px">{i + 1}. {escape(g if len(g) < 62 else g[:59] + "…")}</text>')
    b.append('<text x="460" y="76" class="lbl">THE ANSWER, NOT IN THE 10</text>'
             '<rect x="460" y="86" width="220" height="62" rx="6" class="box acc"/>'
             '<text x="472" y="108" style="font-size:12px">[1 Jun] “Took Luke, my dog,</text>'
             '<text x="472" y="126" style="font-size:12px">for a long walk”</text>'
             '<text x="460" y="176" class="sm">All of these lines are about</text>'
             '<text x="460" y="193" class="sm">“a dog”, so in meaning they all sit</text>'
             '<text x="460" y="210" class="sm">close to the question. Search ranks</text>'
             '<text x="460" y="227" class="sm">by closeness, not by whose dog it is.</text>'
             '<text x="460" y="252" class="b">Model’s answer: “unknown”</text>')
    return _svg("nd", 680, 262, "Why the long test is hard",
                "Asked for the name of Andy's dog, Baseline A's search returned friends' dogs: "
                + "; ".join(gossip) + ". Andy's own line, 'Took Luke, my dog, for a long walk', was not in its 10 results. "
                "The model answered unknown.", "".join(b))


def two_failures():
    """Retrieval failure vs reasoning failure, with one real example of each (run 1)."""
    b = []
    for x, title, sub, q, lines, ans, verdict in [
        (0, "Retrieval failure", "the right note never arrived", "Mem0 · “What food does Luke eat now?”",
         [("only eats chicken kibble (10 Jun)", "box"), ("switched Luke to salmon (21 Jun)", "box"),
          ("Luke is a beagle…", "box"), ("+ 7 more, none about lamb", "ghost")],
         "“Salmon.”", "Lamb (25 Jul) was never returned."),
        (350, "Reasoning failure", "the note arrived, the model missed it", "Baseline A · “How does Andy get to work now?”",
         [("Olly … takes the metro", "box"), ("Cycling to work now (13 Jun)", "box"),
          ("Bought a new bike, back to cycling (19 Aug)", "box acc"), ("+ 7 more", "ghost")],
         "“unknown”", "The answer was in its own results.")]:
        b.append(f'<text x="{x}" y="16" class="b" style="font-size:15px">{title}</text>'
                 f'<text x="{x}" y="34" class="sm">{escape(sub)}</text>'
                 f'<text x="{x}" y="60" style="font-size:12px">{escape(q)}</text>')
        for i, (t, c) in enumerate(lines):
            y = 70 + i * 30
            b.append(f'<rect x="{x}" y="{y}" width="330" height="25" rx="5" class="{c}"/>'
                     f'<text x="{x + 9}" y="{y + 16.5}" style="font-size:12px">{escape(t)}</text>')
        b.append(f'<rect x="{x}" y="196" width="330" height="34" rx="6" class="box bad"/>'
                 f'<text x="{x + 10}" y="218" class="b">Answer: {escape(ans)}</text>'
                 f'<text x="{x}" y="252" class="sm">{escape(verdict)}</text>')
    return _svg("tf", 680, 260, "Two ways a memory system can fail",
                "Retrieval failure, Mem0 on what Luke eats now: its 10 memories mention chicken and salmon but not lamb, "
                "so it answered Salmon. Reasoning failure, Baseline A on how Andy gets to work now: its results included "
                "'Bought a new bike, back to cycling to work' from 19 August, and the model still answered unknown.",
                "".join(b))


ALL = {"{{D_FLOW}}": flow, "{{D_PIPELINE}}": pipeline, "{{D_LANES}}": lanes, "{{D_TIMELINE}}": timeline,
       "{{D_NEEDLE}}": needle, "{{D_FAIL}}": two_failures}
