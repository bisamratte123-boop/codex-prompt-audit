# First-use benchmark · Prompt Audit v0.4.0-rc.1

20 December 2026 · [Method, prompts and answer key](method.md) · [85 session measurements](trials.csv) · [Release](https://github.com/bisamratte123-boop/codex-prompt-audit/releases/tag/v0.4.0-rc.1)

**The combined setup had 57.7% lower estimated credit use and 33.5% higher token use** than the original setup over 20 requests, including onboarding. Both passed all 20 requests. This was a controlled simulation of one first-time user who started with Astra Xhigh on every task. It does not establish a general savings rate.

The largest difference came from choosing a cheaper model for routine work. The full audit suggested trying Sol Medium for routine work and keeping Astra Xhigh for consequential work. We classified 18 of the 20 requests as routine before testing. The runner applied that policy and the suggested instruction changes in temporary snapshots. Simply installing the skill changes neither your files nor your model.

## What the first 20 requests cost

| Measured component | Tokens | Estimated standard credits |
| --- | ---: | ---: |
| Original setup for 20 requests | 657,605 | 73.70 |
| Same requests after both changes | 674,234 | 9.32 |
| One-time audit, adoption and validation | 203,903 | 21.81 |
| **Combined including setup** | **878,137** | **31.14** |
| **Savings after setup** | **−220,532** | **+42.56** |

Totals use unrounded values. A negative saving means extra use. The estimated credit balance first turned positive on request 7. Token savings never covered setup in these 20 requests. Each request had five answer fields. This is 20 requests per setup, not 100 independent tasks.

| Requests | Original credits | Combined incl. setup | Credits saved | Tokens saved |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 5.50 | 22.25 | −16.75 | −192,991 |
| 5 | 20.80 | 23.88 | −3.08 | −206,347 |
| 6 | 23.81 | 24.17 | −0.36 | −210,308 |
| 7 | 29.40 | 24.76 | +4.64 | −210,778 |
| 10 | 39.73 | 28.19 | +11.53 | −226,620 |
| 15 | 58.07 | 29.37 | +28.70 | −219,190 |
| 20 | 73.70 | 31.14 | +42.56 | −220,532 |

## What changed the result?

| Setup before onboarding costs | Accepted requests | Correct fields | Guide requests | Tokens | Cached input share | Est. credits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A · Original, Astra throughout | 20/20 | 100/100 | 19 | 657,605 | 47.6% | 73.70 |
| B · Routing only | 20/20 | 100/100 | 18 | 721,495 | 81.9% | 12.78 |
| C · Project edits only | 20/20 | 100/100 | 15 | 611,724 | 43.2% | 74.05 |
| D · Both changes | 20/20 | 100/100 | 11 | 674,234 | 85.1% | 9.32 |

- **Model choice.** Routing alone had 82.7% lower estimated cost than the original. Standard Sol rates were one quarter of Astra rates per token in each category. Cache reuse also differed across runs.
- **Project rules.** With Astra throughout, revised project rules had 7.0% lower token use and 0.5% higher estimated cost. With routing already active, they had 6.6% lower token use and 27.1% lower estimated cost. Neither comparison isolates the effect of one sentence from cache and session variation.
- **Already routing?** Project edits saved an estimated 3.46 credits before setup in the two routed arms. Charging the full setup against that difference would cost an extra 18.35 credits after 20 requests. A user already making these model choices should not expect the headline gain.

| Request group | Requests | Original credits | Combined credits before setup | Original tokens | Combined tokens before setup |
| --- | ---: | ---: | ---: | ---: | ---: |
| Manifest lookups | 6 | 33.26 | 2.95 | 260,466 | 229,194 |
| Contributor and project policies | 4 | 14.12 | 1.34 | 109,070 | 122,784 |
| Operations and reasoning | 8 | 19.13 | 1.55 | 221,435 | 266,688 |
| Consequential decisions | 2 | 7.17 | 3.48 | 66,634 | 55,568 |

## What if the cache behaved differently?

Original input was 47.6% cached, compared with 85.1% for the combined setup. Even the two requests using Astra on both sides differed in cache use and context. A change in model or instructions alone cannot explain the full difference. Holding the fraction cached equal across every session, including onboarding, produces these alternative prices for the observed tokens.

| Assumed cached share | Original credits | Combined incl. setup | Change in estimated cost |
| ---: | ---: | ---: | ---: |
| 0% | 133.00 | 83.63 | 37.1% lower |
| 50% | 70.70 | 46.27 | 34.6% lower |
| 90% | 20.86 | 16.38 | 21.5% lower |

These are sensitivity calculations. A cache hit still counts as input. Rates do not convert to a subscription percentage or bill. See [OpenAI’s standard pricing](https://learn.chatgpt.com/docs/pricing).

## Longer runs are projections

Before setup, the combined approach used 2.5% more tokens but 87.3% fewer estimated credits on these requests. At those averages the token gap would grow over time. The following table repeats the average of the measured 20 requests, charges setup once and assumes no maintenance, drift or further reviews. The study did not run these longer workloads. Real costs can vary with task mix, context, cache and retries.

| Requests | Original credits | Combined incl. setup | Credits saved | Tokens saved |
| ---: | ---: | ---: | ---: | ---: |
| 50 | 184.24 | 45.12 | +139.12 | −245,476 |
| 100 | 368.48 | 68.43 | +300.05 | −287,048 |
| 500 | 1842.41 | 254.89 | +1587.51 | −619,628 |
| 1000 | 3684.81 | 487.97 | +3196.84 | −1,035,353 |

## Coverage and limits

The five setup sessions were charged only once to the combined result.

| Setup step | Tokens | Est. credits |
| --- | ---: | ---: |
| Full audit | 119,483 | 7.96 |
| Draft changes | 22,192 | 4.75 |
| Check changes | 21,855 | 4.71 |
| Sol calibration | 21,138 | 0.50 |
| Astra calibration | 19,235 | 3.89 |

This study used two frozen public repositories and a fictional operations desk. Each arm saw the same short read-only tasks. The scenarios include code reading, file lookups, calculations and approval decisions. They cannot establish performance on large code changes, real customer work, long chats or other starting models. Each condition ran once per request. Timing and service context varied. The evaluation itself used 2,868,961 tokens across 85 model sessions (about 191.67 estimated credits). Users would not run all four setups.

An earlier trial on 18 different questions held the model fixed and used an earlier build. Its instruction edits saved 36,652 tokens before audit costs and used 87,019 extra tokens after the audits. This study asks a different question. Multiplying percentages from the earlier trials would not reproduce these results.
