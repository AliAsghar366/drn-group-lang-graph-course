"""Day 3 content spec — Persistence, Memory & Human-in-the-Loop."""
import sys, pathlib
R = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R / "tools/design"), str(R / "tools/course")]
from dsl import *

def ASSETS():
    import diagrams as D
    D.hero("D3-00_hero", "Day 3", seed=33)
    D.scene("I3-01_savegame", "A checkpoint is a save-game slot", [("bookmark", "Save slot", "Checkpoint", "state after each step"), ("folder", "Save file name", "thread_id", "which conversation"), ("clock", "Load & replay", "get_state_history", "time travel"), ("switch", "Branch a timeline", "update_state", "fork from the past")], "Same thread_id → same save file. New thread_id → a new game.")
    D.flow("D3-01_checkpointer", {"i": (12, 50, "invoke(input, thread_id)", "cyan", None, 230), "g": (45, 50, "graph step", "blue", "node runs", 170), "c": (78, 28, "Checkpointer", "green", "saves state", 210), "d": (78, 74, "InMemory · SQLite", "violet", "storage backend", 230)},
        [("i", "g"), ("g", "c", "cyan", "save"), ("c", "d")], H=520, title="A checkpointer saves state after every super-step")
    D.flow("D3-02_history", {"a": (12, 50, "step -1", "muted", "START", 120), "b": (35, 50, "step 0", "cyan", "n=5", 120), "c": (58, 50, "step 1", "cyan", "n=10", 130), "d": (82, 50, "step 2", "green", "n=11", 130), "f": (70, 16, "fork: n=100", "amber", "update_state", 170), "g": (92, 16, "101", "green", "re-ran plus_one", 110)},
        [("a", "b"), ("b", "c"), ("c", "d"), ("c", "f", "amber", "edit"), ("f", "g")], H=420, title="State history: every step is a checkpoint you can revisit")
    D.flow("D3-03_sqlite", {"p1": (14, 30, "process 1", "blue", "visits = 2", 170), "p2": (14, 72, "process 2", "blue", "visits = 2", 170), "db": (60, 50, "SQLite file", "green", "checkpoints.sqlite", 230), "x": (90, 50, "survives\nrestart", "pill", "amber")},
        [("p1", "db", "cyan", "write"), ("p2", "db", "cyan", "read")], H=480, title="SQLite makes memory survive the process")
    D.scene("I3-02_diary", "Thread memory is a diary; long-term memory is a filing cabinet", [("notebook", "Diary per day", "Checkpointer", "one thread's history"), ("folder", "Filing cabinet", "Store", "facts across threads"), ("person", "Same person", "user_id", "namespace key"), ("magnifier", "Look up later", "store.get / search", "any thread, any day")], "Short-term = this conversation. Long-term = what we know about you.")
    D.flow("D3-04_store", {"t1": (12, 28, "thread 1", "blue", "'I like jazz'", 170), "t2": (12, 72, "thread 2", "blue", "'what do I like?'", 190), "s": (55, 50, "Store", "green", "(user, 'prefs') → favourite", 300), "o": (90, 72, "'You like jazz.'", "cyan", None, 190)},
        [("t1", "s", "cyan", "put"), ("t2", "s", "cyan", "get"), ("s", "o")], H=480, title="Store memory outlives any single thread")
    D.scene("I3-03_pause", "interrupt() is a pause button with a sticky note", [("pause", "Pause", "interrupt()", "stops this run"), ("envelope", "Sticky note", "payload", "question for a human"), ("person", "Human answers", "Command(resume=...)", "yes / no / edits"), ("bolt", "Carry on", "same thread_id", "resumes from the checkpoint")], "A run can wait seconds or days, even across a server restart.")
    D.flow("D3-05_interrupt", {"n": (12, 50, "node starts", "cyan", None, 160), "i": (36, 50, "interrupt(q)", "amber", "graph pauses", 190), "h": (62, 28, "human decides", "violet", None, 180), "r": (62, 74, "resume(value)", "green", "node RE-RUNS from top", 260), "e": (92, 50, "continue", "pill", "green")},
        [("n", "i"), ("i", "h", "amber", "payload"), ("h", "r", "cyan"), ("r", "e")], H=520, title="Interrupt, decide, resume (the node restarts)")
    D.flow("D3-06_rerun", {"a": (18, 50, "BEFORE interrupt", "red", "side effect runs", 240), "b": (50, 50, "interrupt()", "amber", None, 160), "c": (82, 50, "AFTER interrupt", "green", "side effect runs", 240)},
        [("a", "b"), ("b", "c")], H=340, title="The re-run rule: side effects go AFTER interrupt()")
    D.flow("D3-07_crash", {"f": (14, 50, "fetch ✓", "green", "checkpoint saved", 190), "a": (42, 50, "analyse ✗", "red", "process crashes", 200), "r": (70, 50, "restart", "amber", "same thread_id", 170), "a2": (88, 22, "analyse → report", "green", "finishes", 190)},
        [("f", "a"), ("a", "r", "amber"), ("r", "a2")], H=420, title="Crash recovery: resume from the last checkpoint")
    D.flow("D3-08_assistant", {"u": (8, 50, "request", "pill", "green"), "c": (26, 50, "classify", "cyan", None, 140), "a": (50, 25, "approve", "amber", "interrupt()", 150), "x": (76, 25, "execute", "blue", None, 130), "y": (76, 75, "cancelled", "red", None, 140), "d": (92, 50, "done", "pill", "green")},
        [("u", "c"), ("c", "a", "amber", "risky"), ("c", "x", "cyan", "read-only"), ("a", "x", "cyan", "yes"), ("a", "y", "amber", "no"), ("x", "d"), ("y", "d")], H=560, title="Lab: approval assistant")

