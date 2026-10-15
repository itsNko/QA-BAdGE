# QA-BAdGE: quality assessment for your Gherkin scenarios

**Turn your Gherkin feature files into a structured, traceable quality review.**

QA-BAdGE is an **agent skill that helps you assess and improve the written quality of BDD scenarios**. Point it at your project's `.feature` files to identify ambiguous steps, unnecessary actions, mixed purposes, duplicate scenarios, missing context and inconsistent business terminology. It organizes findings by quality attribute and connects them to the relevant text, giving you a concrete basis for reviewing and revising your specifications.

Its main variant, **`qabage-gherkin-jev`**, combines deterministic checks with TypeSafe's Jev model and LLM resolution of applicable uncertain judgments. You receive an Excel workbook for exploring findings and a JSON record for further analysis. Every execution assesses the files you choose, using your project's suite boundaries and literal-value policy.

## QA-BAdGE at a glance

| Aspect | What it means for you |
| --- | --- |
| **What** | A skill for assessing Gherkin specification quality across eight attributes, with scenario verdicts and detailed step, pair and terminology findings. |
| **Why** | To make quality problems visible and reviewable: where wording is unclear, a scenario combines purposes, context is missing, behavior is duplicated or vocabulary is inconsistent. |
| **Who** | Testers, developers and business analysts reviewing BDD specifications, and researchers assessing human-written or LLM-generated Gherkin. |
| **When** | During scenario authoring and review, before automating new specifications, when inspecting an existing suite, or when comparing alternative specifications. |
| **Where** | In an agent session with access to your selected `.feature` files and the skill's scripts. Jev receives the bounded-question context; the host LLM receives applicable review items. |
| **How** | Code performs deterministic checks, Jev judges semantic questions with repeated samples, and the host LLM resolves applicable uncertain items with specific reasons. Code aggregates the results into JSON and Excel. |

## What the assessment tells you

QA-BAdGE applies a fixed quality rubric to the specifications you supply. The assessment is tailored through the input files, suite grouping and treatment of literal values; you do not need to recreate the paper's datasets to use it.

| Attribute | Concern examined |
| --- | --- |
| **Integrity** | Presence of context, event and outcome. |
| **Essentiality** | Extra material and multiple independent actions. |
| **Singularity** | Whether the scenario's parts serve one purpose. |
| **Uniqueness** | Full or semantic duplicates within a feature, with separate cross-file findings. |
| **Completeness** | References and starting states needed to follow the scenario. |
| **Clarity** | Vague wording and technical jargon. |
| **Focus** | Declarative wording and an identifiable requirement. |
| **Ubiquity** | Consistent business terminology within the selected suite. |

The reports let you move from a feature's quality profile to the scenarios, steps and comparisons behind it. Recorded evidence distinguishes deterministic checks, Jev judgments and LLM decisions. In the hybrid, warning markers identify verdicts that depend on LLM resolution, supporting targeted human review.

The skill assesses specification text. Checking whether all external requirements are covered or whether the application behaves correctly requires additional evidence. [Attributes](Attributes.md) and [Outputs and interpretation](Outputs-and-Interpretation.md) explain the boundaries and how to read findings.

## How the main skill works

1. **Select your specifications.** Choose the files, define which belong to the same suite, and decide whether literal test values should be excluded from wording and terminology checks.
2. **Prepare the analysis.** Code parses the files, extracts linguistic information, records deterministic findings and plans bounded semantic questions.
3. **Judge and resolve uncertainty.** Jev answers those questions repeatedly. Confident answers stand; the host LLM resolves applicable uncertain items and supplies reasons.
4. **Inspect the results.** Code produces `qabage.xlsx` and `qabage.json`, with feature summaries, scenario verdicts and detailed findings.

For example, after setup you can ask your agent:

> Assess the quality of `features/` with qabage-gherkin-jev. Treat all files as one suite and exclude literal values from wording and terminology checks.

Use [Installation and usage](Installation-and-Usage.md) to run your own assessment, or [Architecture](Architecture.md) to understand parsing, question planning, probability bands and aggregation.

The repository also provides **`qabage-gherkin-llm`**, which retains deterministic checks and sends the semantic questions directly to the host LLM. It is the comparison variant used to study the contribution of Jev.

## The paper's evaluation

The authors conducted a **two-corpus evaluation to examine the quality of QA-BAdGE**. Its datasets, repeated runs, human-reference inputs and analysis scripts are included here as the paper's replication package. This is a separate research study; a normal skill execution analyzes the project files supplied for that execution.

The study comprises 18 runs per corpus: three answering LLMs × two variants × three repetitions. It investigates stability, model dependence, resource use and agreement with available human references. On the Wautelet corpus, the hybrid has fewer changing verdicts across repetitions and fewer differences across answering models. Deininger results show stronger agreement across model consensus profiles with Jev, while repeat stability varies by model and attribute. Human comparisons cover a limited set of attributes and units; they do not establish accuracy for every check.

Read [Evaluation design](Evaluation-Design.md), [Wautelet evaluation](Evaluation-Wautelet.md) and [Deininger evaluation](Evaluation-Deininger.md). [Reproducing the analyses](Reproducing-the-Analyses.md) explains how to recalculate the study's results from saved artifacts.

## Explore the documentation

| Purpose | Pages |
| --- | --- |
| Run QA-BAdGE on your project | [Installation and usage](Installation-and-Usage.md), [Outputs and interpretation](Outputs-and-Interpretation.md) |
| Understand its method | [Architecture](Architecture.md), [Attributes](Attributes.md) |
| Understand its research context | [State of the art](State-of-the-Art.md), [References](References.md) |
| Inspect the replication package | [Repository and artifacts](Repository-and-Artifacts.md), [Evaluation design](Evaluation-Design.md) |
| Publish these pages | [Publishing the Wiki](Publishing-the-Wiki.md) |

The implementation follows the eight Oliveira/Wautelet attributes. The source calls them all “QABAGE”; the literature distinguishes the seven-attribute QABAGE presentation by Sears et al. from the additional exploratory Ubiquity attribute. Definitions and implementation choices are documented in [Attributes](Attributes.md), with citations in [References](References.md).
