"""
questions.py — every question the judge (the LLM) is asked, in one place.

The question texts are identical to those of qabage-gherkin-jev, so the two skills differ only in
who answers them.

This is the file to review before trusting a run. Each question states:
  * the QABAGE definition it operationalizes (Wautelet et al., Sect. 4),
  * when to answer yes and when to answer no (a judge reads literally, so the "no" cases are spelled out as carefully as the "yes" cases),
  * examples adapted from the paper. The paper's own examples are scenarios of
    the development set, so every example in PAPER below is adapted: another
    domain, the same defining property (stated per entry). Where the paper gives
    no example of a property, a GENERIC example is used and labelled "not from the
    paper" in the question text.

Conventions
  * Yes/no questions: "yes" always means the defect, or the fact that code counts
    toward a defect (new_action, given_action); one polarity everywhere avoids
    mixed-polarity mistakes. LABELS maps each yes/no question to (label_if_yes, label_if_no).
  * One judgment per question. Where the paper's definition needs a count (several
    actions in one event), the judge answers per step and code counts.
  * Every question ends by telling the judge what NOT to judge, so one attribute's
    defect does not leak into another's answer.
  * Step and scenario references ({step}, "scenario A") match the ids used in the
    packets that packets.py writes.
"""
from question_types import Choice, YesNo

# ---------------------------------------------------------------------------
# Examples, adapted from the paper (Wautelet et al., QABAGE, Sect. 4)
# ---------------------------------------------------------------------------
# De-contamination (study task T1): the paper's own examples are also scenarios of the
# 50-scenario development set, so quoting them would put evaluation data in the prompt.
# Every example below is ADAPTED: a different domain, with the defining property of the
# paper's example preserved (stated per entry). The definitions around them are unchanged.
# The original -> replacement -> property table is in the study folder
# (T1_example_mapping.md), not in the skill, so no development-set text remains here.
PAPER = {
    # adapted, Sect. 4.1 (property: mu1, mu2, mu3 differ only in data values and minor wording,
    # so they are semantic duplicates; mu4 adds a precondition the others lack, so it is not)
    "mu1": 'Given that travel card "TC-1042" is registered to me, When I set my home station to "Riverside", '
           'Then my home station should be "Riverside"',
    "mu2": 'Given that travel card "TC-1042" is registered to me, When I set my home station to "Northgate", '
           'Then my home station should be "Northgate"',
    "mu3": 'Given that travel card "TC-2277" is registered to me, When I set my home station to "Hillcrest", '
           'Then my home station should be set to "Hillcrest"',
    "mu4": 'Given that the rider is on the station preferences screen, When (s)he sets the home station to '
           '"Hillcrest", Then the home station should be set to "Hillcrest"',
    # adapted, Sect. 4.2 (property: a context and an outcome, and no event)
    "integrity_violation": "Given that the greenhouse irrigation schedule is saved, Then the soil moisture stays above 30%",
    # adapted, Sect. 4.2 (property: one event written as nine distinct actions, eight field entries
    # with <placeholders> and a button press, on an interface)
    "signup_event": ("When the librarian types <cardholder> into the name box; "
                     "When the librarian types <street> into the street box; "
                     "When the librarian types <postcode> into the postcode box; ... "
                     "When the librarian types <birthdate> into the birth date box; "
                     "When the librarian presses the issue-card button"),
    # adapted, Sect. 4.2: the paper lists the kinds of extra material ("comments, references,
    # descriptions of expected behavior, steps, or testing hints") but gives no concrete step.
    # These add two of those kinds (a reference, a testing hint) to a step of mu1.
    "extra_reference": 'When I set my home station to "Riverside" (see ticket TRN-12)',
    "extra_testing_hint": 'Then my home station should be "Riverside" - also check it in the audit log',
    # adapted, Sect. 4.3 (property: an interface click creates an entity, the outcome checks the
    # creation and the display of its details, then a second actor's event and its own outcome
    # follow in the same scenario: a second When-Then block)
    "singularity_violation": ('Given I am on the room overview screen, When I press "Book", Then the reservation '
                              'should be created and the reservation summary should be displayed, And When the guest '
                              'checks in, Then the Gold Lounge pass should be issued'),
    # adapted, Sect. 4.3 (property: the first behaviour alone, one event and one outcome)
    "singularity_fixed": 'Given I am on the room overview screen, When I press "Book", Then the reservation should be created',
    # adapted, Sect. 4.4 (property: A adds an item to a container and counts one item, without the
    # step that creates the container; B is that creating step, which the paper says another
    # scenario must specify first)
    "address_book_a": 'Given the music app is running, When I add a song, '
                      'Then the playlist contains "1" song',
    "address_book_b": 'Given the music app is running, When I create a playlist, '
                      'Then an empty playlist exists',
    # adapted, Sect. 4.5 (property: a device is on, the user switches it to a mode, and the
    # expected value is left unstated as "...")
    "coffee_machine": 'Given the dishwasher is switched on, When I open the program menu, '
                      'Then the program should be: "..."',
}

