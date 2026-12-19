import argparse
import json
import random
import re
from pathlib import Path

INSTRUCTION = (
    "Extract this catalog page into JSON with keys vendor, parents and unmatched. "
    "parents: list of {parent_name, category, skus: [{sku, attributes}]}. "
    "Group size/color/pack variants of one product under one parent. "
    "unmatched: standalone products with no variants, as {sku, name, category}. "
    "Return JSON only."
)

VENDORS = [
    "Harlow Supply Co.", "Brightmoor Distributors", "Pinecrest Wholesale", "Orrin & Vale",
    "Tidewater Trading", "Kestrel Industrial", "Maple Row Group", "Northgate Commercial",
    "Calder Brothers", "Summit Ridge Supply",
]

FAMILIES = [
    dict(category="Drinkware", prefix="MG", names=["Stoneware Coffee Mug", "Diner Mug", "Classic Latte Mug", "Bistro Cup"],
         axes=dict(size=["8 oz", "10 oz", "12 oz", "16 oz"], color=["White", "Navy", "Sage", "Black"]), pack=["6/cs", "12/cs", "24/cs"]),
    dict(category="Tableware", prefix="DP", names=["Round Dinner Plate", "Coupe Salad Plate", "Rimmed Pasta Bowl", "Square Appetizer Plate"],
         axes=dict(size=["6 in", "7.5 in", "9 in", "10.5 in", "12 in"], color=["White", "Ivory", "Slate"]), pack=["12/cs", "24/cs"]),
    dict(category="Fasteners", prefix="HX", names=["Hex Head Bolt", "Carriage Bolt", "Flange Bolt", "Socket Cap Screw"],
         axes=dict(size=["1/4 in", "3/8 in", "1/2 in", "5/8 in", "3/4 in"], finish=["Zinc", "Black Oxide", "Stainless"]), pack=["100/bx", "250/bx", "500/bx"]),
    dict(category="Fabrics", prefix="FB", names=["Cotton Duck Canvas", "Poly Blend Drape", "Linen Look Upholstery", "Blackout Lining"],
         axes=dict(width=["48 in", "54 in", "60 in", "108 in"], color=["Natural", "Charcoal", "Ruby", "Teal", "Cream"]), pack=["bolt", "10 yd roll", "25 yd roll"]),
    dict(category="Lighting", prefix="LT", names=["LED A19 Bulb", "LED Tube Light", "Recessed Downlight", "Edison Filament Bulb"],
         axes=dict(wattage=["6W", "9W", "12W", "15W"], temperature=["2700K", "3000K", "4000K", "5000K"]), pack=["4/pk", "6/pk", "12/pk"]),
    dict(category="Cleaning Chemicals", prefix="CL", names=["Multi-Surface Cleaner", "Floor Degreaser", "Glass Cleaner Concentrate", "Disinfectant Spray"],
         axes=dict(size=["16 oz", "32 oz", "1 gal", "5 gal"], scent=["Citrus", "Fresh Linen", "Unscented"]), pack=["12/cs", "4/cs", "2/cs"]),
    dict(category="Hand Tools", prefix="HT", names=["Claw Hammer", "Adjustable Wrench", "Locking Pliers", "Combination Wrench Set"],
         axes=dict(size=["8 in", "10 in", "12 in", "16 in"], grip=["Rubber", "Fiberglass", "Steel"]), pack=["each", "6/cs"]),
    dict(category="Electrical", prefix="EL", names=["Romex Cable", "THHN Wire", "Extension Cord", "Coaxial Cable"],
         axes=dict(gauge=["14 AWG", "12 AWG", "10 AWG", "8 AWG"], length=["25 ft", "50 ft", "100 ft", "250 ft"]), pack=["spool", "coil"]),
    dict(category="Packaging", prefix="PK", names=["Corrugated Shipping Box", "Poly Mailer", "Bubble Wrap Roll", "Kraft Paper Roll"],
         axes=dict(size=["6x6x6 in", "10x8x4 in", "12x12x8 in", "18x14x10 in"], material=["Kraft", "White", "Heavy Duty"]), pack=["25/bd", "50/bd", "100/bd"]),
    dict(category="Cutlery", prefix="CT", names=["Dinner Fork", "Teaspoon", "Steak Knife", "Soup Spoon"],
         axes=dict(finish=["Satin", "Mirror", "Black PVD"], weight=["Light", "Medium", "Heavy"]), pack=["12/dz", "24/dz"]),
    dict(category="Paint", prefix="PN", names=["Interior Latex Paint", "Exterior Satin Paint", "Primer Sealer", "Enamel Spray Paint"],
         axes=dict(size=["1 qt", "1 gal", "5 gal"], color=["Eggshell White", "Storm Gray", "Barn Red", "Forest Green"]), pack=["each", "2/cs"]),
    dict(category="Furniture Hardware", prefix="FH", names=["Cabinet Pull", "Drawer Slide", "Concealed Hinge", "Caster Wheel"],
         axes=dict(size=["3 in", "4 in", "6 in", "8 in"], finish=["Brushed Nickel", "Matte Black", "Brass"]), pack=["10/pk", "25/pk"]),
    dict(category="Garden", prefix="GD", names=["Terracotta Planter", "Resin Window Box", "Fabric Grow Bag", "Ceramic Pot"],
         axes=dict(size=["4 in", "6 in", "8 in", "12 in"], color=["Terracotta", "Charcoal", "Cream"]), pack=["6/cs", "12/cs"]),
    dict(category="Safety Gear", prefix="SG", names=["Nitrile Work Gloves", "Safety Glasses", "Hard Hat", "Hi-Vis Vest"],
         axes=dict(size=["S", "M", "L", "XL"], color=["Orange", "Yellow", "Lime"]), pack=["12/bx", "100/bx", "each"]),
]

