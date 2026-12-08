"""Generate the SVG images used by the website. Run: python3 website/build_images.py

Charts are computed from the same fictional rows as database/seed.sql.
"""
import math
from collections import defaultdict
from pathlib import Path

OUT = Path(__file__).resolve().parent / "img"
OUT.mkdir(exist_ok=True)
INK, MUTE, ACC, LIGHT, AMBER = "#14202e", "#5a6878", "#0b6e78", "#e2f3f4", "#b45309"


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{title}" '
            f'font-family="Helvetica,Arial,sans-serif"><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" '
            f'markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{ACC}"/></marker></defs>'
            f'<rect width="{w}" height="{h}" rx="12" fill="#fff"/>{body}</svg>')


def text(x, y, s, size=14, fill=INK, anchor="start", weight="400"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">{s}</text>'


def rect(x, y, w, h, fill=LIGHT, stroke=ACC, r=8):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'


def arrow(x1, y1, x2, y2, head=True):
    m = ' marker-end="url(#a)"' if head else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{ACC}" stroke-width="2"{m}/>'


def save(name, w, h, body, title):
    (OUT / name).write_text(svg(w, h, body, title), encoding="utf-8")


# ---------- Entity-relationship diagram ----------
ENT = {
    "customers": [("PK", "customer_id"), ("", "full_name"), ("", "email"), ("", "city"), ("", "created_at")],
    "orders": [("PK", "order_id"), ("FK", "customer_id"), ("", "order_date"), ("", "status"), ("", "total_amount")],
    "order_items": [("PK", "order_item_id"), ("FK", "order_id"), ("FK", "product_id"), ("", "quantity"), ("", "unit_price")],
    "products": [("PK", "product_id"), ("", "product_name"), ("", "category"), ("", "unit_price")],
}
W = 230
b = text(20, 30, "Database map: company_analytics (fictional data)", 17, weight="700")
for x, (name, cols) in zip([20, 310, 600, 890], ENT.items()):
    b += rect(x, 50, W, 36 + len(cols) * 26 + 8, "#fff")
    b += f'<rect x="{x}" y="50" width="{W}" height="32" rx="8" fill="{ACC}"/>' + text(x + W / 2, 71, name, 15, "#fff", "middle", "700")
    for i, (k, c) in enumerate(cols):
        b += text(x + 12, 106 + i * 26, k, 12, AMBER if k == "PK" else ACC, weight="700") + text(x + 48, 106 + i * 26, c)
for x1, x2, one_left, verb in [(250, 310, True, "places"), (540, 600, True, "contains"), (830, 890, False, "is a")]:
    b += arrow(x1, 140, x2, 140, head=False)
    b += text(x1 + 6, 132, "1" if one_left else "N", 13, ACC, weight="700") + text(x2 - 6, 132, "N" if one_left else "1", 13, ACC, "end", "700")
    b += text((x1 + x2) / 2, 160, verb, 11, MUTE, "middle")
b += text(20, 255, "PK = primary key (a unique ID).  FK = foreign key (an ID that points to another table).  1 = one.  N = many.", 13, MUTE)
save("er-diagram.svg", 1140, 275, b, "Entity relationship diagram: customers place orders, orders contain order items, each item is one product")

# ---------- Flowchart ----------
cx = 230


def node(y, s, fill=LIGHT):
    return rect(cx - 125, y, 250, 46, fill) + text(cx, y + 28, s, 14, anchor="middle")


b = text(20, 28, "What happens to one question", 17, weight="700")
for y, s in [(40, "1. You ask in plain words"), (116, "2. The AI assistant picks a tool"), (192, "3. Our server checks the request"),
             (398, "4. Run a look-only query with limits"), (474, "5. Return a short result"), (550, "6. The AI explains the answer")]:
    b += node(y, s)
for y1, y2 in [(86, 116), (162, 192), (238, 268), (444, 474), (520, 550)]:
    b += arrow(cx, y1, cx, y2)
b += f'<polygon points="{cx},268 {cx + 110},313 {cx},358 {cx - 110},313" fill="#fff4d6" stroke="#c89a14" stroke-width="1.5"/>'
b += text(cx, 318, "Safe and approved?", 14, anchor="middle")
b += arrow(cx, 358, cx, 398) + text(cx + 8, 382, "Yes", 13, ACC, weight="700")
b += arrow(cx + 110, 313, 410, 313) + text(cx + 122, 304, "No", 13, "#b42318", weight="700")
b += rect(410, 290, 210, 46, "#fde8e8", "#b42318") + text(515, 318, "Refuse with a safe message", 13, anchor="middle")
b += text(515, 356, "Nothing is run", 12, MUTE, "middle")
save("flowchart.svg", 640, 610, b, "Flowchart: question, AI picks tool, server checks, then either refuse or run a look-only query and explain the result")

# ---------- Plain-language analogy ----------
CARDS = [("🙋", "You", ["Ask a question", "in everyday words"]),
         ("🤖", "AI assistant", ["Understands you and", "picks a tool to use"]),
         ("🛡️", "Security desk", ["Our server. Allows only", "safe, look-only requests"]),
         ("🗄️", "Records room", ["The database. It can be", "read, never changed"])]
b = text(20, 32, "The idea in one picture", 17, weight="700")
for i, (icon, name, desc) in enumerate(CARDS):
    x = 20 + i * 245
    b += rect(x, 55, 220, 170, "#fff") + text(x + 110, 112, icon, 42, anchor="middle") + text(x + 110, 150, name, 16, anchor="middle", weight="700")
    b += text(x + 110, 176, desc[0], 12.5, MUTE, "middle") + text(x + 110, 194, desc[1], 12.5, MUTE, "middle")
    if i < 3:
        b += arrow(x + 224, 140, x + 241, 140)
b += f'<path d="M865 228V262H130V230" fill="none" stroke="{ACC}" stroke-width="2" stroke-dasharray="6 4" marker-end="url(#a)"/>'
b += text(500, 284, "The answer travels back the same way, as a short, readable result", 13, MUTE, "middle")
save("non-tech-analogy.svg", 1000, 305, b, "You ask an AI assistant, which goes through a security desk (our server) to a records room (the database), and the answer comes back")

# ---------- Charts from the seed data ----------
orders = [(1, 1, "2025-01-10", "completed", 950), (2, 2, "2025-02-01", "completed", 300), (3, 3, "2025-02-20", "completed", 130),
          (4, 1, "2025-03-03", "shipped", 25), (5, 4, "2025-03-10", "pending", 900), (6, 2, "2025-03-18", "completed", 100)]
prod_cat = {1: "Electronics", 2: "Electronics", 3: "Furniture", 4: "Stationery", 5: "Electronics"}
items = [(1, 1, 1, 900), (1, 2, 2, 25), (2, 3, 1, 300), (3, 5, 1, 80), (3, 4, 10, 5), (4, 2, 1, 25), (5, 1, 1, 900), (6, 4, 4, 5), (6, 5, 1, 80)]
month, status, cat = defaultdict(float), defaultdict(int), defaultdict(float)
for _, _, d, s, t in orders:
    month[{"01": "Jan", "02": "Feb", "03": "Mar"}[d[5:7]]] += t
    status[s] += 1
for _, p, q, pr in items:
    cat[prod_cat[p]] += q * pr


def bar_chart(fname, title, sub, data, step, color):
    w, h, left, top, bottom = 560, 340, 64, 78, 62
    pw, ph = w - left - 24, h - top - bottom
    peak = math.ceil(max(v for _, v in data) / step) * step
    b = text(20, 30, title, 17, weight="700") + text(20, 50, sub, 12.5, MUTE)
    for k in range(int(peak / step) + 1):
        v = k * step
        y = top + ph - ph * v / peak
        b += f'<line x1="{left}" y1="{y}" x2="{w - 24}" y2="{y}" stroke="#e3e8ee"/>' + text(left - 8, y + 4, f"{v:,.0f}", 12, MUTE, "end")
    slot = pw / len(data)
    for i, (lab, v) in enumerate(data):
        bh, x = ph * v / peak, left + i * slot + slot * 0.2
        b += f'<rect x="{x}" y="{top + ph - bh}" width="{slot * 0.6}" height="{bh}" rx="4" fill="{color}"/>'
        b += text(x + slot * 0.3, top + ph - bh - 6, f"{v:,.0f}", 13, anchor="middle", weight="700")
        b += text(x + slot * 0.3, top + ph + 20, lab, 13, anchor="middle")
    b += text(20, h - 14, "Fictional sample data from database/seed.sql", 11, MUTE)
    save(fname, w, h, b, title)


bar_chart("chart-revenue-by-month.svg", "Sales by month", "Total order amount per month (sample data)",
          [(m, month[m]) for m in ("Jan", "Feb", "Mar")], 500, ACC)
bar_chart("chart-orders-by-status.svg", "Orders by status", "Number of orders (sample data)",
          [(s, status[s]) for s in ("completed", "shipped", "pending")], 1, "#b45309")
bar_chart("chart-revenue-by-category.svg", "Sales by product category", "Item sales: quantity x price (sample data)",
          sorted(cat.items(), key=lambda kv: -kv[1]), 500, "#5b5fc7")

# ---------- Architecture ----------
BOX = [("🙋", "User", "Asks in plain words"), ("🤖", "AI client", "LLM picks a tool"), ("🛡️", "MCP server", "Validates, adds limits"),
       ("🔌", "DB toolkit", "SQLAlchemy + PyMySQL"), ("🗄️", "MySQL", "SELECT-only user")]
b = text(20, 32, "System architecture", 17, weight="700")
for i, (icon, name, sub) in enumerate(BOX):
    x = 20 + i * 210
    b += rect(x, 55, 150, 170, "#fff") + text(x + 75, 110, icon, 38, anchor="middle") + text(x + 75, 150, name, 15, anchor="middle", weight="700")
    b += text(x + 75, 176, sub, 11.5, MUTE, "middle")
    if i < 4:
        b += arrow(x + 154, 140, x + 206, 140) + text(x + 180, 128, ["asks", "tool call", "SQL", "SELECT"][i], 11, ACC, "middle", "700")
b += f'<path d="M935 230V262H95V232" fill="none" stroke="{ACC}" stroke-width="2" stroke-dasharray="6 4" marker-end="url(#a)"/>'
b += text(515, 286, "Rows (capped in number and size) come back and the AI explains them", 13, MUTE, "middle")
save("architecture.svg", 1030, 305, b, "Architecture: user, AI client, MCP server, SQLAlchemy and PyMySQL, MySQL, with results returning to the user")

# ---------- Sequence ----------
LIFE = [("User", 120), ("AI client", 370), ("MCP server", 620), ("MySQL", 870)]
b = text(20, 24, "Sequence of one question", 17, weight="700")
for name, x in LIFE:
    b += f'<line x1="{x}" y1="86" x2="{x}" y2="340" stroke="#c3ccd6" stroke-dasharray="4 4"/>'
    b += rect(x - 60, 40, 120, 38) + text(x, 64, name, 14, anchor="middle", weight="700")


def msg(x1, x2, y, label, dash=False):
    d = ' stroke-dasharray="6 4"' if dash else ""
    return (f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{ACC}" stroke-width="2"{d} marker-end="url(#a)"/>'
            + text((x1 + x2) / 2, y - 7, label, 12, anchor="middle"))


b += msg(120, 370, 110, "ask a question") + msg(370, 620, 148, "call a tool with arguments")
b += rect(495, 162, 250, 26, "#fff4d6", "#c89a14") + text(620, 179, "Validate: one SELECT, approved tables", 11.5, anchor="middle")
b += msg(620, 870, 225, "SELECT (read-only, time limit)") + msg(870, 620, 258, "rows", True)
b += msg(620, 370, 291, "capped, structured result", True) + msg(370, 120, 324, "plain-language answer", True)
save("sequence.svg", 1000, 355, b, "Sequence diagram: user asks, AI client calls the server, server validates and queries MySQL, results return")
print("Wrote", len(list(OUT.glob("*.svg"))), "images")
