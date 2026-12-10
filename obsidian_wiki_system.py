# HOW THIS WORKS
# obsidian-wiki (pip obsidian-wiki 2026.12.4) with default settings: local markdown vault, no LLM, no embeddings.
# 1. ingest(): one page per day via Memory.add(), the same "one session -> one document" pattern used for
#    Supermemory. add() stores the text verbatim (the package does no extraction by design).
#    title="day-NN" because the default title is the day's first sentence, and two days could share one,
#    which would overwrite a page. A marker file in state/ prevents re-ingesting.
# 2. retrieve(): Memory.context(question) with its default 8,000-token budget. This is the package's own
#    "token-bounded slice of the vault, for a downstream prompt": lexical ranking (up to 20 pages), page text
#    included until the budget is full. It returns one block of text, so it becomes one memory.
import os
from itertools import groupby
from obsidian_wiki import Memory
from common import dated, BENCH_ID

VAULT = f"state/obsidian-wiki-{BENCH_ID}"
MARKER = "state/obsidian_wiki.ingested"


class ObsidianWikiSystem:
    name = "obsidian_wiki"

    def __init__(self):
        self.memory = Memory(VAULT, create=True)

    def ingest(self, chat):
        if os.path.exists(MARKER):
            return
        for day, msgs in groupby(chat, key=lambda m: m["day"]):
            self.memory.add("\n".join(dated(m) for m in msgs))
        open(MARKER, "w").write("done\n")

    def retrieve(self, question):
        return [self.memory.context(question)]


# Variant: one page per MESSAGE instead of one per day. Same defaults otherwise.
# Why: context() ranks whole pages by keyword overlap, so a day page holding one fact and ~10 noise lines is
# ranked by the noise too. One message per page lets a single matching line rank on its own.
class ObsidianWikiMsgSystem(ObsidianWikiSystem):
    name = "obsidian_wiki_msg"

    def __init__(self):
        self.memory = Memory(f"state/obsidian-wiki-msg-{BENCH_ID}", create=True)

    def ingest(self, chat):
        marker = "state/obsidian_wiki_msg.ingested"
        if os.path.exists(marker):
            return
        for m in chat:
            self.memory.add(dated(m))  # default title = the message itself; checked: no duplicates
        open(marker, "w").write("done\n")