UNSEEN_COUNT = 3

STANDALONES = [
    ("Bar Towel Rack", "Kitchen Accessories", "BT"), ("Wall Mounted Menu Holder", "Front of House", "MH"),
    ("Digital Probe Thermometer", "Kitchen Accessories", "TH"), ("Heavy Duty Staple Gun", "Hand Tools", "SP"),
    ("Pallet Jack Scale", "Warehouse", "PJ"), ("Magnetic Parts Tray", "Hand Tools", "MT"),
    ("Cordless Label Printer", "Office", "LP"), ("Rolling Utility Cart", "Warehouse", "UC"),
    ("Emergency Eyewash Station", "Safety Gear", "EW"), ("Wire Shelving Unit", "Storage", "WS"),
    ("Soap Dispenser Bracket", "Restroom", "SD"), ("Folding Step Stool", "Warehouse", "FS"),
    ("Industrial Fan Guard", "Electrical", "FG"), ("Chalkboard Easel Sign", "Front of House", "ES"),
]

TRAIN_LAYOUTS = ["table", "columns", "bullets", "inline"]
TEST_ONLY_LAYOUTS = ["markdown", "matrix"]


def code(value):
    return re.sub(r"[^A-Z0-9]", "", value.upper())[:4]


def make_variants(rng, fam, used):
    axis_names = list(fam["axes"].keys())
    a1, a2 = axis_names
    v1, v2 = fam["axes"][a1], fam["axes"][a2]
    mode = rng.choice(["one", "grid", "subset"])
    if mode == "one":
        combos = [(x, rng.choice(v2)) for x in rng.sample(v1, rng.randint(2, min(4, len(v1))))]
        fixed = rng.choice(v2)
        combos = [(x, fixed) for x, _ in combos]
    elif mode == "grid":
        xs = rng.sample(v1, rng.randint(2, min(3, len(v1))))
        ys = rng.sample(v2, rng.randint(2, min(3, len(v2))))
        combos = [(x, y) for x in xs for y in ys]
    else:
        allc = [(x, y) for x in v1 for y in v2]
        combos = rng.sample(allc, rng.randint(3, min(7, len(allc))))
    pack = rng.choice(fam["pack"])
    style = rng.choice([0, 1, 2])
    base = rng.randint(1000, 9000)
    variants = []
    for i, (x, y) in enumerate(combos):
        for _ in range(50):
            if style == 0:
                sku = f"{fam['prefix']}{base + i * rng.choice([1, 2, 5]) + rng.randint(0, 3)}"
            elif style == 1:
                sku = f"{fam['prefix']}-{code(x)}-{code(y)}"
            else:
                sku = str(rng.randint(100000, 999999))
            if sku not in used:
                break
            base += 7
        used.add(sku)
        variants.append(dict(sku=sku, attributes={a1: x, a2: y, "pack": pack}))
    return variants, mode, (a1, a2)


