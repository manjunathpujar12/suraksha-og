"""Three-valued eligibility, with explanations scoped to viable alternatives."""

from dataclasses import dataclass, field
import unicodedata


@dataclass
class Result:
    state: str
    supported: list = field(default_factory=list)
    pending: list = field(default_factory=list)
    fields: list = field(default_factory=list)


def evaluate(node, answers):
    if "group" in node:
        parts = [evaluate(item, answers) for item in node["items"]]
        states = [part.state for part in parts]
        if node["group"] == "all":
            state = (
                "no" if "no" in states else "unknown" if "unknown" in states else "yes"
            )
        else:
            state = (
                "yes" if "yes" in states else "unknown" if "unknown" in states else "no"
            )
            parts = [part for part in parts if part.state == state]
        return Result(
            state,
            *[
                sum((getattr(p, k) for p in parts), [])
                for k in ("supported", "pending", "fields")
            ],
        )
    key = node["field"]
    value = answers.get(key)
    if value in (None, "unknown"):
        return Result("unknown", pending=[node["text"]], fields=[key])
    expected = node["value"]
    ok = (
        (expected[0] <= value <= expected[1])
        if node["op"] == "range"
        else value == expected
    )
    return Result("yes", [node["text"]]) if ok else Result("no")


def matches(catalog, answers):
    for scheme in catalog["schemes"]:
        if scheme.get("scheme_status","active") != "active":
            continue
        if answers.get("type", "unknown") not in ("unknown", scheme["kind"]):
            continue
        result = evaluate(scheme["rule"], answers)
        if result.state != "no":
            yield scheme, result


def next_question(catalog, answers):
    if "type" not in answers:
        return "type"
    relevant = {k for _, res in matches(catalog, answers) for k in res.fields}
    return next(
        (k for k in catalog["questions"] if k in relevant and k not in answers), None
    )


def normalize(raw, options, language):
    def clean(s):
        return (
            unicodedata.normalize("NFKC", s)
            .strip()
            .casefold()
            .replace("’", "'")
            .rstrip(".!?।")
            .strip()
        )

    return next(
        (
            key
            for key, label in options.items()
            if clean(raw) in (clean(key), clean(label[language]))
        ),
        None,
    )
