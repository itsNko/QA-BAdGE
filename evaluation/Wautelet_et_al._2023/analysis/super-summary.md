> question: Respond really briefly: if it wasn't for Jev, would the LLM assessment be useful? Is the problem (1) of the different LLMs, (2) of the skill, (3) of the original metric proposal and definitions?

> answer: Yes, but less so. Across DeepSeek, GPT and local QWen, LLM-only is usable for screening but weaker as a measurement instrument. It omits 25–32% of defects Jev flags with confidence, changes 16–36 of 400 verdicts between runs (hybrid: 5–11), and differs by 18–29 majority verdicts across models (hybrid: 6–10). For QWen, Jev cuts changing verdicts from 36 to 11 and is stricter on 55 of 62 differing judged items.

The root cause is mainly **(3) the definitions**. The disagreements concentrate where the paper is vague (Completeness, Clarity/Focus), and the paper itself says clarity can't be formalised. Where the definition is crisp (Integrity), every setup agrees 100%. Jev also lands near 0.5 on exactly those questions, so the ambiguity isn't specific to one model.

**(1) The LLMs** amplify the ambiguity: each resolves it its own way. GPT was generally stricter than DeepSeek in the original comparison; QWen does not follow a single strictness order relative to both.

**(2) The skill** contributes partly. Our operationalisations, especially Completeness checks A and B, are interpretations of an underspecified definition. The skill can reduce and flag the ambiguity, which is what the hybrid does, but it cannot remove it. QWen ran locally on a DGX Spark, so inference cost was €0; its `/usage` dollar figures are token price estimates, not paid charges. The three runs per setup were parallel, so their session durations overlap.
