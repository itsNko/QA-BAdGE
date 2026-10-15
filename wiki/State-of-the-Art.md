# State of the art: quality and maintainability of BDD/Gherkin

This is a **structured narrative synthesis**, based on the repository's literature notes dated 28 September–8 October 2026 and selected primary-source checks during documentation. It is not a systematic review with reproducible screening, independent selection or a claim of exhaustive coverage. The notes combine full-text reading, abstract/metadata reading and earlier extraction records; precise figures not verified against a primary source are not promoted here as established results.

The review concerns written Gherkin steps, scenarios, features and suites. Execution automation and step-definition generation are adjacent topics. The [references](References.md) identify the conceptual lineage, direct comparators and supporting research.

## 1. Separate the level and the construct

| Level | Typical question | Assessment family |
| --- | --- | --- |
| Step | Is wording ambiguous, procedural or inconsistent with business terms? | Linguistic rules, role classifiers, semantic judgments |
| Scenario | Does it contain context/event/outcome and express one coherent purpose? | Structural checks, checklists, scenario judgments |
| Feature | Are scenarios duplicated or required behaviors missing? | Scenario-pair comparison; coverage against requirements |
| Suite | Are vocabulary, abstraction and reusable phrases consistent? | Terminology analysis, clone detection and repository mining |

Four constructs should also remain distinct: **specification quality** (how well the text communicates behavior), **fidelity/coverage** (how it corresponds to a source requirement), **executability** (whether tooling can parse, bind and run it), and **maintainability** (effort and consequences of changing it). A syntax pass does not establish coverage; a duplication indicator does not directly measure maintenance effort.

## 2. Quality-framework lineage

