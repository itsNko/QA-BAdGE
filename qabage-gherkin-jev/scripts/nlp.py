"""
nlp.py — linguistic preprocessing with a pinned spaCy model, run once in `prepare`.

Why a statistical parser and not an LLM: term and reference extraction must not depend on how a
sentence is phrased, and must give the same output on every run. A pinned spaCy model is
deterministic on CPU; a generative model is not. Precedent in the QUS line of work: Visual Narrator
(Lucassen et al., REJ 2017) extracts concepts from user stories with spaCy.

Each analysed text yields its noun phrases (spaCy noun chunks):
  text      the phrase as written (without a leading conjunction)
  head      lemma of the head noun, lower case            ("the test servers" -> "server")
  term      compound modifiers + head, lemmatised          ("the test servers" -> "test server");
            proper-noun modifiers are left out ("the Nem platform" -> "platform")
  definite  determiner the/this/that/these/those, or a possessive (my, her, Alice's)
  proper    the head is a proper noun (a name: Bob, XEM)
Pronoun heads and masked literal values are dropped. Adjectives are not part of the term
("an empty playlist" -> "playlist"): they describe a state, not a different concept.
"""
import config
from parse import PARSE_MASK

DEFINITE = {"the", "this", "that", "these", "those"}
_NLP = None


def load():
    """The pinned model, loaded once. Stops with a setup hint if it is missing."""
    global _NLP
    if _NLP is None:
        try:
            import spacy
        except ImportError:
            raise SystemExit("spaCy is not installed in this environment. Run: python3 scripts/env.py setup "
                             "(it installs the pinned spaCy and model). Do not install it by hand.")
        try:
            _NLP = spacy.load(config.SPACY_MODEL)
        except OSError:
            raise SystemExit(f"The spaCy model {config.SPACY_MODEL} is missing. Run: python3 scripts/env.py setup.")
    return _NLP


def model_info():
    import spacy
    nlp = load()
    return {"spacy": spacy.__version__, "model": f"{nlp.meta['lang']}_{nlp.meta['name']}", "model_version": nlp.meta["version"]}


def _phrases(doc):
    out = []
    for chunk in doc.noun_chunks:
        head = chunk.root
        if head.pos_ == "PRON" or head.text == PARSE_MASK or not head.is_alpha or len(head.text) < 2:
            continue
        compounds = [t for t in chunk if t.dep_ == "compound" and t.i < head.i and t.is_alpha
                     and t.text != PARSE_MASK and t.pos_ != "PROPN"]   # a name is not part of a concept
        lemma = (head.text if head.pos_ == "PROPN" else head.lemma_).lower()
        words = [t.lemma_.lower() for t in compounds] + [lemma]
        tokens = [t for t in chunk if t.dep_ not in ("cc", "punct") and t.text != PARSE_MASK]   # the mask is never shown
        out.append({
            "text": " ".join(t.text for t in tokens) if tokens else chunk.text,
            "head": lemma,
            "term": " ".join(words),
            "definite": any((t.dep_ == "det" and t.lower_ in DEFINITE) or t.dep_ == "poss" for t in chunk),
            "proper": head.pos_ == "PROPN",
        })
    return out


def analyze(texts):
    """{text: [phrase, ...]} for every distinct text. Texts are processed in sorted order, so the
    result never depends on input order."""
    nlp = load()
    distinct = sorted({t for t in texts if t and t.strip()})
    return {text: _phrases(doc) for text, doc in zip(distinct, nlp.pipe(distinct, batch_size=256))}


def vectors(terms):
    """{term: word vector} (mean of the token vectors of the pinned model), for the similarity
    ranking of Ubiquity candidates in large suites."""
    nlp = load()
    distinct = sorted(set(terms))
    return {term: doc.vector for term, doc in zip(distinct, nlp.pipe(distinct, batch_size=256))}
