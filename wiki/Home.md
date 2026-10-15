# QA-BAdGE replication package

QA-BAdGE assesses the written quality of Gherkin/BDD specifications and retains the artifacts of a two-corpus evaluation. Its primary instrument is **`qabage-gherkin-jev`**: code establishes exact facts, Jev answers bounded semantic questions, and the agent running the skill resolves applicable questions Jev cannot decide confidently. **`qabage-gherkin-llm`** retains the deterministic layer and sends semantic questions directly to the host LLM.

The output is a profile of eight attributes and their evidence at scenario, step, feature and suite levels. It assesses specification text. It does not execute the application or establish that its behavior satisfies requirements.

## Reading paths

| Purpose | Pages |
| --- | --- |
| Understand the package | [Repository and artifacts](Repository-and-Artifacts.md), [State of the art](State-of-the-Art.md) |
| Understand the main tool | [Architecture](Architecture.md), [Attribute definitions and operationalization](Attributes.md), [Outputs and interpretation](Outputs-and-Interpretation.md) |
| Run an assessment | [Installation and usage](Installation-and-Usage.md) |
| Understand the conducted study | [Evaluation design](Evaluation-Design.md), [Wautelet evaluation](Evaluation-Wautelet.md), [Deininger evaluation](Evaluation-Deininger.md) |
| Recalculate results | [Reproducing the analyses](Reproducing-the-Analyses.md) |
| Cite the work or publish these pages | [References](References.md), [Publishing the Wiki](Publishing-the-Wiki.md) |

## Evidence and terminology

The package contains 18 runs per corpus: three answering LLMs × two tools × three repetitions. The Wautelet corpus contains 50 scenarios in 29 feature files; the Deininger sample contains 50 scenarios in nine files. Both use literal exclusion, with different suite configurations appropriate to each corpus.

On the Wautelet corpus, the hybrid has fewer changing verdicts across repetitions and fewer differences across answering models. The Deininger results also show stronger agreement across model consensus profiles with Jev, while repeat stability varies by model and attribute. Human comparisons have narrower scope: four attributes in the Wautelet reviewer workbook, and partially corresponding whole-file Clarity and Singularity ratings in the Deininger sample. These results do not validate every attribute or establish a universal model ranking.

The source code calls all eight attributes “QABAGE.” The literature notes distinguish the eight Oliveira/Wautelet attributes from the seven-attribute QABAGE presentation by Sears et al., which omits Ubiquity. This Wiki uses **QABAGE plus Ubiquity** when that distinction matters, and preserves code attribute names in commands and tables.

Descriptions of implementation follow the checked-in source. Historical findings follow retained reports, JSON outputs, transcripts and human inputs. Model names are the study's recorded names, confirmed by the package author. Examples introduced in this Wiki are illustrative, not observations from the experiment. Missing publication details remain templates in the [repository README](https://github.com/itsNko/QA-BAdGE/blob/main/README.md).
