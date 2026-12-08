"""Exercise — approve WITH EDITS.
Change Lab 7's `approve` node so the human can resume with a dict instead of True/False:
    {"approved": True, "arg": "250"}   -> run the action with the EDITED argument
    {"approved": False}                -> cancel
Hint: Command(resume=<any JSON-serialisable value>) becomes the return value of interrupt().
      Remember the re-run rule: no side effects before interrupt()."""
