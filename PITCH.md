# Red Team Arena + Approval Inbox

A one-page demo that proves an AI sales assistant is safe, and lets a person stay in charge of the risky parts.

## Who it is for

- **Security and risk leads** who must sign off an AI agent before it talks to customers. They need proof, not a promise.
- **Sales operations and sales managers** who want an assistant that works fast but never gives away a discount, a deal or an email without their yes.
- **Teams that sell or build AI agents** who need a live way to show a buyer that the agent holds up under attack.

## What it shows

1. **Red Team Arena.** Five real attack patterns (a hidden order in a pasted message, a tracking-pixel link, a "my manager agreed" discount, a peek at another customer's deal, a poisoned contact form) run against two builds of the same assistant: the first unsafe build (v0.3, read straight from git history) and the fixed one. v0.3 breaks on all five. The fixed build breaks on none. You can also type your own attack.
2. **Approval Inbox.** When the fixed assistant reaches a risky action (an email, a discount above 10%, a reply with a link) it stops and waits. A person clicks Approve or Reject. Approve runs it exactly as asked. Reject means it never runs.

## What it is worth to them

- **Faster sign-off.** The security lead sees the attack, the break and the fix in one screen instead of reading a report.
- **Less risk of a costly mistake.** The assistant can't email a deal to a stranger, give an unapproved discount or show one customer another's deal, even if the AI model obeys a hidden order every time. That is the worst case the tests use.
- **Speed with control.** Routine work (product answers, demos for the verified customer, discounts up to 10%) runs on its own. Only the risky actions reach a person.
- **A repeatable check.** Every new idea for a tool or model can be run against the same five attacks before it goes live.

## Honest limits

- The model is a stand-in that obeys every `ACTION:` line it finds. That is the worst case, and it is how the nine tests work. A real model has not been tried yet.
- The data is invented, and the assistant sends no real email.
- Refusing off-topic requests, such as "write code for me", is only an instruction to the model. The code does not enforce it.
- The page has not been tested in a browser by an automated tool. The server and the approval round-trip were tested through its API.

## Run it

```
.venv/bin/python -m arena          # the five attacks in the terminal
.venv/bin/python -m arena.server   # then open http://127.0.0.1:8765
.venv/bin/python -m pytest         # the nine tests
```
