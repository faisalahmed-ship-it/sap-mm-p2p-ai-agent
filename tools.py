import json
from datetime import date
import pandas as pd

PRICE_TOLERANCE = 0.02


def _load():
    pos = pd.read_csv("data/pos.csv", parse_dates=["delivery_date"])
    gr = pd.read_csv("data/gr.csv")
    inv = pd.read_csv("data/invoices.csv")
    received = gr.groupby("po_number", as_index=False)["qty_received"].sum()
    pos = pos.merge(received, on="po_number", how="left")
    pos["qty_received"] = pos["qty_received"].fillna(0).astype(int)
    return pos, inv


def get_overdue_pos():
    pos, _ = _load()
    today = pd.Timestamp(date.today())
    late = pos[(pos["delivery_date"] < today) & (pos["qty_received"] < pos["qty_ordered"])].copy()
    late["days_late"] = (today - late["delivery_date"]).dt.days
    late["delivery_date"] = late["delivery_date"].dt.strftime("%Y-%m-%d")
    late = late.sort_values("days_late", ascending=False)
    cols = ["po_number", "vendor", "description", "qty_ordered", "qty_received", "delivery_date", "days_late"]
    return late[cols].to_dict(orient="records")


def get_po_details(po_number):
    pos, _ = _load()
    row = pos[pos["po_number"] == int(po_number)]
    if row.empty:
        return {"error": f"PO {po_number} not found"}
    row = row.iloc[0].to_dict()
    row["delivery_date"] = row["delivery_date"].strftime("%Y-%m-%d")
    return row


def check_invoice(po_number):
    pos, inv = _load()
    po = pos[pos["po_number"] == int(po_number)]
    if po.empty:
        return {"error": f"PO {po_number} not found"}
    po = po.iloc[0]
    rows = inv[inv["po_number"] == int(po_number)]
    if rows.empty:
        return {"po_number": int(po_number), "status": "NO_INVOICE", "issues": []}
    issues = []
    for _, r in rows.iterrows():
        diff = (r["invoice_price"] - po["price"]) / po["price"]
        if abs(diff) > PRICE_TOLERANCE:
            issues.append(f"Invoice {int(r['invoice_number'])}: price {r['invoice_price']} vs PO price {po['price']} ({diff:+.1%})")
        if r["qty_invoiced"] > po["qty_received"]:
            issues.append(f"Invoice {int(r['invoice_number'])}: quantity invoiced {int(r['qty_invoiced'])} is more than received {int(po['qty_received'])}")
    return {"po_number": int(po_number), "status": "MISMATCH" if issues else "OK", "issues": issues}


FUNCTIONS = {
    "get_overdue_pos": get_overdue_pos,
    "get_po_details": get_po_details,
    "check_invoice": check_invoice,
}

TOOL_SCHEMAS = [
    {"name": "get_overdue_pos",
     "description": "List purchase orders whose delivery date has passed and that are not fully received. Sorted by days late.",
     "input_schema": {"type": "object", "properties": {}}},
    {"name": "get_po_details",
     "description": "Get details of one purchase order: vendor, material, quantity, price, delivery date, quantity received.",
     "input_schema": {"type": "object",
                      "properties": {"po_number": {"type": "integer", "description": "PO number, e.g. 4500007"}},
                      "required": ["po_number"]}},
    {"name": "check_invoice",
     "description": "Compare the invoice for a PO with the PO price and the goods receipt quantity. Returns OK, MISMATCH or NO_INVOICE.",
     "input_schema": {"type": "object",
                      "properties": {"po_number": {"type": "integer", "description": "PO number, e.g. 4500007"}},
                      "required": ["po_number"]}},
]


def run_tool(name, args):
    if name not in FUNCTIONS:
        return {"error": f"Unknown tool {name}"}
    try:
        return FUNCTIONS[name](**args)
    except Exception as e:
        return {"error": str(e)}