def make_parent(rng, fam, used):
    variants, mode, axes = make_variants(rng, fam, used)
    return dict(parent_name=rng.choice(fam["names"]), category=fam["category"], axes=axes, mode=mode, variants=variants)


def make_standalone(rng, used):
    name, category, prefix = rng.choice(STANDALONES)
    while True:
        sku = f"{prefix}{rng.randint(100, 99999)}"
        if sku not in used:
            used.add(sku)
            return dict(sku=sku, name=name, category=category)


def price(rng):
    return f"${rng.uniform(1, 95):.2f}"


def render_table(rng, p):
    a1, a2 = p["axes"]
    lines = [p["category"].upper(), p["parent_name"], f"ITEM # | DESCRIPTION | {a1.upper()} | {a2.upper()} | PACK | PRICE"]
    for v in p["variants"]:
        at = v["attributes"]
        lines.append(f"{v['sku']} | {p['parent_name']} | {at[a1]} | {at[a2]} | {at['pack']} | {price(rng)}")
    return lines


def render_columns(rng, p):
    a1, a2 = p["axes"]
    lines = [p["parent_name"].upper(), f"Category: {p['category']}"]
    if rng.random() < 0.6:
        lines.append(f"{'Item No.':<14}{a1.title():<12}{a2.title():<16}{'Pack':<10}Price")
    for v in p["variants"]:
        at = v["attributes"]
        lines.append(f"{v['sku']:<14}{at[a1]:<12}{at[a2]:<16}{at['pack']:<10}{price(rng)}")
    return lines


def render_bullets(rng, p):
    a1, a2 = p["axes"]
    lines = [f"{p['category']}", f"{p['parent_name']}"]
    for v in p["variants"]:
        at = v["attributes"]
        lines.append(f"\u2022 SKU {v['sku']} \u2014 {at[a1]}, {at[a2]}, {at['pack']} ({price(rng)})")
    return lines


def render_inline(rng, p):
    a1, a2 = p["axes"]
    parts = [f"{v['attributes'][a1]} {v['attributes'][a2]} (item no. {v['sku']})" for v in p["variants"]]
    pack = p["variants"][0]["attributes"]["pack"]
    return [
        f"{p['category']} / {p['parent_name']}",
        f"Our {p['parent_name']} comes in: " + "; ".join(parts) + f". Packed {pack}. From {price(rng)}.",
    ]


def render_markdown(rng, p):
    a1, a2 = p["axes"]
    lines = [f"### {p['parent_name']}", f"*{p['category']}*"]
    for v in p["variants"]:
        at = v["attributes"]
        lines.append(f"- `{v['sku']}` \u00b7 {at[a1]} \u00b7 {at[a2]} \u00b7 {at['pack']}")
    return lines


def is_grid(p):
    a1, a2 = p["axes"]
    xs = {v["attributes"][a1] for v in p["variants"]}
    ys = {v["attributes"][a2] for v in p["variants"]}
    combos = {(v["attributes"][a1], v["attributes"][a2]) for v in p["variants"]}
    return len(xs) > 1 and len(ys) > 1 and len(combos) == len(xs) * len(ys)


def render_matrix(rng, p):
    if not is_grid(p):
        return render_markdown(rng, p)
    a1, a2 = p["axes"]
    xs = list(dict.fromkeys(v["attributes"][a1] for v in p["variants"]))
    ys = list(dict.fromkeys(v["attributes"][a2] for v in p["variants"]))
    cell = {(v["attributes"][a1], v["attributes"][a2]): v["sku"] for v in p["variants"]}
    pack = p["variants"][0]["attributes"]["pack"]
    lines = [p["category"].upper(), p["parent_name"], f"{a1.title()} / {a2.title()} | " + " | ".join(ys)]
    for x in xs:
        lines.append(f"{x} | " + " | ".join(cell[(x, y)] for y in ys))
    lines.append(f"All sizes packed {pack}")
    return lines


RENDERERS = dict(table=render_table, columns=render_columns, bullets=render_bullets,
                 inline=render_inline, markdown=render_markdown, matrix=render_matrix)

