#!/usr/bin/env python3
"""Check the prompt-translator glossary against its package documentation."""

import re
import sys
from pathlib import Path


CANONICAL_HEADING = re.compile(r"^##\s+(\d+)\s+个高杠杆术语词典\s*$", re.MULTILINE)
TERM_ROW = re.compile(r"^\|\s*`([^`]+)`\s*\|", re.MULTILINE)


def fail(errors):
    for error in errors:
        print("FAIL: " + error)
    print(
        "FAIL: %d prompt-translator terminology consistency problem(s)"
        % len(errors)
    )
    return 1


def read(path, errors):
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        errors.append("%s: cannot read: %s" % (path, exc))
        return ""


def canonical_terms(path, text, errors):
    matches = list(CANONICAL_HEADING.finditer(text))
    if len(matches) != 1:
        errors.append(
            "%s: expected exactly one '## <count> 个高杠杆术语词典' heading, found %d"
            % (path, len(matches))
        )
        return set(), None

    heading = matches[0]
    next_heading = re.search(r"^##\s+", text[heading.end():], re.MULTILINE)
    section_end = heading.end() + next_heading.start() if next_heading else len(text)
    section = text[heading.end():section_end]
    terms = [match.group(1).strip() for match in TERM_ROW.finditer(section)]
    declared_count = int(heading.group(1))

    if declared_count != len(terms):
        errors.append(
            "%s: glossary heading declares %d terms but its canonical table has %d (term count mismatch)"
            % (path, declared_count, len(terms))
        )
    if len(set(terms)) != len(terms):
        duplicates = sorted({term for term in terms if terms.count(term) > 1})
        errors.append("%s: canonical glossary has duplicate term(s): %s" % (path, ", ".join(duplicates)))
    return set(terms), declared_count


def require_count(path, text, pattern, label, expected, errors):
    matches = list(re.finditer(pattern, text, re.MULTILINE))
    if len(matches) != 1:
        errors.append(
            "%s: expected exactly one %s count reference, found %d"
            % (path, label, len(matches))
        )
        return
    actual = int(matches[0].group(1))
    if actual != expected:
        errors.append(
            "%s: %s count is %d, canonical count is %d (term count mismatch; terminology consistency failure)"
            % (path, label, actual, expected)
        )


def terms_in_inline_list(line):
    return re.findall(r"`([^`]+)`", line)


def require_inline_list(path, text, pattern, label, expected_terms, errors):
    matches = list(re.finditer(pattern, text, re.MULTILINE))
    if len(matches) != 1:
        errors.append(
            "%s: expected exactly one %s term list, found %d"
            % (path, label, len(matches))
        )
        return
    declared_count = int(matches[0].group(1))
    if declared_count != len(expected_terms):
        errors.append(
            "%s: %s count is %d, canonical count is %d (term count mismatch; terminology consistency failure)"
            % (path, label, declared_count, len(expected_terms))
        )
    listed = set(terms_in_inline_list(matches[0].group(2)))
    missing = sorted(expected_terms - listed)
    extra = sorted(listed - expected_terms)
    if missing:
        errors.append(
            "%s: %s is missing canonical term(s): %s"
            % (path, label, ", ".join("`%s`" % term for term in missing))
        )
    if extra:
        errors.append(
            "%s: %s has non-canonical term(s): %s"
            % (path, label, ", ".join("`%s`" % term for term in extra))
        )


def require_collection(path, text, expected_terms, errors):
    present = set(re.findall(r"`([^`]+)`", text))
    missing = sorted(expected_terms - present)
    if missing:
        errors.append(
            "%s: complete terminology collection is missing canonical term(s): %s"
            % (path, ", ".join("`%s`" % term for term in missing))
        )


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if len(args) > 1:
        print("FAIL: usage: check_consistency.py [PROMPT_TRANSLATOR_PACKAGE_ROOT]")
        return 2

    root = Path(args[0]) if args else Path(__file__).resolve().parents[1]
    examples = root / "references/examples.md"
    skill = root / "SKILL.md"
    readme = root / "README.md"
    errors = []
    examples_text = read(examples, errors)
    skill_text = read(skill, errors)
    readme_text = read(readme, errors)
    if errors:
        return fail(errors)

    terms, canonical_count = canonical_terms(examples, examples_text, errors)
    if canonical_count is None:
        return fail(errors)

    require_count(
        skill,
        skill_text,
        r"references/examples\.md[^\n]*?(\d+)\s*词词典",
        "SKILL glossary",
        canonical_count,
        errors,
    )
    require_count(
        skill,
        skill_text,
        r"(\d+)\s*个高杠杆术语词典",
        "SKILL high-leverage glossary",
        canonical_count,
        errors,
    )
    require_inline_list(
        readme,
        readme_text,
        r"references/examples\.md[^\n]*?for the (\d+) high-leverage terms\s*\(([^)]*)\)",
        "README English term list",
        terms,
        errors,
    )
    require_inline_list(
        readme,
        readme_text,
        r"(\d+) 个高杠杆术语（([^）]*)）[^\n]*见 `references/examples\.md`",
        "README Chinese term list",
        terms,
        errors,
    )
    require_count(
        readme,
        readme_text,
        r"and the (\d+)-term glossary",
        "README English glossary",
        canonical_count,
        errors,
    )
    require_count(
        readme,
        readme_text,
        r"与 (\d+) 个高杠杆术语词典",
        "README Chinese glossary",
        canonical_count,
        errors,
    )
    require_collection(skill, skill_text, terms, errors)
    require_collection(readme, readme_text, terms, errors)

    if errors:
        return fail(errors)
    print(
        "PASS: prompt-translator glossary is consistent (%d canonical terms, README/SKILL collections complete)"
        % canonical_count
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
