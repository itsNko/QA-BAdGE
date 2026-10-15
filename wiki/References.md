# References and provenance

## This replication package

**Replace before publication:** [AUTHORS]. [YEAR]. *[PAPER TITLE]*. [JOURNAL, VOLUME, PAGES]. [DOI OR URL]. Replication package: [QA-BAdGE](https://github.com/itsNko/QA-BAdGE), [ARCHIVED RELEASE DOI / VERSION / COMMIT].

**License template:** [LICENSE FOR ORIGINAL SOFTWARE AND DOCUMENTATION; ADD THE CORRESPONDING LICENSE FILE]. Dataset terms must be attributed separately. No release DOI or license for this repository is asserted by these templates.

The repository is named **QA-BAdGE**; executable paths use **`qabage-gherkin-jev`** and **`qabage-gherkin-llm`**. This preserves the existing artifact names without inventing an expansion of the repository name.

## Conceptual framework and datasets

| Source | Reference and persistent link |
| --- | --- |
| Oliveira et al. | Gabriel Oliveira, Sabrina Marczak, Cassiano Moralles. *How to Evaluate BDD Scenarios' Quality?* SBES 2019. [DOI](https://doi.org/10.1145/3350768.3351301). |
| Wautelet et al. | Yves Wautelet, Anousheh Khajeh Nassiri, Konstantinos Tsilionis. *Investigating Quality Attributes in Behavior-Driven Development Scenarios: An Evaluation Framework and an Experimental Supporting Tool.* The Practice of Enterprise Modeling, PoEM 2023, LNBIP 497, pp. 125–142. The original README cites 2024; the venue and retained directory use 2023. [DOI](https://doi.org/10.1007/978-3-031-48583-1_8). |
| Wautelet supporting data | *Investigating Quality Attributes in Behavior-Driven Development Scenarios: An Evaluation Framework and an Experimental Supporting Tool.* Mendeley Data, version 1, published 6 November 2023; contributor Samedi Heng. [Dataset](https://data.mendeley.com/datasets/4bcd94yh6r/1), DOI 10.17632/4bcd94yh6r.1. The landing page states CC BY 4.0 for that dataset; this is not a license for QA-BAdGE. |
| Sears et al. | Dillan Wyatt Sears, Konstantinos Tsilionis, Yves Wautelet. *Improving Behavior-Driven Development Scenarios: Empirical Evaluation of a Quality Assessment Framework.* PROFES 2025 proceedings. [DOI](https://doi.org/10.1007/978-3-032-12089-2_19). |
| Deininger and Slany | Patrick Deininger, Wolfgang Slany. *Valid but Not Always Runnable: An Open, Reproducible Benchmark of Large Language Models Drafting Gherkin Scenarios.* [Article DOI recorded in the notes](https://doi.org/10.3390/ai7090359); [replication package v3](https://zenodo.org/records/22653864), DOI 10.5281/zenodo.22653864. Concept DOI: 10.5281/zenodo.21188436. The retained subset and human inputs support the present evaluation; this repository is not the complete upstream benchmark. |

## Selected related work

These are the sources used to explain research families in the [state of the art](State-of-the-Art.md). Venue years identify the referenced editions; conference dates and publisher citation years can differ.

| Work | Link |
| --- | --- |
| Binamungu, Embury, Konstantinou. *Characterising the Quality of Behaviour Driven Development Specifications.* XP 2020. | [Full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC7251619/) |
| Goelzer, Marczak. *Promoting Quality in BDD Scenarios Using Checklist: An Investigation from the Perspective of Novice Professionals.* SBQS 2024. | [DOI](https://doi.org/10.1145/3701625.3701672) |
| Gilson, Calder, Neal. *Writing Aids for Agile Requirements Engineering — A Comparative Study Between Natural Language Processing and Machine Learning.* PROFES 2025 proceedings. | [DOI](https://doi.org/10.1007/978-3-032-12089-2_4) |
| Irshad, Börstler, Petersen. *Supporting Refactoring of BDD Specifications — An Empirical Study.* Information and Software Technology 141 (2022), 106717. | [DOI](https://doi.org/10.1016/j.infsof.2021.106717) |
| Mughal, Fatima, Bilal. *Deja Vu at Scale: Paraphrase-Robust Detection of Duplicate Gherkin Steps in Behaviour-Driven Software Testing with Sentence-Transformer Embeddings and a 1.1M-Step Open Benchmark.* 2026 preprint. | [arXiv](https://arxiv.org/abs/2604.20462) |
| Mughal, Fatima, Bilal. *Given, When, Then, Again: Mining Subscenario Refactoring Candidates in Behaviour-Driven Test Suites with ML Classifiers and LLM-Judge Baselines.* 2026 preprint. | [arXiv](https://arxiv.org/abs/2605.14568) |
| Hassani, Sabetzadeh, Amyot. *From Law to Gherkin: A Human-Centred Quasi-Experiment on the Quality of LLM-Generated Behavioural Specifications from Food-Safety Regulations.* | [arXiv record](https://arxiv.org/abs/2508.20744), [journal DOI recorded in the notes](https://doi.org/10.1016/j.infsof.2026.108122) |
| Huang et al. *LLM-as-a-Judge for Scalable Test Coverage Evaluation.* | [arXiv record](https://arxiv.org/abs/2512.01232) |
| Femmer, Méndez Fernández, Wagner, Eder. *Rapid Quality Assurance with Requirements Smells.* Journal of Systems and Software 123 (2017), 190–213. | [DOI](https://doi.org/10.1016/j.jss.2016.02.047), [author preprint](https://arxiv.org/abs/1611.08847) |
| Rajković, Enoiu. *NALABS: Detecting Bad Smells in Natural Language Requirements and Test Specifications.* 2022. | [arXiv](https://arxiv.org/abs/2202.05641) |
| Lucassen et al. *Improving Agile Requirements: the Quality User Story Framework and Tool.* Requirements Engineering (2016). | [DOI](https://doi.org/10.1007/s00766-016-0250-x) |
| Koo, Li. *A Guideline of Selecting and Reporting Intraclass Correlation Coefficients for Reliability Research.* Journal of Chiropractic Medicine (2016). Used by the Deininger analysis to explain ICC selection. | [Full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC4913118/) |

## Implementation and result provenance

Implementation descriptions derive from the checked-in source, especially `SKILL.md`, `references/method.md`, `questions.py`, `rules.py`, `plan.py`, `decide.py`, `aggregate.py` and configuration. Historical evaluation claims derive from the retained corpus reports, analysis programs, manifests, exports, transcripts and human-reference inputs. These evidence types are kept separate throughout the Wiki.

The literature synthesis adapts the two working Markdown notes originally under `to_delete/`. Their proposed experiments, novelty hypotheses and uncertain extraction figures are not represented as completed or verified results. Selected primary metadata checks resolved the Deininger version/concept DOI distinction and full title. The full literature search/screening workspace is not part of this package.