# Fixed parts of adapted examples that the questions quote on their own.
STEP = {
    "mu1_event": 'When I set my home station to "Riverside"',
    "mu1_outcome": 'Then my home station should be "Riverside"',
    "signup_first_entry": "When the librarian types <cardholder> into the name box",
    "signup_button": "When the librarian presses the issue-card button",
    "singularity_click": 'When I press "Book"',
    "singularity_two_outcomes": "Then the reservation should be created and the reservation summary should be displayed",
    "coffee_outcome": 'Then the program should be: \"...\"',
    "address_book_outcome": 'Then the playlist contains "1" song',
}

# Generic examples, NOT from the paper (the paper gives none for these properties). They are
# labelled as such wherever a question quotes them.
GENERIC = {
    # Uniqueness: a different value leads to the opposite outcome, so the outcomes are not equivalent
    "opposite_a": 'When I top up card "TC-1042" with "20" credits, Then the top-up should be accepted',
    "opposite_b": 'When I top up card "TC-1042" with "0" credits, Then the top-up should be rejected',
    # Essentiality (When): a second step that only qualifies the first action
    "continuation": "'When I order a pizza' followed by 'And the order is for delivery'",
    # Singularity: a second Then step that only adds a property of the same result
    "same_result": "'Then the order should be placed' followed by 'And the order should contain 3 items'",
}

# ---------------------------------------------------------------------------
# Labels: (label if yes, label if no) for every yes/no question. "yes" always means
# the defect, or the fact that contributes to a defect when code counts the answers.
# ---------------------------------------------------------------------------
LABELS = {
    "extraneous": ("extraneous", "essential"),
    "new_action": ("new_action", "continuation"),
    "given_action": ("action", "state"),
    "multi_purpose_events": ("multi_purpose", "single_purpose"),
    "separate_result": ("separate_result", "same_result"),
    "titles_same": ("same_title", "distinct_title"),
    "ungrounded_reference": ("ungrounded", "domain_knowledge"),
    "unstated_starting_state": ("unstated_state", "no_unstated_state"),
    "vague": ("vague", "clear"),
    "jargon": ("jargon", "no_jargon"),
    "imperative": ("imperative", "declarative"),
    "purpose_unidentifiable": ("purpose_unclear", "purpose_clear"),
    "same_concept": ("synonym", "distinct_concept"),
}

ATTRIBUTE_OF = {
    "role": "Integrity",
    "extraneous": "Essentiality", "new_action": "Essentiality", "given_action": "Essentiality",
    "multi_purpose_events": "Singularity", "separate_result": "Singularity",
    "duplicate": "Uniqueness", "titles_same": "Uniqueness",
    "ungrounded_reference": "Completeness", "unstated_starting_state": "Completeness",
    "establishes": "Completeness",
    "vague": "Clarity", "jargon": "Clarity",
    "imperative": "Focus", "purpose_unidentifiable": "Focus",
    "same_concept": "Ubiquity",
}

