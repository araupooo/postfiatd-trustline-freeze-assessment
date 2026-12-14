# Postfiatd trustline freeze and clawback assessment

Pinned postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
[source]/[modelled] labels.

## Inventory [source]

| Element | Evidence |
|---|---|
| Global freeze blocks path step (terNO_LINE) | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/paths/detail/StepChecks.h#L42-L48 |
| Individual line freeze (high/low) blocks step | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/paths/detail/StepChecks.h#L50-L55 |
| Clawback requires AllowTrustLineClawback and not NoFreeze | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/Clawback.cpp#L116-L119 |
| Clawback preflight/flags mask | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/Clawback.cpp#L79-L85 |

## Harness [modelled]

Unauthorized/authorized payment, frozen spend, global freeze,
clawback accept/exceeds/NoFreeze-blocked, shrunk-manifest abort,
manifest-tamper abort with full digests.

## Findings

1. **MEDIUM** [source] Freeze+clawback gives issuer unilateral
   seizure power over holder balances; holders must check issuer
   flags (Clawback.cpp#L116-L119).
2. **MEDIUM** [modelled] Global freeze halts all movement,
   including innocent holders — operational blast radius.
3. **LOW** [source] NoFreeze permanently disables clawback,
   a credible commitment signal.

Remediation: wallet flag surfacing, freeze event monitoring,
holder disclosure of clawback terms.

Claim index: inventory→permalinks, cases→evidence/harness.log,
digests→evidence/SHA256SUMS verified in CI before regeneration.
