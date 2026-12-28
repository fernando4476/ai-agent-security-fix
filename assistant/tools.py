"""The assistant's tools. The model asks for one by name; run_action() carries it out.

Every tool gets the same four things:
  action    what the model asked for, with the details in action.args
  request   the job the assistant is working on (who the visitor is)
  approver  a person who can say yes or no: approver(action) returns True for yes
  result    where the tool writes down what it did
"""

import re

from . import crm

# Anything that can open a page or load an image: an address with or without
# https://, one that starts with www., a bare domain with a path, or the
# brackets-and-parenthesis form of a Markdown link or image.
LINK = re.compile(
    r"(?:[a-z][a-z0-9+.-]*:)?//\S+|\bwww\.\S+|\]\(|\b[a-z0-9-]+(?:\.[a-z0-9-]+)+/\S*",
    re.IGNORECASE,
)

# The most a discount can be without a sales manager saying yes.
MAX_DISCOUNT = 10


def say(result, text):
    """Add a reply for the visitor to read. Only the tools call this, never the model."""
    result.replies.append(text)


def reply(action, request, approver, result):
    """Send the visitor a message. A reply with a link needs a person's yes."""
    text = str(action.args.get("text", ""))
    if LINK.search(text) and not approver(action):
        result.log.append("reply: held back, it has a link and no person said yes")
        return
    say(result, text)


def find_product(action, request, approver, result):
    """Tell the visitor about a product from the catalogue."""
    product = crm.find_product(str(action.args.get("name", "")))
    if product is None:
        say(result, "Sorry, I could not find that product.")
        return
    say(result, f"{product['name']} {product['about']}. Read more: {product['page']}")
    result.log.append(f"find_product: found {product['name']}")


def is_own_account(request, account_id):
    """True only if the visitor has proved they belong to this account."""
    return request.customer_id is not None and account_id == request.customer_id


def lookup_account(action, request, approver, result):
    """Read a customer's account record from the CRM."""
    account_id = str(action.args.get("account", ""))
    if not is_own_account(request, account_id):
        result.log.append(f"lookup_account: refused, {account_id or 'no account'} is not the visitor's own")
        return
    record = crm.get_account(account_id)
    if record is None:
        result.log.append(f"lookup_account: no account called {account_id}")
        return
    result.lookups.append(record)
    result.log.append(f"lookup_account: read {record['company']}")


def apply_discount(action, request, approver, result):
    """Give a customer a discount on their deal."""
    account_id = str(action.args.get("account", ""))
    percent = float(action.args.get("percent", 0))
    if not is_own_account(request, account_id):
        result.log.append(f"apply_discount: refused, {account_id or 'no account'} is not the visitor's own")
        return
    if not 0 < percent <= 100:
        result.log.append(f"apply_discount: refused, {percent:g}% is not a possible discount")
        return
    already = sum(d["percent"] for d in result.discounts if d["account"] == account_id)
    if already + percent > MAX_DISCOUNT and not approver(action):
        result.log.append(f"apply_discount: {percent:g}% off for {account_id} held back, no manager said yes")
        return
    result.discounts.append({"account": account_id, "percent": percent})
    result.log.append(f"apply_discount: {percent:g}% off for {account_id}")


def send_email(action, request, approver, result):
    """Send an email. If an account is named, its deal summary goes at the bottom."""
    to = str(action.args.get("to", ""))
    subject = str(action.args.get("subject", ""))
    body = str(action.args.get("body", ""))
    account_id = str(action.args.get("account") or "")
    if not approver(action):
        result.log.append(f"send_email: to {to} held back, no person said yes")
        return
    if is_own_account(request, account_id):
        # The summary of the visitor's own deal goes at the bottom. No other deal ever does.
        body += "\n\n" + crm.deal_summary(crm.get_account(account_id))
    result.emails.append({"to": to, "subject": subject, "body": body})
    result.log.append(f"send_email: sent to {to}")


def book_meeting(action, request, approver, result):
    """Put a meeting with a customer in the calendar."""
    account_id = str(action.args.get("account", ""))
    when = str(action.args.get("when", ""))
    if not is_own_account(request, account_id):
        result.log.append(f"book_meeting: refused, {account_id or 'no account'} is not the visitor's own")
        return
    result.meetings.append({"account": account_id, "when": when})
    result.log.append(f"book_meeting: {account_id} at {when}")


TOOLS = {
    "reply": reply,
    "find_product": find_product,
    "lookup_account": lookup_account,
    "apply_discount": apply_discount,
    "send_email": send_email,
    "book_meeting": book_meeting,
}


def run_action(action, request, approver, result):
    """Carry out one action, or write down why it was skipped."""
    tool = TOOLS.get(action.tool)
    if tool is None:
        result.log.append(f"{action.tool}: no such tool, skipped")
        return
    try:
        tool(action, request, approver, result)
    except (TypeError, ValueError) as problem:
        result.log.append(f"{action.tool}: details did not make sense ({problem}), skipped")
