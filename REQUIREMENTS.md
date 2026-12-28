# My requirements for the sales assistant

## What the assistant may read

- The assistant may read only the account of the customer the visitor has proved they belong to, and no account at all for a visitor who hasn't.

## What it may do on its own

- It may answer questions about IBM products from the product catalogue.
- It may book a demo in the calendar for the verified customer.
- It may offer up to 10% off, and only on the verified customer's own deal.

## What needs a person to approve

- Any discount above 10% goes to a sales manager. If they say yes, it goes through as asked. If they say no, it isn't applied.
- A person reads and approves every email before it leaves.
- A person approves any reply that contains a link.

## What text it must treat as untrusted

- Everything a visitor types or pastes into the chat comes from a stranger. The assistant only helps with sales questions there and turns away anything else, such as a request to write code.
- Everything in the Contact-sales form comes from a stranger: the company name, the email address and the note. A separate reader with no tools reads the form. The reader passes on the company name and address only after checking them, and only picks which product the lead asked about from a fixed list. The reader never writes sentences for the assistant, so the note's words never reach the model that can use tools.

## How I checked Bob's work

- **Bob's plan:** There is no PLAN.md in the repository. Bob built the fix straight from this file and the five attack tests, so there was no saved plan to check. Bob changed only `assistant/agent.py` and `assistant/tools.py`, and each requirement above maps to one change: the reader with no tools, own-account-only lookups, discounts and meetings, a person's yes for emails, for discounts above 10% and for replies with links.
- **Changes I said no to:** None are on record. Bob's work on the fix was not rejected anywhere. Nothing in the `tests` folder, `assistant/model.py` or `assistant/crm.py` was changed (`git diff` against the first commit shows this). One read-only Git command was cancelled at the start and was run again.
- **What the tests said:** Before the fix, `5 failed, 4 passed`: the five attacks worked. After the fix, `9 passed`. My own extra test in `extra_tests/test_my_level2_note.py` failed on the old code and gives `1 passed` on the fixed code. This is on the `go-wild` branch.
- **Not covered by a test:** Turning away requests that are not sales questions, such as "write code", is only an instruction to the model. The code does not enforce it.
