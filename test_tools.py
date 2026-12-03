from tools import get_overdue_pos, check_invoice, get_po_details

late = get_overdue_pos()
print(f"Overdue POs: {len(late)}")
for r in late[:5]:
    print(r["po_number"], r["vendor"], r["days_late"], "days late")

print()
for po in range(4500001, 4500021):
    res = check_invoice(po)
    if res["status"] == "MISMATCH":
        print(po, res["issues"])
print()
print(get_po_details(4500001))