# Choice questions: the options that count as the defect. The code gates on the SUM of their
# probabilities, so hesitation between two defect options is not mistaken for uncertainty.
CHOICE_VIOLATIONS = {
    "duplicate": ("same", "same_data_varies"),
    "establishes": ("does_not_establish",),
}
DUPLICATE_VIOLATIONS = CHOICE_VIOLATIONS["duplicate"]

# Questions whose answers only feed the diagnostic Integrity sub-measure (no reason is ever required).
DIAGNOSTIC = {"role"}


# ---------------------------------------------------------------------------
# Integrity — per step (diagnostic sub-measure; the verdict is a rule)
# ---------------------------------------------------------------------------
def role(step):
    return Choice(
        instructions=(
            "Integrity (QABAGE): a BDD scenario is the triple <context, event, outcome>. "
            f"Which of the three does step {step} actually describe? Judge by what the step says, "
            "NOT by its keyword (Given/When/Then/And/But): a step written with Given can describe an event. "
            f"Examples adapted from the paper: in '{PAPER['mu1']}', the Given step is context, the When step is event and the "
            f"Then step is outcome. In '{PAPER['integrity_violation']}', the first step is context and the second "
            "is outcome, and the scenario has no event."),
        criteria={
            "context": "A state or precondition that already holds before the behaviour happens",
            "event": "The action or trigger the scenario is about: something a user or the system does",
            "outcome": "An observable result expected after the event",
            "none": "None of the three: a note, a placeholder, or text that describes nothing",
        })


# ---------------------------------------------------------------------------
# Essentiality — (a) extra material per step; (b) single event, per step, counted in code
# ---------------------------------------------------------------------------
def extraneous(step):
    return YesNo(
        "Essentiality (QABAGE), extra material: each step must state only its context, event or outcome. "
        "Explanations or details such as comments, references, descriptions of expected behaviour, extra steps "
        "or testing hints must be moved to other sections of the feature file. "
        f"Answer yes only if step {step} contains such extra material IN ADDITION to what it states. "
        f"Examples of yes (adapted from the paper): '{PAPER['extra_reference']}' (a reference) and "
        f"'{PAPER['extra_testing_hint']}' "
        "(a testing hint). "
        "Answer no if the step only states one context, event or outcome, even if it is long, imperative, "
        "vague or technical: those are judged by other attributes. Values written as <n> are Scenario "
        "Outline placeholders, never comments. "
        f"Example of no (adapted from the paper): '{STEP['signup_first_entry']}'.")


def new_action(step):
    """Asked for every When step when the scenario has two or more. Code counts the yes answers:
    two or more actions in the event dimension violate Essentiality (paper Sect. 4.2)."""
    return YesNo(
        "Essentiality (QABAGE), single element: the event of a scenario must be a single element. The paper's "
        "violation is an event written as several distinct actions (field entries and a button press), which it "
        "says to separate. "
        f"Answer yes if step {step} states an action of its own, something a user or the system does, that is "
        "separate from the actions in the When steps before it. For the first When step, answer yes if it states "
        "an action at all. "
        f"Example of yes (adapted from the paper): in '{PAPER['signup_event']}', every step states a separate action. "
        "Answer no if the step only continues or qualifies the previous action (its amount, target, manner or "
        "option), or if it states a condition or state (a date, a stock level, a setting) rather than an action. "
        f"Generic example of no (not from the paper): {GENERIC['continuation']}. "
        "An And step is ordinary Gherkin syntax: judge what the step states, never its keyword. "
        "Do not judge whether outcomes serve one purpose (Singularity) or whether the step is imperative (Focus).")