FOOTERS = [
    "Prices subject to change without notice.", "Minimum order applies. Freight additional.",
    "See page 2 for terms and conditions.", "Call 1-800-555-0142 for volume pricing.", "",
]


def add_noise(rng, lines, skus):
    out = []
    for line in lines:
        has_sku = any(s in line for s in skus)
        if has_sku:
            if rng.random() < 0.15:
                line = line.replace(" ", "  ", 1)
        else:
            chars = list(line)
            for i, c in enumerate(chars):
                if c == "O" and rng.random() < 0.03:
                    chars[i] = "0"
                elif c == "l" and rng.random() < 0.02:
                    chars[i] = "1"
            line = "".join(chars)
        out.append(line)
        if rng.random() < 0.07:
            out.append("")
    return out


def build_page(rng, layouts, families, unseen_pool, unseen_rate):
    used = set()
    vendor = rng.choice(VENDORS)
    layout = rng.choice(layouts)
    n_parents = rng.randint(1, 3)
    parents, unseen = [], False
    for _ in range(n_parents):
        if unseen_pool and rng.random() < unseen_rate:
            fam, unseen = rng.choice(unseen_pool), True
        else:
            fam = rng.choice(families)
        parents.append(make_parent(rng, fam, used))
    standalones = [make_standalone(rng, used) for _ in range(rng.choice([0, 0, 1, 2, 3]))]
    lines = [f"{vendor}  |  2026 Product Catalog"]
    for p in parents:
        lines.append("")
        lines.extend(RENDERERS[layout](rng, p))
    if standalones:
        lines += ["", "SPECIALTY ITEMS", "ITEM # | DESCRIPTION | PRICE"]
        lines += [f"{s['sku']} | {s['name']} | {price(rng)}" for s in standalones]
    lines += ["", rng.choice(FOOTERS), f"Page {rng.randint(2, 340)}"]
    all_skus = {v["sku"] for p in parents for v in p["variants"]} | {s["sku"] for s in standalones}
    text = "\n".join(add_noise(rng, lines, all_skus)).strip()
    target = dict(
        vendor=vendor,
        parents=[dict(parent_name=p["parent_name"], category=p["category"],
                      skus=[dict(sku=v["sku"], attributes=v["attributes"]) for v in p["variants"]]) for p in parents],
        unmatched=[dict(sku=s["sku"], name=s["name"], category=s["category"]) for s in standalones],
    )
    meta = dict(layout=layout, unseen_family=unseen, n_parents=len(parents),
                n_skus=len(all_skus), n_unmatched=len(standalones))
    return text, target, meta


def generate(rng, n, layouts, families, unseen_pool, unseen_rate, seen_texts, prefix):
    rows = []
    while len(rows) < n:
        text, target, meta = build_page(rng, layouts, families, unseen_pool, unseen_rate)
        if text in seen_texts:
            continue
        seen_texts.add(text)
        meta["unseen_layout"] = meta["layout"] in TEST_ONLY_LAYOUTS
        rows.append(dict(id=f"{prefix}-{len(rows):05d}", instruction=INSTRUCTION, input=text,
                         output=json.dumps(target, ensure_ascii=False, separators=(",", ":")), meta=meta))
    return rows


def write(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", type=int, default=2000)
    ap.add_argument("--val", type=int, default=100)
    ap.add_argument("--test", type=int, default=200)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", default="data")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    seen_fams, unseen_fams = FAMILIES[:-UNSEEN_COUNT], FAMILIES[-UNSEEN_COUNT:]
    seen_texts = set()
    train = generate(rng, a.train, TRAIN_LAYOUTS, seen_fams, [], 0.0, seen_texts, "train")
    val = generate(rng, a.val, TRAIN_LAYOUTS, seen_fams, [], 0.0, seen_texts, "val")
    test = generate(rng, a.test, TRAIN_LAYOUTS + TEST_ONLY_LAYOUTS, seen_fams, unseen_fams, 0.35, seen_texts, "test")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    write(out / "train.jsonl", train)
    write(out / "val.jsonl", val)
    write(out / "test.jsonl", test)
    print(len(train), len(val), len(test))


if __name__ == "__main__":
    main()