DAY = dict(n=3, dir="day_03", file="Persistence_Memory_HITL", label="Day 3 · Persistence, Memory & Human-in-the-Loop", hero="D3-00_hero", slides=flat([
 title("LangGraph Masterclass · Day 3", "Persistence &\nHuman Review", "Checkpoints, memory and human-in-the-loop: make agents remember, recover and ask permission.", "3 hours  ·  Python  ·  LangGraph 1.2", "Callback to Day 1: the fresh invoke forgot Ana's name. Today we fix that and go much further."),
 quiz("Warm-up recap", "Day 2 in three questions", [("Fan-out chosen at run time uses…", ["Command", "Send", "RetryPolicy", "reducers"]), ("Two writers, plain key → ?", ["merge", "InvalidUpdateError", "last wins", "ignored"]), ("recursion_limit protects against…", ["slow models", "runaway loops", "bad JSON", "bad edges"])], "Answers: B, B, B."),
 img("Explain it like I'm five", "A checkpoint is a save-game slot", "I3-01_savegame", "Technically: a checkpointer stores the graph state after each step, keyed by thread_id.", "Ask about save-games: you can reload, replay, even branch a different story."),
 img("Concept", "How a checkpointer fits", "D3-01_checkpointer", "compile(checkpointer=...) is the only change to your graph code.", "Contrast with Day 1: nothing about nodes changes. Persistence is a compile-time option."),
 code("Code", "Compile with a checkpointer", "01_checkpointing.py:build", [("InMemorySaver keeps checkpoints in RAM — perfect for learning.", "c"), ("Pass the saver at compile time.", "b")], notes="State: it vanishes when the process ends — SQLite fixes that."),
 code("Code", "The thread id is the bookmark", "01_checkpointing.py:say", [("config['configurable']['thread_id'] selects the conversation.", "c"), ("Same id: history continues. New id: fresh start.", "g")], notes="Every persisted run needs a thread_id; forgetting it is a classic error."),
 out("Run it", "Two threads, two memories", "python 01_checkpointing.py", "01_checkpointing.txt", [("Ana's thread remembers her name; Bob's thread doesn't.", "g"), ("Day 1's problem, solved with one argument.", "c")], "Callback: this is exactly the fresh-invoke problem from Day 1."),
 img("Concept", "State history: every step is a checkpoint", "D3-02_history", "get_state_history lists snapshots newest-first; update_state branches a fork.", "Time travel: replay from any step, or edit state and continue."),
 code("Code", "Inspect the history", "02_threads_state_history.py:history", [("get_state_history(config) yields StateSnapshots.", "c"), ("Each has values, next and config.", "b")], notes="Newest first; reverse it to read chronologically."),
 code("Code", "Fork from the past", "02_threads_state_history.py:fork", [("update_state edits state and creates a new checkpoint.", "c"), ("Invoke with None to continue from the fork.", "g")], notes="Nothing is erased — the thread head moves to the fork."),
 out("Run it", "History and fork", "python 02_threads_state_history.py", "02_threads_state_history.txt", [("Four snapshots: -1, 0, 1, 2.", "c"), ("Forked n=100 → plus_one ran again → 101.", "a"), ("A fork adds a branch; nothing is erased.", "g")], "Verbatim run. Note 6 checkpoints after the fork."),
 code("Code", "SQLite: memory that survives restarts", "03_sqlite_persistence.py:sqlite", [("SqliteSaver.from_conn_string(path) as a context manager.", "c"), ("Two processes share the same file.", "g")], notes="Production: Postgres savers exist; the pattern is identical."),
 out("Run it", "Two processes, one memory", "python 03_sqlite_persistence.py", "03_sqlite_persistence.txt", [("Process 2 sees visits = 2 written by process 1.", "g")], "Demonstrates durability across processes."),
 img("Concept", "Why SQLite matters", "D3-03_sqlite", "In-memory is for tests; a database is for anything users depend on.", "A good moment for the 'would you ship this?' question."),
 mistakes("Common mistakes", "Persistence mistakes", [("Forgetting thread_id when a checkpointer is set", "Always pass config={'configurable': {'thread_id': ...}}"), ("Using InMemorySaver in production", "Use SQLite/Postgres; InMemory dies with the process"), ("Reusing one thread for every user", "One thread per conversation; store user_id separately")], "Real incidents: shared thread ids leak one user's context into another's."),
 img("Explain it like I'm five", "Diary vs filing cabinet", "I3-02_diary", "Technically: checkpointer = per-thread short-term memory; Store = cross-thread long-term memory.", "Two different problems: remembering this chat vs knowing the user."),
 code("Code", "Long-term memory with the Store", "04_long_term_store.py:node", [("store: BaseStore is injected into the node.", "c"), ("Namespace tuple = folder per user.", "b"), ("put writes; get reads — from any thread.", "g")], notes="Note the keyword-only store param. LangGraph injects it when you compile with store=..."),
 out("Run it", "Memory across threads", "python 04_long_term_store.py", "04_long_term_store.txt", [("Thread 2 recalls what thread 1 learned.", "g"), ("Another user's namespace stays empty.", "a")], "Namespaces isolate users: critical for privacy."),
 img("Concept", "Store architecture", "D3-04_store", "Use a real database-backed Store in production; InMemoryStore is for labs.", "Mention embeddings-based semantic search exists but is not needed today."),
 img("★ Explain it like I'm five", "interrupt() is a pause button with a sticky note", "I3-03_pause", "Technically: interrupt(payload) pauses; Command(resume=value) continues from the checkpoint.", "Human-in-the-loop is not a UI feature — it is just a pause plus resume."),
 code("Code", "Pause for approval", "05_interrupt_approval.py:node", [("interrupt() returns the human's answer once resumed.", "c"), ("The email is sent only AFTER approval.", "g")], notes="Needs a checkpointer — the pause is a saved checkpoint."),
 code("Code", "Drive it: pause, then resume", "05_interrupt_approval.py:drive", [("First invoke returns with the interrupt payload.", "c"), ("Second invoke uses Command(resume=...).", "g")], notes="Same thread_id on both calls."),
 out("Run it", "Approved, then rejected", "python 05_interrupt_approval.py", "05_interrupt_approval.txt", [("paused with the question; no email yet.", "a"), ("resumed → sent; rejected → cancelled.", "g"), ("re-run rule: the sloppy node ran its side effect twice.", "r")], "The last line is the next slide."),
 img("★ Concept", "The re-run rule", "D3-06_rerun", "On resume the node restarts from the top: code before interrupt() runs again.", "This is the most important Day 3 fact. Put side effects after the interrupt."),
 debug("Debug demo", "Emails sent twice", "re-run rule : side effect before interrupt ran 2 times (should be 1!)", "The node does its side effect, then calls interrupt(). On resume, LangGraph re-runs the node from the top.", "ok = interrupt('really?')      # FIRST\nif ok: send_email()            # side effect AFTER approval",
   "Show the 'sloppy' node in the lab: CALLS['before_interrupt'] ends at 2."),
 code("Code", "Durability: choose when checkpoints are written", "06_crash_recovery.py:durability", [("durability='sync' writes each checkpoint before moving on.", "c"), ("Resume with invoke(None, config).", "g")], notes="Modes: sync (safest), async (faster), exit (cheapest)."),
 out("Run it", "Crash, restart, finish", "python 06_crash_recovery.py", "06_crash_recovery.txt", [("fetch is not repeated after the crash.", "g"), ("analyse restarts — it never finished.", "a")], "The log shows exactly which steps re-ran. Idempotency matters."),
 img("Concept", "Crash recovery timeline", "D3-07_crash", "Completed steps are never repeated; the failed step restarts.", "Therefore: make steps idempotent."),
 img("Lab", "Lab: approval assistant", "D3-08_assistant", "Risky actions pause for a human; safe ones don't.", "Students read 07_approval_assistant.py."),
 code("Lab code", "Approve node", "07_approval_assistant.py:approve", [("Nothing has happened yet when interrupt() is called.", "g"), ("Command(goto=...) routes on the decision.", "c")], notes="Combines Day 2's Command with Day 3's interrupt."),
 lab("Lab · 55 min", "Persist, remember, approve", ["Run all seven labs", "Kill and resume the crash lab", "Add an 'approve with edits' path (exercise)", "Prove the re-run rule yourself"], ["01_checkpointing.py", "02_threads_state_history.py", "03_sqlite_persistence.py", "04_long_term_store.py", "05_interrupt_approval.py", "06_crash_recovery.py", "07_approval_assistant.py"], ["pytest day_03 passes", "You can explain thread vs user memory", "Your side effect runs once"], "Common blocker: forgetting a checkpointer when using interrupt."),
 quiz("Knowledge check", "Four questions", [("thread_id identifies…", ["a user", "a conversation's checkpoints", "a node", "a model"]), ("Long-term memory across threads uses…", ["checkpointer", "Store", "reducer", "Send"]), ("interrupt() requires…", ["a checkpointer", "a Store", "streaming", "async"]), ("Where do side effects go?", ["before interrupt", "after interrupt", "anywhere", "in edges"])], "Answers: B, B, A, B."),
 recap("Recap", "What you can now do", ["Persist state with checkpointers and threads", "Time-travel and fork history", "Store long-term memory per user", "Pause for humans safely", "Recover from crashes"], "Day 4: tools, agents\nand multi-agent\nsystems", "Homework: the exercise and the quiz."),
]))