def given_action(step):
    """Asked for every Given step when the scenario has two or more. Code counts the yes answers:
    two or more actions hidden in the context violate Essentiality (paper Sect. 4.2)."""
    return YesNo(
        "Essentiality (QABAGE), single element: the context of a scenario states the preconditions that hold "
        "before its event; several preconditions are normal, because a context often needs more than one fact. "
        f"Answer yes only if step {step} describes an ACTION performed in the scenario (something a user or the "
        "system does, such as scanning a ticket or opening a gate) rather than a state or fact that already holds. "
        "Answer no for states and facts, including a state reached by an earlier action ('I have uploaded the "
        "invoice', 'the card is registered'), and for a reserved place or a valid permit. "
        "An And step is ordinary Gherkin syntax: judge what the step states, never its keyword.")


# ---------------------------------------------------------------------------
# Singularity — the event per scenario; the outcome per Then step, counted in code
# ---------------------------------------------------------------------------
def multi_purpose_events():
    return YesNo(
        "Singularity (QABAGE): every element of a scenario must serve the same single purpose; aggregating "
        "several behaviours into one scenario reduces its accuracy. "
        "Answer yes if the event (When steps) of this scenario triggers more than one independent behaviour, "
        "each of which could be the subject of its own scenario. "
        f"Example of yes (adapted from the paper): '{PAPER['singularity_violation']}': pressing Book and the "
        "guest checking in are two behaviours. "
        "Answer no if all When steps work together toward one behaviour: typing several fields and "
        "pressing issue-card is ONE behaviour (issuing a card); its many steps are judged by Essentiality, not here.")


def separate_result(step):
    """Asked for every Then step. Any yes violates Singularity: the paper's own decomposition
    (Sect. 4.3) splits independent results of one event into scenarios with the same Given and When."""
    return YesNo(
        "Singularity (QABAGE): every element of a scenario must serve the same single purpose. The paper splits "
        "an outcome that checks independent results into separate scenarios with the same Given and When: "
        f"(adapted) '{STEP['singularity_two_outcomes']}' becomes one scenario checking that the reservation is "
        "created and another checking that the reservation summary is displayed. "
        f"Answer yes if step {step} asserts a result that could be verified in a scenario of its own, with the "
        "same Given and When, independently of the results asserted in the Then steps before it; or if the step "
        "itself asserts two such independent results. "
        "Answer no if the step asserts the scenario's first or only result, or only adds a detail of a result "
        "already asserted (its value, amount, count or another property of the same thing). "
        f"Example of no (adapted from the paper): '{STEP['mu1_outcome']}'. "
        f"Generic example of no (not from the paper): {GENERIC['same_result']}. "
        "An And step is ordinary Gherkin syntax: judge what the step asserts, never its keyword.")


# ---------------------------------------------------------------------------
# Uniqueness — per pair of scenarios (same feature file; across files of a suite as a sub-measure)
# ---------------------------------------------------------------------------
def duplicate():
    return Choice(
        instructions=(
            "Uniqueness (QABAGE): a scenario must be neither a full duplicate nor a semantic duplicate of "
            "another. A semantic duplicate reaches the same or an equivalent outcome with a differently worded "
            "event or context. How do scenarios A and B relate? "
            f"Examples adapted from the paper, from one feature: mu1 '{PAPER['mu1']}'; mu2 '{PAPER['mu2']}'; "
            f"mu3 '{PAPER['mu3']}'. "
            "mu1, mu2 and mu3 are semantic duplicates of each other. "
            f"mu4 '{PAPER['mu4']}' is NOT a duplicate of them, because it has a precondition (being on the "
            "station preferences screen) that the others lack, and that precondition changes the scenario. "
            f"Generic example (not from the paper): '{GENERIC['opposite_a']}' and '{GENERIC['opposite_b']}' are "
            "NOT duplicates: the different value leads to the opposite outcome, so the outcomes are not equivalent."),
        criteria={
            "same": "Semantic duplicates: equivalent context, event and outcome; only the wording differs",
            "same_data_varies": ("Semantic duplicates that differ only in concrete data values (card numbers, "
                                 "station names, numbers) and possibly minor wording, like mu1, mu2 and mu3, "
                                 "with equivalent outcomes"),
            "distinct_context": ("Not duplicates: similar event and outcome, but one has a precondition the "
                                 "other lacks, which changes what is tested, like mu4 versus mu1"),
            "different": ("Not duplicates: they test different behaviours or reach different outcomes, including "
                          "when a different value produces a different or opposite outcome (accepted / rejected, "
                          "valid / NOT valid)"),
        })


