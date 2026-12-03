import csv, random, datetime as dt

random.seed(7)
today = dt.date.today()
vendors = ["Nordtech GmbH", "Berlin Metall AG", "Alpha Packaging", "Spree Electronics", "Hansa Fasteners"]
materials = [("M-1001", "Steel bolts M8", 0.35), ("M-1002", "Cardboard box L", 1.20),
             ("M-1003", "Control board v2", 14.50), ("M-1004", "Aluminium sheet 2mm", 22.00),
             ("M-1005", "Packing tape", 2.10)]

pos, grs, invs = [], [], []
inv_no = 9000
for i in range(1, 21):
    po = 4500000 + i
    vendor = random.choice(vendors)
    mat, desc, price = random.choice(materials)
    qty = random.choice(range(100, 1001, 50))
    delivery = today + dt.timedelta(days=random.randint(-30, 20))
    pos.append([po, vendor, mat, desc, qty, price, delivery.isoformat()])

    past = delivery < today
    roll = random.random()
    received = 0
    if past:
        received = qty if roll < 0.6 else (qty // 2 if roll < 0.8 else 0)
    elif roll > 0.85:
        received = qty
    if received:
        grs.append([po, received, (delivery + dt.timedelta(days=random.randint(0, 3))).isoformat()])
    if received == qty:
        r = random.random()
        inv_no += 1
        if r < 0.70:
            invs.append([inv_no, po, qty, price])
        elif r < 0.85:
            invs.append([inv_no, po, qty, round(price * 1.08, 2)])
        else:
            invs.append([inv_no, po, qty + 50, price])

def write(name, header, rows):
    with open(name, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)

write("data/pos.csv", ["po_number", "vendor", "material", "description", "qty_ordered", "price", "delivery_date"], pos)
write("data/gr.csv", ["po_number", "qty_received", "gr_date"], grs)
write("data/invoices.csv", ["invoice_number", "po_number", "qty_invoiced", "invoice_price"], invs)
print("Created data/pos.csv, data/gr.csv, data/invoices.csv")
