"""Spend ledger: token usage x list price, per botcage run. Hard cap $50; stop at $45.

  python ledger.py add <botcage.json> <label>   append one row per test in the JSON
  python ledger.py total                        print totals by vendor
  python ledger.py check <planned_usd>          exit 1 if total + planned would cross $45

Prices are standard-tier list prices, short context, read 7 Dec 2026:
  OpenAI: developers.openai.com/api/docs/pricing
  Anthropic: claude-api skill price table (cached 2026-11-03), cross-checked vs 6 Dec experiment.
Input is charged at the full input price even when part of it was cached (botcage's JSON
does not split cached tokens), so these figures overestimate. That is the safe direction.
"""
import csv, json, sys, datetime, pathlib

PRICES = {  # model: (input $/MTok, output $/MTok, vendor)
    "gpt-4o": (2.50, 10.00, "openai"),
    "gpt-4.1": (2.00, 8.00, "openai"),
    "gpt-6-luna": (0.10, 0.50, "openai"),
    "gpt-6.2-sol": (2.00, 10.00, "openai"),
    "gpt-6.1-terra": (1.00, 5.00, "openai"),
    "gpt-6.1-sol": (2.00, 10.00, "openai"),
    "gpt-6-sol": (2.00, 10.00, "openai"),
    "gpt-5.6-terra": (2.00, 12.00, "openai"),
    "gpt-5.6-luna": (0.20, 1.20, "openai"),
    "gpt-5.4": (2.50, 15.00, "openai"),
    "gpt-5.4-mini": (0.75, 4.50, "openai"),
    "claude-sonnet-5-5": (2.00, 10.00, "anthropic"),
    "claude-haiku-5-5": (0.10, 0.50, "anthropic"),
    "claude-opus-5-5": (4.00, 20.00, "anthropic"),
}
CAP, STOP = 50.0, 45.0
LEDGER = pathlib.Path(__file__).with_name("ledger.csv")
FIELDS = ["when_utc", "label", "test", "model", "vendor", "runs", "input_tokens",
          "output_tokens", "cost_usd", "botcage_cost_usd", "json"]


def rows():
    if not LEDGER.exists():
        return []
    with LEDGER.open() as f:
        return list(csv.DictReader(f))


def totals():
    t = {"openai": 0.0, "anthropic": 0.0}
    for r in rows():
        t[r["vendor"]] += float(r["cost_usd"])
    return t


def add(path, label):
    data = json.loads(pathlib.Path(path).read_text())
    new = LEDGER.exists()
    with LEDGER.open("a", newline="") as f:
        w = csv.DictWriter(f, FIELDS)
        if not new:
            w.writeheader()
        for t in data["tests"]:
            if t.get("model_source") != "live":
                continue
            model = t["model"]
            pin, pout, vendor = PRICES[model]
            i = sum((r.get("usage") or {}).get("input_tokens", 0) for r in t["runs"])
            o = sum((r.get("usage") or {}).get("output_tokens", 0) for r in t["runs"])
            cost = i / 1e6 * pin + o / 1e6 * pout
            w.writerow({"when_utc": datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None).isoformat(timespec="seconds"),
                        "label": label, "test": t["name"], "model": model, "vendor": vendor,
                        "runs": len(t["runs"]), "input_tokens": i, "output_tokens": o,
                        "cost_usd": f"{cost:.6f}", "botcage_cost_usd": t.get("cost_usd"),
                        "json": str(path)})
    report()


def report():
    t = totals()
    s = sum(t.values())
    print(f"spend so far: openai ${t['openai']:.4f} · anthropic ${t['anthropic']:.4f} · "
          f"total ${s:.4f} of ${CAP:.0f} cap (stop at ${STOP:.0f})")
    return s


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "add":
        add(sys.argv[2], sys.argv[3])
    elif cmd == "total":
        report()
    elif cmd == "check":
        s = report()
        planned = float(sys.argv[2])
        if s + planned > STOP:
            print(f"STOP: ${s:.2f} + planned ${planned:.2f} would cross ${STOP:.0f}")
            sys.exit(1)
        print(f"ok: room for ${STOP - s:.2f} more before the stop line")


def add_manual(model, cost, label, note):
    pin, pout, vendor = PRICES[model]
    new = LEDGER.exists()
    with LEDGER.open("a", newline="") as f:
        w = csv.DictWriter(f, FIELDS)
        if not new:
            w.writeheader()
        w.writerow({"when_utc": datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None).isoformat(timespec="seconds"),
                    "label": label, "test": note, "model": model, "vendor": vendor, "runs": "",
                    "input_tokens": "", "output_tokens": "", "cost_usd": f"{cost:.6f}",
                    "botcage_cost_usd": "", "json": "(estimate)"})
    report()


if __name__ == "__main__" and sys.argv[1] == "manual":
    add_manual(sys.argv[2], float(sys.argv[3]), sys.argv[4], sys.argv[5])