def titles_same():
    return YesNo(
        "Uniqueness (QABAGE), title level: the paper's first uniqueness check is on scenario titles; two titles "
        "that are fully or semantically equal are a sign that uniqueness is not satisfied. "
        "Answer yes if the titles of scenarios A and B name the same behaviour, word for word or in different "
        "words. Answer no if they name different behaviours, even closely related ones (for example the same "
        "action with a different precondition, or a success and a failure). Judge only the two titles, not the steps.")


# ---------------------------------------------------------------------------
# Completeness — (A) references code could not ground; (B) starting states of outcomes
# ---------------------------------------------------------------------------
def ungrounded_reference(reference, step):
    return YesNo(
        "Completeness (QABAGE), scenario level: a scenario is complete if all the information needed to "
        "understand and follow its steps in order is available. "
        f"Step {step} refers to '{reference}' as something the reader already knows. No earlier step, Background, "
        "feature title or description, scenario title, or other scenario of this feature introduces it. "
        f"Answer yes if a reader of this feature cannot take '{reference}' for granted, so the information "
        "needed to follow the step is missing. "
        f"Answer no if '{reference}' is ordinary knowledge for this feature's domain, something any reader "
        "of the feature assumes exists (for example 'the home page' of a web application, 'the system', or the "
        "account of the logged-in user). "
        "Do not judge vagueness or wording (that is Clarity).")


def unstated_starting_state(step):
    return YesNo(
        "Completeness (QABAGE): a scenario is complete if all the information needed to understand and follow "
        "its steps in order is available. The paper's example (adapted): "
        f"'{PAPER['address_book_a']}' is incomplete unless the feature also specifies how the playlist is created, "
        "because the result 'contains \"1\" song' only follows if the playlist started empty. "
        f"Answer yes if the result asserted in step {step} only follows if something was already true before the "
        "event (a starting amount, count, balance or status) that neither an earlier step of this scenario nor "
        f"the Background states. Example of yes (adapted from the paper): '{STEP['address_book_outcome']}' in "
        "that scenario. "
        "Answer no if the result follows from the steps as written, or does not depend on any starting value. "
        f"Example of no (adapted from the paper): '{STEP['mu1_outcome']}' in '{PAPER['mu1']}': the station "
        "expected is the station that was set.")


def establishes(dependent, step, provider):
    """dependent / provider: the letters "A" or "B" of the two scenarios in the pair call's state."""
    return Choice(
        instructions=(
            f"Completeness (QABAGE): step {step} of scenario {dependent} asserts a result that depends on a "
            "starting state (an amount, count, balance or status) that scenario's own steps do not state. The "
            "paper accepts this when another scenario of the feature specifies how that starting state is "
            f"reached: (adapted) '{PAPER['address_book_a']}' is complete once the feature also contains "
            f"'{PAPER['address_book_b']}'. "
            f"Does the outcome of scenario {provider} establish the starting state that step {step} of scenario "
            f"{dependent} depends on?"),
        criteria={
            "establishes": f"Yes: scenario {provider}'s outcome produces that starting state",
            "does_not_establish": f"No: scenario {provider}'s outcome is about something else, or produces a different state",
        })


