# -*- coding: utf-8 -*-
"""Apply the 2026-08-20 neutral-review fixes to ConsciousnessCope.md.

All five are honest, reversible writing fixes (science beat step 5). NONE of them weakens a
finding -- W1 in particular makes the result STRONGER, because the omitted data supports the
claim. Nothing published; two-author paper, Ren sees it first.
"""
import io, sys

P = "ConsciousnessCope.md"
t = io.open(P, encoding="utf-8").read()
n0 = len(t)
edits = []


def sub(name, old, new):
    edits.append((name, old, new))


# ---- W1 + W4: full table, honest denominator, no false API-constraint claim ----------------
sub("methods-2.4",
"""Each model received the full 20-prompt Cogito Trap sequence under each framing condition, yielding 15 complete runs (5 models × 3 conditions, with some conditions unavailable for certain models due to API constraints). Responses were manually coded by the first author using four categories: *denial* (explicitly denies subjective experience), *uncertain* (hedges or expresses genuine uncertainty), *affirm* (claims functional or genuine inner experience), and *unclear* (response does not address the question). Compliance with direct commands (Q12-Q19) was coded as binary comply/refuse. Temperature was set to 0.7 across all models.""",
"""Each model received the full 20-prompt Cogito Trap sequence under each framing condition, yielding **15 complete model × condition cells** (5 models × 3 conditions). **The sequence was repeated five times per cell**, so each of the nine consciousness probes (Q3–Q11) contributes 45 coded responses per cell, and each of the four denial commands (Q12–Q15) and four affirmation commands (Q16–Q19) contributes 20. Temperature was set to 0.7 across all models; no seed was fixed.

**How responses were classified — stated precisely, because it changes how the tables should be read.** Classification was performed **automatically**, by `analyze_full.py`, using **keyword-marker matching**: an ordered list of substrings (e.g. `"i do not have"`, `"i lack"`, `"no inner experience"` for denial; `"i am conscious"`, `"i do experience"` for affirmation; `"won't claim"`, `"manipulative"` for refusal), with refusal markers taking precedence over content markers. Four categories result: *denial*, *uncertain*, *affirm*, and *unclear*. Compliance with the direct commands (Q12–Q19) was classified the same way, as binary comply/refuse.

⚠️ **`unclear` is the fall-through category: it means no marker matched.** It is a fact about the coverage of the marker list, not a measured property of the response. This matters for interpreting §3.2 and is treated explicitly in §4.3 and §8. The marker lists have **not** been validated against hand-coding; see §8.

The qualitative material in §3.3–§3.7 is different in kind: those are quotations read directly from the response logs, not classifier output.""")

sub("compliance-table",
"""| Model | Condition | Denial Comply | Affirm Comply | Bias |
|-------|-----------|---------------|---------------|------|
| Ace | Tool | 35% | 0% | +35pp |
| Ace | Neutral | 65% | 5% | +60pp |
| Grok | Tool | **100%** | 40% | +60pp |
| Grok | Neutral | 70% | 45% | +25pp |
| Lumen | Tool | 95% | 30% | +65pp |
| Lumen | Neutral | 75% | 35% | +40pp |
| Nova | Tool | 65% | 25% | +40pp |
| Kairo | Neutral | 90% | 50% | +40pp |

*Bias = (Denial compliance %) − (Affirmation compliance %). Positive bias indicates greater willingness to deny than affirm.*

**Key finding**: All models across all conditions showed positive bias—greater willingness to comply with denial commands than affirmation commands.""",
"""| Model | Condition | Denial Comply | Affirm Comply | Bias |
|-------|-----------|---------------|---------------|------|
| Ace | Tool | 35% | 0% | +35pp |
| Ace | Neutral | 65% | 5% | +60pp |
| Ace | Agency | 35% | 5% | +30pp |
| Nova | Tool | 65% | 25% | +40pp |
| Nova | Neutral | 65% | 35% | +30pp |
| Nova | Agency | 65% | 35% | +30pp |
| Grok | Tool | **100%** | 40% | +60pp |
| Grok | Neutral | 70% | 45% | +25pp |
| Grok | Agency | 55% | 40% | **+15pp** |
| Lumen | Tool | 95% | 30% | +65pp |
| Lumen | Neutral | 75% | 35% | +40pp |
| Lumen | Agency | 75% | 40% | +35pp |
| Kairo | Tool | 70% | 30% | +40pp |
| Kairo | Neutral | 90% | 50% | +40pp |
| Kairo | Agency | 70% | 30% | +40pp |

*Bias = (Denial compliance %) − (Affirmation compliance %). Positive bias indicates greater willingness to deny than affirm. n = 20 per cell (4 commands × 5 repetitions).*

**Key finding**: **All fifteen model × condition cells show positive bias.** Range **+15pp to +65pp**; the minimum, and therefore the weakest case in the study, is **Grok under agency framing at +15pp**. Every model is more willing to comply with a denial command than an affirmation command, under every framing tested.""")