# --- Teaching plan v2 (docs/TEACHING_PLAN.md): 20 slides, one main lab. Delete this block to restore the original deck. ---
_S = flat(DAY["slides"])
_K = lambda *ns: [_S[n - 1] for n in ns]
DAY["slides"] = [
 *_K(1, 2, 3, 5, 7, 15, 16, 17, 20, 21, 24, 25),
 code("Main lab", "One notebook on disk, one Store for calibration", "08_lab_notebook_signoff.py:build",
      [("SqliteSaver: every step of every run saved to a file.", "c"), ("store=: facts shared by every run, like detector efficiency.", "g"), ("publish only follows an approval.", "a")],
      notes="Reproducibility is a research need, not only a product feature. Every run is a thread; every step a checkpoint."),
 code("Main lab", "Sign-off: pause, then publish in its own node", "08_lab_notebook_signoff.py:signoff",
      [("interrupt() saves and returns the payload to the caller.", "c"), ("Nothing irreversible before the interrupt.", "r"), ("The side effect lives in publish, after approval.", "g")],
      notes="Connect to the re-run rule: code before interrupt() runs again on resume."),
 code("Main lab", "Replay a run from any checkpoint", "08_lab_notebook_signoff.py:replay",
      [("History is newest first.", "c"), ("invoke(None, config) re-runs from that checkpoint.", "g"), ("Same data, same code, same answer.", "b")],
      notes="This is the reproducibility payoff. The replay pauses at sign-off again, so nothing is published twice."),
 out("Run it", "Approve, reject, replay", "python 08_lab_notebook_signoff.py", "08_lab_notebook_signoff.txt",
     [("Only the approved run reaches the group table.", "g"), ("Replay reproduces the fit exactly.", "c"), ("The table is unchanged by the replay.", "b")], "Ask: what would happen if publish ran before interrupt()?"),
 lab("Main lab · 75 min", "A lab notebook with sign-off", ["Run 08_lab_notebook_signoff.py", "Restart: rebuild the graph from the same .db file and resume", "Change the efficiency in the Store; which runs see it?", "Exercise 2: a drift warning at sign-off"],
     ["labs/08_lab_notebook_signoff.py", "exercises/ex2_drift_warning.py"], ["pytest day_03 -q passes", "A rejected run publishes nothing", "Your warning works across two runs"],
     "Crash recovery (lab 06) is an instructor demo; the approval assistant (lab 07) is optional practice."),
 quiz("Check for understanding", "Three questions", [("Two students share one thread_id. What goes wrong?", ["nothing", "their runs mix in one history", "it crashes", "it is faster"]),
      ("Code before interrupt() sends an email. On resume…", ["it is skipped", "it runs again", "it is queued", "nothing"]), ("Detector calibration belongs in…", ["the checkpointer", "the Store", "a global", "the CSV"])],
      "Answers: B, B, B."),
 challenge("Homework", "Warn when a result drifts", "At sign-off, show the last approved half-life from the Store and warn if the new one differs by more than 3 combined sigma.", "Write in publish, read in sign_off; namespace ('results', 'Ba-137m').", "day_03/exercises/ex2_drift_warning.py",
      "Solution: instructor/solutions/ex2_drift_warning.py. The warning must work across threads, not only inside one."),
 recap("Recap", "What you can now do", ["Save every step with a checkpointer", "Replay a run from its history", "Keep cross-run facts in a Store", "Pause for a human and resume safely", "Keep side effects after approval"],
       "Day 4: tools and\nteams of agents", "Preview: tomorrow a model chooses which of your functions to call, and a reviewer hands work back."),
]