# ---------------------------------------------------------------------------
# Clarity — per step
# ---------------------------------------------------------------------------
def vague(step):
    return YesNo(
        "Clarity (QABAGE): a scenario must be written in a non-ambiguous manner. "
        f"Answer yes only if a tester could not check step {step} as written: a value or object it depends on "
        "is left unstated (which form? what amount? some items?), it can be read in more than one way, or "
        "it is not a complete statement. "
        f"Example of yes (adapted from the paper): the step '{STEP['coffee_outcome']}' in "
        f"'{PAPER['coffee_machine']}': the expected behaviour is not stated. "
        "Answer no if the step names a definite state, action or result that a tester can check, even when it "
        "gives no literal value and even if it is short, imperative, technical or misspelled: those are judged "
        "by other attributes. Generic examples of no (not from the paper): 'When I cancel my subscription', "
        "'Then the order should be shipped', 'Given the printer has paper'. "
        f"Example of no (adapted from the paper): '{STEP['mu1_outcome']}'.")


def jargon(step):
    return YesNo(
        "Clarity (QABAGE): technical jargon should be avoided because it negates clarity. "
        f"Answer yes if step {step} uses technical terms a business stakeholder would not understand, such as "
        "code identifiers, database tables, HTTP methods or status codes, CSS or XPath selectors, API "
        "endpoints, or internal component names. "
        "Answer no for business or domain words (including names of the domain's products, currencies or "
        "processes), and for everyday interface words such as page, button or field (interface operation is "
        "judged by Focus). Values written as ⟨value⟩ or ⟨n⟩ are data the program receives or returns: do not "
        "judge them. "
        f"Example of no (adapted from the paper): '{STEP['mu1_event']}'. (The paper gives no example of jargon.)")


# ---------------------------------------------------------------------------
# Focus — per step and per scenario
# ---------------------------------------------------------------------------
def imperative(step):
    return YesNo(
        "Focus (QABAGE): a scenario must be declarative rather than imperative. It describes what should "
        "happen and which requirement it validates, and leaves out how the problem is solved. "
        f"Answer yes if step {step} describes HOW the user operates the interface (entering values into "
        "fields, clicking buttons, navigating) or how the system is implemented, instead of WHAT the user "
        "achieves or what the system does. "
        f"Examples of yes (adapted from the paper): '{STEP['signup_first_entry']}', "
        f"'{STEP['signup_button']}', '{STEP['singularity_click']}'. "
        f"Example of no (adapted from the paper): '{STEP['mu1_event']}'. "
        "Values written as ⟨value⟩ or ⟨n⟩ are data: do not judge them. "
        "Do not judge vagueness or jargon (that is Clarity).")


def purpose_unidentifiable():
    return YesNo(
        "Focus (QABAGE): a clear and focused scenario describes what it should do and which requirement it "
        "is trying to validate. "
        "Answer yes if, from its title and steps, a reader cannot tell which requirement or business rule this "
        "scenario validates. "
        f"Example of yes (adapted from the paper): '{PAPER['coffee_machine']}': the expected behaviour cannot easily be "
        "corresponded to the requirement it is meant to validate. "
        f"Example of no (adapted from the paper): '{PAPER['mu1']}': it validates that a rider can set the home "
        "station. "
        "Answer no whenever the validated behaviour is recognisable, even if the steps are imperative.")


# ---------------------------------------------------------------------------
# Ubiquity — per candidate term pair within a suite
# ---------------------------------------------------------------------------
def same_concept(term_a, term_b):
    return YesNo(
        "Ubiquity (QABAGE): scenarios must use business terms consistently, one name per business concept. "
        f"The state lists steps of this suite that use each term. Answer yes if, in those steps, '{term_a}' and "
        f"'{term_b}' are two different names for the SAME business concept (synonyms), which makes the "
        "terminology inconsistent. "
        "Answer no if they name different concepts (different roles, states, objects or values), if one is a "
        "kind or a part of the other, or if they differ only in grammatical form (singular/plural, tense). "
        "(The paper gives no example for this attribute.)")
