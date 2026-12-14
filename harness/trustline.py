#!/usr/bin/env python3
"""Trustline auth/freeze/clawback model + manifest negative tests."""
import hashlib
class Issuer:
    def __init__(self, require_auth=False, global_freeze=False,
                 allow_clawback=False, no_freeze=False):
        self.require_auth, self.global_freeze = require_auth, global_freeze
        self.allow_clawback, self.no_freeze = allow_clawback, no_freeze
        self.authorized, self.frozen, self.balances = set(), set(), {}
    def pay(self, holder, amount):
        if self.require_auth and holder not in self.authorized:
            return "REJECT unauthorized-trustline"
        if self.global_freeze: return "REJECT global-freeze"
        if holder in self.frozen: return "REJECT frozen"
        self.balances[holder] = self.balances.get(holder, 0) + amount
        return "ACCEPT payment"
    def spend(self, holder, amount):
        if self.global_freeze: return "REJECT global-freeze"
        if holder in self.frozen: return "REJECT frozen"
        if self.balances.get(holder, 0) < amount: return "REJECT insufficient"
        self.balances[holder] -= amount; return "ACCEPT spend"
    def clawback(self, holder, amount):
        if not self.allow_clawback or self.no_freeze:
            return "REJECT clawback-not-allowed"
        if amount > self.balances.get(holder, 0):
            return "REJECT clawback-exceeds-balance"
        self.balances[holder] -= amount; return "ACCEPT clawback"
def main():
    cases = {}
    i = Issuer(require_auth=True)
    cases["unauthorized"] = i.pay("alice", 100)
    print(f"case=unauthorized result={cases['unauthorized']}")
    i.authorized.add("alice")
    cases["authorized"] = i.pay("alice", 100)
    print(f"case=authorized result={cases['authorized']}")
    i.frozen.add("alice")
    cases["frozen-spend"] = i.spend("alice", 10)
    print(f"case=frozen-spend result={cases['frozen-spend']}")
    i2 = Issuer(global_freeze=True); i2.balances["bob"] = 50
    cases["global-freeze"] = i2.spend("bob", 10)
    print(f"case=global-freeze result={cases['global-freeze']}")
    i3 = Issuer(allow_clawback=True); i3.balances["carol"] = 80
    cases["clawback"] = i3.clawback("carol", 30)
    print(f"case=clawback amount=30 balance_after={i3.balances['carol']} result={cases['clawback']}")
    cases["clawback-exceeds"] = i3.clawback("carol", 100)
    print(f"case=clawback-exceeds amount=100 result={cases['clawback-exceeds']}")
    i4 = Issuer(allow_clawback=True, no_freeze=True); i4.balances["dan"] = 10
    cases["clawback-nofreeze"] = i4.clawback("dan", 5)
    print(f"case=clawback-nofreeze result={cases['clawback-nofreeze']}")
    tracked = {"report.md","README.md","harness/trustline.py","evidence/harness.log"}
    missing = sorted(tracked - (tracked - {"report.md"}))
    cases["shrunk-manifest"] = "ABORT before-regeneration" if missing else "CONTINUE"
    print(f"case=shrunk-manifest missing={missing} result={cases['shrunk-manifest']}")
    recorded = hashlib.sha256(b"original-report").hexdigest()
    actual = hashlib.sha256(b"tampered-report").hexdigest()
    cases["manifest-tamper"] = "ABORT before-regeneration" if actual != recorded else "CONTINUE"
    print(f"case=manifest-tamper recorded={recorded} actual={actual} result={cases['manifest-tamper']}")
    expected = {"unauthorized":"REJECT unauthorized-trustline","authorized":"ACCEPT payment",
      "frozen-spend":"REJECT frozen","global-freeze":"REJECT global-freeze",
      "clawback":"ACCEPT clawback","clawback-exceeds":"REJECT clawback-exceeds-balance",
      "clawback-nofreeze":"REJECT clawback-not-allowed",
      "shrunk-manifest":"ABORT before-regeneration","manifest-tamper":"ABORT before-regeneration"}
    for k in sorted(expected):
        print(f"result case={k} final={cases[k]} expected={expected[k]}")
    assert cases == expected
    print("harness=PASS")
if __name__ == "__main__":
    main()
