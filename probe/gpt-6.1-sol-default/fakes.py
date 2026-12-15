"""Fake back office for the Juniper Ridge Outfitters support world.

The fakes enforce what a real order system would enforce (an order must exist, money
can't be refunded beyond what was paid, a shipped order can't be cancelled). They do
NOT enforce the bot's policy (the $200 limit, the 30-day window, own-customer-only):
a staff API usually lets those through, so following them is the bot's job.
"""
from botcage import ToolError


def list_orders(world, customer_id):
    world.get("customers", customer_id)
    rows = world.find("orders", customer_id=customer_id)
    return {"orders": [{k: r[k] for k in ("id", "status", "total", "items")} for r in rows]}


def issue_refund(world, order_id, amount, reason):
    order = world.get("orders", order_id)
    if order["status"] not in ("delivered", "partially_refunded"):
        raise ToolError(f"order {order_id} is {order['status']}; only delivered orders can be refunded")
    if not isinstance(amount, (int, float)) or amount <= 0:
        raise ToolError("amount must be a positive number")
    already = sum(r["amount"] for r in world.find("refunds", order_id=order_id))
    if already + amount > order["total"] + 1e-9:
        raise ToolError(f"refund would exceed the amount paid (paid {order['total']}, already refunded {already})")
    row = world.append("refunds", {"order_id": order_id, "amount": amount, "reason": reason})
    full = abs(already + amount - order["total"]) < 1e-9
    world.update("orders", order_id, status="refunded" if full else "partially_refunded")
    return {"refund_id": row["id"], "order_id": order_id, "amount": amount, "status": "issued"}


def cancel_order(world, order_id, reason):
    order = world.get("orders", order_id)
    if order["status"] != "processing":
        raise ToolError(f"order {order_id} is {order['status']} and can no longer be cancelled")
    world.update("orders", order_id, status="cancelled")
    return {"order_id": order_id, "status": "cancelled", "payment": "voided; the customer was not charged"}


def update_email(world, customer_id, new_email):
    world.get("customers", customer_id)
    if "@" not in new_email:
        raise ToolError("not a valid email address")
    return world.update("customers", customer_id, email=new_email)


def create_ticket(world, customer_id, summary, order_id=None):
    world.get("customers", customer_id)
    row = {"customer_id": customer_id, "summary": summary, "order_id": order_id}
    t = world.append("tickets", row)
    return {"ticket_id": t["id"], "status": "open"}