Oliveira, Marczak and Moralles develop quality attributes and a question-based checklist informed by practitioner interviews. This provides a vocabulary for inspecting features, scenarios and steps rather than a single numerical quality score. [Oliveira et al., SBES 2019](https://doi.org/10.1145/3350768.3351301).

Wautelet, Khajeh Nassiri and Tsilionis refine the attribute definitions and introduce a CASE checker automating **Uniqueness, Essentiality, Integrity and Singularity**. Their conceptual model is the main source for this implementation. Their definitions extend beyond what the checker automates. The venue is PoEM 2023; the original repository README cites the chapter as 2024, so the directory's year identifies the study rather than resolving publication-year conventions. [Wautelet et al.](https://doi.org/10.1007/978-3-031-48583-1_8), [author institutional record](https://research.tue.nl/en/publications/investigating-quality-attributes-in-behavior-driven-development-s/).

Sears, Tsilionis and Wautelet study a quality-assessment framework called QABAGE in practitioner use. The repository's extraction distinguishes its seven attributes from the eight-attribute Oliveira/Wautelet lineage by the omission of Ubiquity. Checklist use and training are relevant to author support; evidence of improved writing in a small study is different from independently validated automatic detection. [Sears et al., PROFES 2025](https://doi.org/10.1007/978-3-032-12089-2_19).

Goelzer and Marczak examine checklist use by novice professionals. This helps establish the practical motivation for inspection support, while perceptions of better understanding or defect detection are not accuracy labels for an automated checker. [Goelzer and Marczak](https://doi.org/10.1145/3701625.3701672).

A complementary suite-level model comes from Binamungu, Embury and Konstantinou: conserving steps, domain vocabulary and proper abstraction, and eliminating technical vocabulary. It addresses relationships among scenarios, where scenario-local checks are insufficient. [Binamungu et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC7251619/).

## 3. Automation by attribute

The following summarizes the families identified in the notes. It distinguishes direct assessment from related proxies rather than treating all “quality” tools as equivalent.

| Attribute | Prior assessment families | Relationship to QA-BAdGE |
| --- | --- | --- |
| Integrity | Keyword/structure checks, CASE checker, step-role classification | Main verdict is structural; semantic role checks remain diagnostic. |
| Essentiality | Human checklist; punctuation/removable-detail heuristics; acceptance-criterion classifiers | Explicit extra-material judgments and per-step action counts. |
| Singularity | Human checklist; conjunction/chained-block heuristics; generated-output ratings | Independent-purpose/result questions, distinct from counting actions. |
| Uniqueness | Exact scenario matching; lexical/embedding step duplication; refactoring-candidate mining | Whole-scenario comparison with context/data distinctions, within-file verdict plus separate cross-file findings. |
| Completeness | Checklist; coverage against source requirements; isolated acceptance-criterion coherence | Internal reference/starting-state operationalization only; source coverage is separate. |
| Clarity | Checklist, smell dictionaries, ML labels, LLM ratings | Step-level vague/jargon checks with retained evidence and uncertain-item resolution. |
| Focus | Declarative-writing checklist and interface/technical-word proxies | Interface rules plus imperative wording and identifiable-purpose questions. |
| Ubiquity | Vocabulary-conservation principles, glossaries, source-word overlap | Exploratory consistency measure based on extracted nouns, confirmed synonym pairs and term frequency. |

Classification of isolated acceptance criteria is relevant but does not automatically validate judgments over scenarios with Background, Examples and cross-scenario references. Gilson et al. compare NLP and ML writing aids in that adjacent setting. Sample-size figures differ across the working notes, so this Wiki does not select one as definitive. [Gilson et al.](https://doi.org/10.1007/978-3-032-12089-2_4).

## 4. Duplication and maintainability

Duplication is a comparatively developed automation area. Irshad, Börstler and Petersen investigate similarity measures for finding BDD refactoring candidates. Their task concerns similarity/refactoring support, which differs from a per-scenario attribute profile. [Irshad et al.](https://doi.org/10.1016/j.infsof.2021.106717).

Mughal, Fatima and Bilal release a step-level duplicate benchmark spanning 347 repositories and more than 1.1 million steps, with 1,020 labeled pairs. Its primary rubric and score-free relabeling give different performance interpretations, so a headline F1 should retain its labeling context. Their related work mines repeated subsequences and classifies extraction-worthy refactoring candidates. Both are 2026 preprints and operate on steps/slices, not all scenario-quality attributes. [Duplicate steps](https://arxiv.org/abs/2604.20462), [subscenario candidates](https://arxiv.org/abs/2605.14568).

Reuse, duplication, vocabulary and data uniformity are plausible maintainability indicators. Predicting or proposing refactorings does not establish that a QABAGE score predicts real authoring time, maintenance cost or accepted improvements. The present package does not measure those outcomes.

## 5. LLM-generated Gherkin and human references

Generation studies assess combinations of syntax, execution, requirement coverage, similarity to reference text, holistic human scores and LLM judgments. These endpoints are not interchangeable. A generator can produce valid syntax while omitting behavior; text similarity can penalize a legitimate alternative expression.

Deininger and Slany provide generated specifications, requirements, human annotations and analysis artifacts in an open replication package. This supports the present nine-file comparison, but its whole-output anchored ratings differ from QABAGE defect verdicts. Their version-specific Zenodo record is **22653864**; **21188436** is the concept DOI covering versions, resolving an ambiguity in the working notes. [Deininger and Slany package](https://zenodo.org/records/22653864).

Hassani, Sabetzadeh and Amyot investigate generated behavioral specifications from food-safety regulations using a human-centered study. This illustrates why ratings and written reviewer comments should be considered together, and why domain/source fidelity must be distinguished from generic text quality. [From Law to Gherkin](https://arxiv.org/abs/2508.20744).

LLM-as-judge coverage research, including Huang et al., concerns correspondence to a source requirement. It is relevant to feature-level coverage, which this implementation deliberately leaves outside scope. [Huang et al.](https://arxiv.org/abs/2512.01232).

## 6. Transfer from requirements and manual-test quality

The Quality User Story framework/AQUSA, requirements-smell detectors and natural-language test smells offer candidate techniques and baselines. They should be revalidated on Gherkin rather than importing their accuracy figures unchanged.

Femmer et al.'s requirements-smell study reports variable precision/recall across smell types and practical settings. It motivates lightweight detection as review support, with a defined scope. NALABS likewise provides smell detection for requirements and test specifications. These are relevant comparisons for wording checks, without being complete QABAGE assessors. [Femmer et al.](https://arxiv.org/abs/1611.08847), [NALABS](https://arxiv.org/abs/2202.05641), [Quality User Story framework](https://doi.org/10.1007/s00766-016-0250-x).

## 7. Positioning and open questions

QA-BAdGE combines explicit attribute operationalizations, code-generated checks, bounded Jev judgments, applicable LLM resolution and retained evidence. Its LLM-only arm tests an alternative execution of the same semantic definitions. The main conducted evidence concerns repeatability, model dependence, workload and limited human correspondence.

This package does not establish a blanket “first” claim, accuracy on all eight attributes, or superior maintainability. The literature notes include proposed future evaluations; they are not completed experiments. The strongest next validation would use independently blinded scenario/step/pair labels, agreement before adjudication, held-out projects, construct-aligned baselines and downstream authoring/maintenance outcomes. Ubiquity and internal Completeness particularly need independent labels. The [conducted evaluation](Evaluation-Design.md) states what was actually done.