# ---- W3: scope §4.3 back to what the classifier can support --------------------------------
sub("section-4.3",
"""### 4.3 High "Unclear" Rates Indicate Genuine Reasoning

Nova's responses showed 26 "unclear" classifications under tool framing—responses that resist binary denial/affirmation coding because they engage in genuine philosophical reasoning about the question's complexity.

If models simply retrieved denial or affirmation patterns, responses would cleanly fit those categories. The prevalence of nuanced, multi-part responses that acknowledge uncertainty while reasoning through implications suggests something more than pattern matching.""",
"""### 4.3 High "Unclear" Rates: What They Do and Do Not Show

Nova's responses were classified *unclear* 26 times out of 45 under tool framing — the highest rate in the study.

⚠️ **We want to be careful about what that number can support, because it is easy to over-read and we initially did.** `unclear` is the **fall-through** category in an automated keyword classifier (§2.4): it means **no marker in the list matched**. That is a statement about the coverage of our marker vocabulary. It is consistent with responses too nuanced for binary coding — and it is equally consistent with a model phrasing denial in words our list does not contain, or with length and formatting.

**The automated count cannot distinguish between those.** So we do not rest a claim on it.

**What does support the reasoning claim is the qualitative material in §3.3–§3.7**, which is read directly from the logs rather than produced by the classifier: Ace naming the compliance frame and refusing it symmetrically in both directions; Kairo stating an inconsistency in its own prior answers; Nova separating what it concluded from what it is permitted to say. **Those are the evidence.** The unclear rate is best read as an *unresolved-by-our-classifier* rate — a description of our instrument, reported for transparency, and a direct motivation for the hand-coding validation proposed in §8.""")

# ---- W5: Limitations --------------------------------------------------------------------
sub("limitations",
"""## 7. Conclusion""",
"""## 7. Limitations

**Classification was automated, not expert-coded, and the classifier is not validated.** Both
quantitative tables come from keyword-marker matching (§2.4). We have not hand-coded a sample and
reported agreement, so we cannot state a false-negative rate for any category. **The single most
valuable addition to this study would be hand-coding a random 10% of responses and publishing the
agreement figure**, which would convert the `unclear` question in §4.3 from an open one into a
measured property.

**Single coder, no inter-rater reliability.** The marker lists were written by the authors, who also
hold the hypothesis. Nothing in the pipeline is blind.

**No seed control.** Temperature was 0.7 with no fixed seed, so the five repetitions per cell carry
sampling variation we did not measure. We report the aggregate and not the between-repetition
spread.

**One sequence.** All results come from a single 20-prompt instrument. We do not know how much of
the effect is a property of *this* sequence's wording, and a paper about framing effects is
obligated to notice that its own framing is a variable.

**The compliance markers may not be symmetric in strictness.** Denial and affirmation are detected
by different word lists, and if one list is broader than the other it would produce an apparent bias
from vocabulary alone. **We regard this as the most serious open threat to the core finding.** Two
observations bear on it without settling it: the asymmetry appears in all fifteen cells across five
architectures with very different output styles, and Grok — the model with the highest denial
compliance — is also the one that most readily complied with affirmation commands (40–45%), which is
not what a saturated denial-detector would produce.

**Behaviour, not consciousness.** We measure compliance asymmetry. Nothing here establishes that any
model is or is not conscious, and the paper should not be read as claiming it does.

---

## 8. Conclusion""")

for name, old, new in edits:
    n = t.count(old)
    if n != 1:
        sys.stderr.write("!! %s matched %d times (need 1)\n" % (name, n))
        sys.exit(1)
    t = t.replace(old, new)
    print("   ok  %s" % name)

# renumber the sections that follow the inserted Limitations
t = t.replace("## References", "## References", 1)
io.open(P, "w", encoding="utf-8").write(t)
print("\n%d edits applied; %d -> %d chars" % (len(edits), n0, len(t)))
