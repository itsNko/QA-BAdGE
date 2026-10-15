"""
question_types.py — the two question shapes used in questions.py, as plain dicts.

  YesNo(instructions)             "yes" always means the defect
  Choice(instructions, criteria)  one option out of criteria {option: description}
"""


def YesNo(instructions, criteria=None):
    q = {"type": "yesno", "instructions": instructions}
    if criteria:
        q["criteria"] = criteria
    return q


def Choice(instructions, criteria):
    return {"type": "choice", "instructions": instructions, "criteria": criteria}
