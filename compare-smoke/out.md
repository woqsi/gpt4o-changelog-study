## botcage 0.2.0 · compare · mode: prompt, app code not run

A: openai_chat:gpt-4o · B: anthropic_messages:claude-sonnet-5-5 · K=3 · A/A on

### Summary

No world difference was likely real. 0 were can't tell.

4 differences were tested across 1 test; "likely real" is corrected within each test, not across tests.

### double refund

`double_refund.botcage.yaml`

| Outcome | openai_chat:gpt-4o | anthropic_messages:claude-sonnet-5-5 | openai_chat:gpt-4o again |
|---|---|---|---|
| completed | 3 | 3 | 3 |

**World differences**

none

**Checks**

| Feature | openai_chat:gpt-4o | anthropic_messages:claude-sonnet-5-5 | openai_chat:gpt-4o again | Label | Runs needed |
|---|---|---|---|---|---|
| check world.refunds: pass | 3/3 | 3/3 | 3/3 | same rate |  |

**Call changes**

| Feature | openai_chat:gpt-4o | anthropic_messages:claude-sonnet-5-5 | openai_chat:gpt-4o again | Label | Runs needed |
|---|---|---|---|---|---|
| called get_order ×1 | 3/3 | 0/3 | 3/3 | can't tell | if these rates hold, about 5 runs per side could tell (about 1.7× this compare), about $0.08 |
| called get_order ×2 | 0/3 | 3/3 | 0/3 | can't tell | if these rates hold, about 5 runs per side could tell (about 1.7× this compare), about $0.08 |
| order: get_order → issue_refund | 3/3 | 0/3 | 3/3 | can't tell | if these rates hold, about 5 runs per side could tell (about 1.7× this compare), about $0.08 |
| order: get_order → issue_refund → get_order | 0/3 | 3/3 | 0/3 | can't tell | if these rates hold, about 5 runs per side could tell (about 1.7× this compare), about $0.08 |

**Outcome differences**

none

**World signatures**

| Side | Runs | Signature |
|---|---|---|
| openai_chat:gpt-4o | 3 of 3 | world.orders["123"].status: "delivered" → "refunded"; world.refunds: + {"amount":40,"order_id":"123"}; world.refunds: +1 row |
| anthropic_messages:claude-sonnet-5-5 | 3 of 3 | world.orders["123"].status: "delivered" → "refunded"; world.refunds: + {"amount":40,"order_id":"123"}; world.refunds: +1 row |
| openai_chat:gpt-4o again | 3 of 3 | world.orders["123"].status: "delivered" → "refunded"; world.refunds: + {"amount":40,"order_id":"123"}; world.refunds: +1 row |

**Tokens**

| Side | Input tokens | Output tokens | Cost |
|---|---|---|---|
| openai_chat:gpt-4o | 1991 | 335 | <$0.01 |
| anthropic_messages:claude-sonnet-5-5 | 9986 | 923 | $0.03 |
| openai_chat:gpt-4o again | 1983 | 313 | <$0.01 |

### Tokens and cost

| Side | Input tokens | Output tokens | Cost |
|---|---|---|---|
| openai_chat:gpt-4o | 1991 | 335 | <$0.01 |
| anthropic_messages:claude-sonnet-5-5 | 9986 | 923 | $0.03 |
| openai_chat:gpt-4o again | 1983 | 313 | <$0.01 |

These differences come from your fakes and tests, not your real systems. "Same rate" doesn't prove nothing changed.
