"""Load the dataset and compute the tables and numbers the site shows.

Every number on the site is computed here from the files in data/.
The cached functions return shared objects, so callers copy a table
before changing it.
"""

from __future__ import annotations

import functools
import re
import io
import tomllib
import zipfile
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent
DATA = ROOT / "data"

# Function codes in column order. Evaluate, Research, Cooperate, Support gov.,
# Standards, Monitor, Innovation, Oversight.
FUNCTIONS = ["EVAL", "RES", "INT", "GOV", "STD", "MON", "ECO", "ENF"]

# Display labels for coded values. label() shows any other code with its
# underscores replaced by spaces.
LABELS = {
    "policy_document": "Policy document",
    "executive_instrument": "Executive instrument",
    "statute": "Statute",
    "not_applicable": "Not applicable",
    "hard_law": "Hard law",
    "soft_law": "Soft law",
    "other": "Other",
    "new_dedicated_unit": "New dedicated unit",
    "designated_existing_body": "Existing body designated",
    "coordinator_of_existing_bodies": "Coordinator of existing bodies",
    "network_seat_only": "Network seat only",
    "instrument": "Founding act",
    "resources_and_activity": "Budget, staff, and activity",
    "reported": "Reported",
    "not_found": "Not found",
    "none_dedicated": "No dedicated posts",
    "unreleased_model": "Unreleased models",
    "released_model": "Released models",
    "methods_only": "Methods only",
    "none": "None",
    "unclear": "Unclear",
    "evaluation_report": "Evaluation report",
    "research_output": "Research output",
    "agreement": "Agreement",
    "guidance": "Guidance",
    "joint_testing": "Joint testing",
    "convening": "Convening",
    "international_role": "International role",
    "grant_or_program": "Grant or program",
    "government_support": "Government support",
    "enforcement_action": "Enforcement action",
    "government": "Government",
    "developer": "Developer",
    "secondary": "Secondary",
    "machine": "Machine translation",
    "claude": "Claude",
    "official": "Official translation",
    "full_source": "Checked against full source",
    "stated": "Stated",
    "implied": "Implied",
    "budget": "Budget",
    "unit": "Covers the unit",
    "host_body": "Covers the whole host body",
    "predecessor_body": "Covers the predecessor body",
    "exact": "Exact count",
    "minimum": "Minimum count",
    "approximate": "Approximate count",
    "all_staff": "All staff",
    "technical_staff": "Technical staff",
    "safety_sub_unit": "Safety sub-unit",
    "all_staff_including_concurrent": "All staff, including concurrent posts",
    "dedicated_posts": "Dedicated posts",
    "matches_passage": "Matches the mandate passage",
    "staff": "Staff",
}


def label(value: str) -> str:
    if value in LABELS:
        return LABELS[value]
    return value.replace("_", " ").capitalize() if value else ""


def fmt_date(value: str, precision: str = "day") -> str:
    """Format YYYY-MM-DD as 'Month D, YYYY' at the given date precision."""
    if not value:
        return ""
    try:
        d = date.fromisoformat(value)
    except ValueError:
        return value
    if precision == "none":
        return ""
    if precision in ("month", "day_or_month"):
        # day_or_month marks a first-of-month date that may be known only to the month
        return d.strftime("%B %Y")
    if precision == "year":
        return str(d.year)
    text = f"{d.strftime('%B')} {d.day}, {d.year}"
    if precision == "on_or_before":
        return f"On or before {text}"
    return text


# Unit names as the site shows them, where they differ from units.csv
UNIT_NAME_SHOWN = {"European AI Office": "EU AI Office"}


def _read(name: str) -> pd.DataFrame:
    return pd.read_csv(DATA / name, keep_default_na=False, dtype=str)


@functools.cache
def load() -> dict[str, pd.DataFrame]:
    names = [
        "units", "mandates", "activities", "lists", "codes", "events",
        "milestones", "unit_figures", "network_roles", "reporting_influence",
        "establishment", "unit_evidence", "candidates",
    ]
    d = {n: _read(f"{n}.csv") for n in names}

    # The site calls the EU's unit the EU AI Office. Quotes keep the name as written.
    d["units"]["unit_name"] = d["units"].unit_name.replace(UNIT_NAME_SHOWN)
    u = d["units"]
    u = u[u.in_scope == "true"].copy()
    u = u.sort_values(["established_date", "unit_id"]).reset_index(drop=True)
    d["units_in"] = u

    m = d["mandates"]
    d["passages"] = m[m.passage_id != ""].copy()
    d["counted_passages"] = d["passages"][d["passages"].counted == "true"].copy()

    a = d["activities"]
    d["counted_activities"] = a[a.counted == "true"].copy()

    fn = d["codes"]
    d["function_labels"] = dict(
        zip(fn[fn.dimension == "function"].code, fn[fn.dimension == "function"].label)
    )
    return d


def unit_order(d) -> list[str]:
    return d["units_in"].unit_id.tolist()


def unit_names(d) -> dict[str, str]:
    u = d["units"]
    return dict(zip(u.unit_id, u.jurisdiction))


def list_values(d, record_type: str, list_type: str) -> pd.DataFrame:
    L = d["lists"]
    return L[(L.record_type == record_type) & (L.list_type == list_type)]


@functools.cache
def content_text() -> dict:
    with open(ROOT / "content.toml", "rb") as f:
        return tomllib.load(f)


# ---------------------------------------------------------------- units and mandates


def powers_text(row) -> str:
    if row.statutory_powers_over_developers == "true":
        return "Held by the unit"
    if row.parent_powers_over_developers == "yes":
        return f"Held by a body above the unit ({row.parent_powers_holder})"
    return label(row.parent_powers_over_developers) or "None found"


def units_table(d) -> pd.DataFrame:
    u = d["units_in"]
    parents = list_values(d, "unit", "parent_body")
    placed = parents.groupby("record_id").value.apply(" and ".join)
    rows = []
    for r in u.itertuples():
        rows.append({
            "Unit": f"{r.jurisdiction}, {r.unit_name}",
            "Announced": fmt_date(r.announced_date),
            "Established": fmt_date(r.established_date),
            "Established by": label(r.established_route),
            "Legal basis": label(r.legal_basis_type),
            "Powers over developers": powers_text(r),
            "Placed in or under": placed.get(r.unit_id, ""),
            "Build": label(r.build_type),
            "Five Eyes": "Yes" if r.five_eyes == "true" else "No",
        })
    return pd.DataFrame(rows)


def legal_status_table(d) -> pd.DataFrame:
    p = d["counted_passages"]
    names = unit_names(d)
    rows = []
    for un in unit_order(d):
        sub = p[p[f"unit_{un}"] == "true"]
        vc = sub.doc_legislative_status.value_counts()
        rows.append({
            "Unit": names[un],
            "Counted passages": len(sub),
            "Hard law": int(vc.get("hard_law", 0)),
            "Soft law": int(vc.get("soft_law", 0)),
            "Other": int(vc.get("other", 0)),
            "Documents": ", ".join(sorted(sub.doc_id.unique())),
        })
    return pd.DataFrame(rows)


ACCESS_READINGS = [
    "testing_before_release", "model_access_and_testing_before_release",
    "model_access", "release_timing_unclear",
]


def access_passages(d) -> pd.DataFrame:
    p = d["passages"]
    return p[p.access_reading.isin(ACCESS_READINGS)].copy()


def passage_units(row, d) -> list[str]:
    get = row.get if isinstance(row, dict) else (lambda k: getattr(row, k, ""))
    return [u for u in d["units"].unit_id if get(f"unit_{u}") == "true"]


# ---------------------------------------------------------------- activities and access


def agreement_pairs(d) -> pd.DataFrame:
    a = d["counted_activities"]
    ag = a[(a.activity_type == "agreement") & (a.agreement_form == "bilateral")]
    dev = list_values(d, "activity", "developer")
    x = dev.merge(ag[["activity_id", "unit_id", "date", "source_url", "source_title"]],
                  left_on="record_id", right_on="activity_id")
    x = x.sort_values("date")
    first = x.groupby(["unit_id", "value"], as_index=False).first()
    first["Unit"] = first.unit_id.map(unit_names(d))
    first["First year"] = first.date.str[:4]
    return first.rename(columns={"value": "Developer"})


MATRIX_STATES = ["Mandate and activity", "Mandate only", "Activity only", "Neither"]


# Short function names for the mandate grid's column headers.
FUNCTION_SHORT = {"EVAL": "Evaluate", "RES": "Research", "INT": "Cooperate", "GOV": "Support gov.",
                  "STD": "Standards", "MON": "Monitor", "ECO": "Innovation", "ENF": "Oversight"}

BEFORE_RELEASE_READS = ["testing_before_release", "model_access_and_testing_before_release"]


def mandate_activity_matrix(d) -> pd.DataFrame:
    """One row per unit and function, with counted mandate passages, counted activity records,
    the cell's state, and how many of the passages mention pre-release testing."""
    p = d["counted_passages"]
    a = d["counted_activities"]
    br = p.access_reading.isin(BEFORE_RELEASE_READS)
    names = unit_names(d)
    rows = []
    for un in unit_order(d):
        for f in FUNCTIONS:
            hit = (p[f"unit_{un}"] == "true") & (p[f"function_{f}"] == "true")
            mand = int(hit.sum())
            mand_br = int((hit & br).sum())
            act = int(((a.unit_id == un) & (a[f"function_{f}"] == "true")).sum())
            state = (
                MATRIX_STATES[0] if mand and act else
                MATRIX_STATES[1] if mand else
                MATRIX_STATES[2] if act else MATRIX_STATES[3]
            )
            rows.append({
                "unit_id": un, "Unit": names[un], "code": f,
                "Function": d["function_labels"].get(f, f), "Column": FUNCTION_SHORT[f],
                "Mandate passages": mand, "Activity records": act, "State": state,
                "Before release passages": mand_br,
            })
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- prose helpers

# Short forms used in running text. Units not listed use their jurisdiction name.
SHORT_NAMES = {"United Kingdom": "UK", "United States": "US", "European Union": "EU"}
_NEEDS_ARTICLE = set(SHORT_NAMES.values())
_WORDS = "zero one two three four five six seven eight nine ten eleven twelve".split()


def word(n: int) -> str:
    """Spell out 0 to 12 as words. Other numbers stay as digits."""
    return _WORDS[n] if 0 <= n < len(_WORDS) else str(n)


def join_and(items: list[str], conj: str = "and") -> str:
    items = list(items)
    if len(items) <= 1:
        return "".join(items)
    if len(items) == 2:
        return f"{items[0]} {conj} {items[1]}"
    return ", ".join(items[:-1]) + f", {conj} {items[-1]}"


def short_name(d, unit_id: str) -> str:
    name = unit_names(d)[unit_id]
    return SHORT_NAMES.get(name, name)


def units_prose(d, unit_ids, conj: str = "and") -> str:
    """Join the units' short names in establishment order, with "the" where a name needs it
    ("the UK and US")."""
    order = {u: i for i, u in enumerate(unit_order(d))}
    names = [short_name(d, u) for u in sorted(unit_ids, key=lambda u: order.get(u, 99))]
    out = []
    for i, n in enumerate(names):
        prev_has = i > 0 and names[i - 1] in _NEEDS_ARTICLE
        out.append(f"the {n}" if n in _NEEDS_ARTICLE and not prev_has else n)
    return join_and(out, conj)


# Unit names for running text. aisi_prose() groups the country AISIs as
# "the AISIs of Japan, Korea, and Australia".
AISI_NAMED = {"GBR": "the UK AISI", "USA": "CAISSI", "EU": "the EU AI Office", "FRA": "INESIA",
              "DEU": "AISI Germany"}
AISI_LONG = {"FRA": "France's National Institute for the Evaluation and Security of Artificial Intelligence (INESIA)"}
AISI_COUNTRY = {"JPN": ("Japan", "the Japan AISI"), "SGP": ("Singapore", "the Singapore AISI"),
                "CAN": ("Canada", "Canada's institute"), "KOR": ("Korea", "the Korea AISI"),
                "AUS": ("Australia", "the Australian AISI")}


def aisi_name(unit_id: str, long: bool = False) -> str:
    """The unit's name for running text, with "the" where it needs one ("the UK AISI", "CAISSI").
    With long, the full name where one is defined."""
    if long and unit_id in AISI_LONG:
        return AISI_LONG[unit_id]
    return AISI_NAMED.get(unit_id) or AISI_COUNTRY[unit_id][1]


def aisi_label(unit_id: str) -> str:
    """The unit's name without an article, for lists and tables ('UK AISI', 'Australian AISI')."""
    return aisi_name(unit_id).removeprefix("the ")


def aisi_prose(d, unit_ids, conj: str = "and", long: bool = False) -> str:
    """Join unit names for running text, in establishment order. Two or more country AISIs are
    grouped at the end as "the AISIs of Japan and Korea"."""
    order = {u: i for i, u in enumerate(unit_order(d))}
    ids = sorted(unit_ids, key=lambda u: order.get(u, 99))
    countries = [u for u in ids if u in AISI_COUNTRY]
    if len(countries) < 2:
        return join_and([aisi_name(u, long) for u in ids], conj)
    named = [aisi_name(u, long) for u in ids if u not in AISI_COUNTRY]
    return join_and(named + ["the AISIs of " + join_and([AISI_COUNTRY[u][0] for u in countries])], conj)


def month_year(value: str) -> str:
    try:
        return date.fromisoformat(value).strftime("%B %Y")
    except ValueError:
        return value


# ---------------------------------------------------------------- overview and staff

# What a unit's records show about access to models, from most to least.
ACCESS_SUMMARY = {
    "before_release": "Pre-release models",
    "before_release_secondary": "Pre-release models, secondary source",
    "released": "Public models",
    "methods": "Methods only",
    "none": "None yet",
}


def access_summary(d) -> dict[str, str]:
    """Each unit's furthest documented access to models. Values are before_release,
    before_release_secondary, released, methods, or none."""
    a = d["counted_activities"]
    out = {}
    for un in unit_order(d):
        sub = a[a.unit_id == un]
        pre = sub[sub.access_level == "unreleased_model"]
        if (pre.source_type != "secondary").any():
            out[un] = "before_release"
        elif len(pre):
            out[un] = "before_release_secondary"
        elif (sub.access_level == "released_model").any():
            out[un] = "released"
        elif (sub.access_level == "methods_only").any():
            out[un] = "methods"
        else:
            out[un] = "none"
    return out


def secondary_only_notes(d) -> list[str]:
    """One sentence per unit whose only pre-release test records are secondary."""
    a = d["counted_activities"]
    pubs = list_values(d, "activity", "publisher")
    out = []
    for un, key in access_summary(d).items():
        if key != "before_release_secondary":
            continue
        pre = a[(a.unit_id == un) & (a.access_level == "unreleased_model")]
        who = sorted(set(pubs[pubs.record_id.isin(pre.activity_id)].value))
        n = len(pre)
        rec = "record" if n == 1 else "records"
        src = f"a secondary source, {join_and(who)}" if who else "a secondary source"
        out.append(f"{short_name(d, un)}'s {word(n)} {rec} of a test before release "
                   f"{'comes' if n == 1 else 'come'} from {src}.")
    return out


STAFF_SCOPES = ["all_staff", "all_staff_including_concurrent"]


def low_staff_ids(d) -> list[str]:
    """Units that report staff with a sixth or less of the UK's staff per mandated function."""
    st_tab = staff_table(d)
    uk = st_tab[st_tab.unit_id == "GBR"]
    if not len(uk):
        return []
    cut = uk.per_function.iloc[0] / 6
    return st_tab[(st_tab.unit_id != "GBR") & (st_tab.per_function <= cut)].unit_id.tolist()


def staff_table(d) -> pd.DataFrame:
    """Units that report a whole-unit staff count, with staff per mandated function.

    Uses each unit's most recent figure whose scope is the whole unit. Mandated
    functions are those carried by at least one counted mandate passage.
    """
    f = d["unit_figures"]
    s = f[(f.figure_type == "staff") & f.staff_scope.isin(STAFF_SCOPES) & (f.value != "")]
    mat = mandate_activity_matrix(d)
    mandated = mat[mat["Mandate passages"] > 0]
    acc = access_summary(d)
    rows = []
    for un in unit_order(d):
        fig = s[s.unit_id == un].sort_values("date")
        if fig.empty:
            continue
        x = fig.iloc[-1]
        m = mandated[mandated.unit_id == un]
        n_m = len(m)
        staff = int(float(x.value))
        rows.append({
            "unit_id": un, "Unit": unit_names(d)[un], "figure_id": x.figure_id,
            "staff": staff, "count_type": x.count_type, "source_type": x.source_type,
            "mandated": n_m, "acted_on": int((m["Activity records"] > 0).sum()),
            "per_function": staff / n_m if n_m else float("nan"),
            "access": acc[un],
        })
    return pd.DataFrame(rows)


def record_ref(d, record_id: str) -> tuple[str, str]:
    """(url, date) of a mandate passage or activity record, for citations."""
    p = d["passages"]
    hit = p[p.passage_id == record_id]
    if len(hit):
        return hit.doc_url.iloc[0], hit.doc_date.iloc[0]
    a = d["activities"]
    hit = a[a.activity_id == record_id]
    if len(hit):
        return hit.source_url.iloc[0], hit.date.iloc[0]
    raise KeyError(f"content.toml cites {record_id}, which is not in data/")


def timeline(d, entries: list[dict]) -> list[dict]:
    """Timeline entries from content.toml. An entry's month is its own month field when set,
    otherwise the month of its first cited record."""
    out = []
    for e in entries:
        cites, when, first, records = [], e.get("month", ""), "", []
        for c in e["cites"]:
            url = c.get("url", "")
            if c.get("record"):
                url, dt = record_ref(d, c["record"])
                when = when or month_year(dt)
                first = first or dt
                records.append(c["record"])
            cites.append({"label": c["label"], "url": url, "ref": c.get("ref", "")})
        # Position on the time axis is the first cited record's date, else the entry's month
        at = pd.Timestamp(first) if first else pd.to_datetime(when, format="%B %Y")
        out.append({"month": when, "text": e["text"], "cites": cites, "records": records, "date": at})
    return out


# ---------------------------------------------------------------- citations


def citation(d, table: str, record_id: str) -> tuple[str, str]:
    """Return a record's author-year label ("Publisher, YYYY") and URL. Activities name their
    publishers, mandate passages their document's issuer, and developer statements their developer.
    A record without a name uses its title."""
    def names(record_type, rid):
        v = list_values(d, record_type, "publisher" if record_type == "activity" else "issuer")
        got = v[v.record_id == rid].value.tolist()
        return got[0] if len(got) == 1 else (join_and(got) if len(got) == 2 else
                                               f"{got[0]} and others" if got else "")

    if table == "activities":
        r = d["activities"].set_index("activity_id").loc[record_id]
        who, year, url = names("activity", record_id) or r.source_title, r.date[:4], r.source_url
    elif table == "passages":
        r = d["passages"].set_index("passage_id").loc[record_id]
        who, year, url = names("document", r.doc_id) or r.doc_title, r.doc_date[:4], r.doc_url
    elif table == "reporting_influence":
        r = d["reporting_influence"].set_index("influence_id").loc[record_id]
        linked = d["activities"].set_index("activity_id").date.get(r.record_id, "")
        who, year, url = r.developer, linked[:4], r.source_url
    elif table == "unit_figures":
        r = d["unit_figures"].set_index("figure_id").loc[record_id]
        if r.passage_id:
            return citation(d, "passages", r.passage_id)
        from urllib.parse import urlparse
        who = (content_text().get("source_names", {}).get(r.source_url)
               or urlparse(r.source_url).netloc.removeprefix("www."))
        year, url = r.date[:4], r.source_url
    elif table in ("milestones", "events"):
        key = "milestone_id" if table == "milestones" else "event_id"
        r = d[table].set_index(key).loc[record_id]
        if table == "milestones" and r.passage_id:
            return citation(d, "passages", r.passage_id)
        from urllib.parse import urlparse
        who = urlparse(r.source_url).netloc.removeprefix("www.")
        year, url = (r.date if table == "milestones" else r.start_date)[:4], r.source_url
    else:
        raise ValueError(table)
    return f"{who}, {year or 'n.d.'}", url


# ---------------------------------------------------------------- mandates page


def unmatched_pairs(d) -> pd.DataFrame:
    """Mandated unit and function pairs with no counted activity record."""
    mat = mandate_activity_matrix(d)
    return mat[(mat["Mandate passages"] > 0) & (mat["Activity records"] == 0)]


POWER_GROUPS = [
    ("soft", "Soft unit", "Unit itself does not have legal powers"),
    ("soft_hard_parent", "Soft unit, hard parent", "Parent body has legal powers instead"),
    ("hard", "Hard unit", "Unit itself has legal powers"),
]


def power_group(row) -> str:
    if row.statutory_powers_over_developers == "true":
        return "hard"
    if row.parent_powers_over_developers == "yes":
        return "soft_hard_parent"
    return "soft"


def power_groups(d) -> pd.DataFrame:
    """Units grouped by where legal powers over developers sit (soft unit, soft unit with a
    hard parent, hard unit), with how many units in each group have a pre-release test record."""
    acc = access_summary(d)
    u = d["units_in"].assign(group=lambda x: [power_group(r) for r in x.itertuples()])
    rows = []
    for key, name, desc in POWER_GROUPS:
        g = u[u.group == key]
        test = [r.unit_id for r in g.itertuples() if acc[r.unit_id] == "before_release"]
        rows.append({"key": key, "Group": name, "Where powers sit": desc,
                     "Units": join_and([r.jurisdiction for r in g.itertuples()]),
                     "n_units": len(g), "n_test": len(test), "test_units": test})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- staff page


def budget_table(d) -> pd.DataFrame:
    f = d["unit_figures"]
    b = f[f.figure_type == "budget"]
    order = {u: i for i, u in enumerate(unit_order(d))}
    b = b.assign(_o=b.unit_id.map(order)).sort_values(["_o", "date", "figure_id"])
    rows = []
    for r in b.itertuples():
        period = (f"{r.period_start} to {r.period_end}" if r.period_start and r.period_end != r.period_start
                  else r.period_start)
        rows.append({
            "figure_id": r.figure_id, "unit_id": r.unit_id, "Unit": unit_names(d)[r.unit_id],
            "Amount": f"{r.currency} {int(float(r.value)):,}" if r.value else "",
            "Kind": label(r.budget_kind), "Scope": label(r.budget_scope),
            "Period": period, "Date": fmt_date(r.date, r.date_precision),
            "Source": label(r.source_type),
        })
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- access page


def prerelease_records(d) -> pd.DataFrame:
    a = d["counted_activities"]
    return a[a.access_level == "unreleased_model"].sort_values(["date", "activity_id"])


# Access timeline states, from least to most access.
LANE_STATES = ["None", "Shared methods", "Public models", "Pre-release models, secondary source", "Pre-release models"]


def data_cutoff() -> pd.Timestamp:
    from datetime import datetime
    return pd.Timestamp(datetime.strptime(content_text()["site"]["data_as_of"], "%B %d, %Y"))


def access_lanes(d) -> pd.DataFrame:
    """One lane per unit from its establishment to the data cutoff, split into segments.

    A segment starts where a counted record first shows a more advanced access to models
    than any earlier record of that unit, so each lane only steps up. Records dated before
    the unit was established count from its establishment.
    """
    a = d["counted_activities"].copy()
    level = {"methods_only": 1, "released_model": 2}
    a["rank"] = a.access_level.map(level)
    a.loc[a.access_level == "unreleased_model", "rank"] = [
        4 if s != "secondary" else 3 for s in a[a.access_level == "unreleased_model"].source_type]
    a = a.dropna(subset=["rank"]).sort_values(["date", "activity_id"])
    end = data_cutoff()
    rows = []
    for r in d["units_in"].itertuples():
        start = pd.Timestamp(r.established_date)
        cur, since, rec = 0, start, ""
        for x in a[a.unit_id == r.unit_id].itertuples():
            if x.rank <= cur:
                continue
            t = max(pd.Timestamp(x.date), start)
            if t > since:
                rows.append((r.unit_id, r.jurisdiction, LANE_STATES[cur], since, t, rec))
            cur, since, rec = int(x.rank), t, x.activity_id
        rows.append((r.unit_id, r.jurisdiction, LANE_STATES[cur], since, end, rec))
    out = pd.DataFrame(rows, columns=["unit_id", "Unit", "Access", "start", "end", "record_id"])
    out["From"] = out.start.dt.strftime("%B %Y")
    return out


def agreement_grid(d) -> pd.DataFrame:
    """Every unit and developer, with the year of their first bilateral agreement (or '')
    and whether that unit has a primary record of a pre-release test of that developer's model."""
    pairs = agreement_pairs(d)
    pr = prerelease_records(d)
    pr = pr[pr.source_type != "secondary"]
    dev = list_values(d, "activity", "developer")
    tested = set(zip(pr.merge(dev, left_on="activity_id", right_on="record_id").unit_id,
                     pr.merge(dev, left_on="activity_id", right_on="record_id").value))
    devs = pairs.groupby("Developer").size().sort_values(ascending=False, kind="stable")
    devs = sorted(devs.index, key=lambda x: (-devs[x], x))
    first = {(r.unit_id, r.Developer): r.for_year for r in pairs.assign(for_year=pairs["First year"]).itertuples()}
    rows = []
    for un in unit_order(d):
        for dv in devs:
            rows.append({"unit_id": un, "Unit": unit_names(d)[un], "Developer": dv,
                         "First signed": first.get((un, dv), ""),
                         "Tested before release": (un, dv) in tested})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- why page

# Phrases about when a model was tested, highlighted in quotes on the site. The pattern
# belongs to the site and is not a code in the dataset.
RELEASE_TIMING = re.compile(
    r"pre-?deployment|pre-?release|unreleased|early access|"
    r"(?:before|prior to|ahead of) (?:its |their |the |public )*(?:release|deployment|launch|being released)|"
    r"not yet (?:publicly )?(?:available|released)", re.I)


def highlight_terms(d) -> dict[str, list[str]]:
    """Map each activity record ID to the values in its developer and model_tested lists."""
    out: dict[str, list[str]] = {}
    for kind in ("developer", "model_tested"):
        for r in list_values(d, "activity", kind).itertuples():
            out.setdefault(r.record_id, []).append(r.value)
    return out


NEAR_EVENT_DAYS = 10


def announcement_proximity(d) -> pd.DataFrame:
    """Days from each unit's announcement to the nearest summit or Network meeting
    (0 when it falls within the event's dates)."""
    ev = d["events"].copy()
    ev["s"] = pd.to_datetime(ev.start_date)
    ev["e"] = pd.to_datetime(ev.end_date.replace("", None)).fillna(ev["s"])
    m = d["milestones"]
    m = m[m.milestone_type == "announced"].sort_values("date").drop_duplicates("entity_id")
    prec = dict(zip(m.entity_id, m.date_precision))
    rows = []
    for r in d["units_in"].itertuples():
        a = pd.Timestamp(r.announced_date)
        days = ev.apply(lambda x: 0 if x.s <= a <= x.e else min(abs((a - x.s).days), abs((a - x.e).days)), axis=1)
        i = days.idxmin()
        # A date known only to the month is stored as its first day, so the gap is a minimum.
        rough = ev.date_precision[i] != "day" or prec.get(r.unit_id, "day") != "day"
        rows.append({"unit_id": r.unit_id, "Unit": r.jurisdiction,
                     "Announced": fmt_date(r.announced_date, prec.get(r.unit_id, "day")),
                     "Nearest summit or meeting": ev.event_name[i],
                     "Event date": fmt_date(ev.start_date[i], ev.date_precision[i]),
                     "Days apart": int(days[i]), "At least": rough})
    return pd.DataFrame(rows)


def announcement_timeline(d, gap_days: float) -> pd.DataFrame:
    """Unit announcements and summits or Network meetings on one time line.

    Each row has its date and a label date. Label dates are pushed later where two labels on
    the same side would sit closer than gap_days, so labels do not overlap. A unit is 'near'
    when it was announced within NEAR_EVENT_DAYS of its nearest event.
    """
    prox = announcement_proximity(d).set_index("unit_id")
    m = d["milestones"]
    m = m[m.milestone_type == "announced"].set_index("entity_id")
    rows = []
    for r in d["units_in"].itertuples():
        ms = m.loc[r.unit_id]
        rows.append({"id": ms.milestone_id, "kind": "unit", "unit_id": r.unit_id, "Label": r.jurisdiction,
                     "date": pd.Timestamp(r.announced_date), "When": fmt_date(ms.date, ms.date_precision),
                     "near": int(prox.loc[r.unit_id, "Days apart"]) <= NEAR_EVENT_DAYS,
                     "Nearest": prox.loc[r.unit_id, "Nearest summit or meeting"],
                     "Days apart": int(prox.loc[r.unit_id, "Days apart"]),
                     "Gap": ("at least " if prox.loc[r.unit_id, "At least"] else "")
                            + f"{int(prox.loc[r.unit_id, 'Days apart'])} days"})
    for e in d["events"].itertuples():
        rows.append({"id": e.event_id, "kind": "event", "unit_id": "", "Label": e.event_name,
                     "date": pd.Timestamp(e.start_date), "When": fmt_date(e.start_date, e.date_precision),
                     "near": False, "Nearest": "", "Days apart": None, "Gap": ""})
    out = pd.DataFrame(rows).sort_values(["kind", "date", "Label"]).reset_index(drop=True)
    out["label_date"] = out.date
    for kind in ("unit", "event"):
        last = None
        for i in out.index[out.kind == kind]:
            t = out.at[i, "date"]
            if last is not None and (t - last).days < gap_days:
                t = last + pd.Timedelta(days=round(gap_days))
            out.at[i, "label_date"] = last = t
    return out


def agreement_no_primary_ids(d) -> list[str]:
    """Units with a bilateral developer agreement but no primary pre-release test record."""
    a = d["counted_activities"]
    pr = a[(a.access_level == "unreleased_model") & (a.source_type != "secondary")]
    signed = set(agreement_pairs(d).unit_id)
    return [u for u in unit_order(d) if u in signed and u not in set(pr.unit_id)]


def near_event_groups(d) -> list[dict]:
    """For each summit or Network meeting, the units announced within NEAR_EVENT_DAYS of it."""
    prox = announcement_proximity(d)
    near = prox[prox["Days apart"] <= NEAR_EVENT_DAYS]
    ev = d["events"].set_index("event_name")
    out = []
    for name, g in near.groupby("Nearest summit or meeting", sort=False):
        out.append({"event_id": ev.loc[name, "event_id"], "event": name, "units": g.unit_id.tolist(),
                    "max_days": int(g["Days apart"].max())})
    return sorted(out, key=lambda x: ev.loc[x["event"], "start_date"])


CONDITIONS = [("early", "Founded early"), ("agree", "Signed developer agreements"), ("five", "Five Eyes member")]


EARLY_MONTHS = 3


def early_units(d, months: int = EARLY_MONTHS) -> list[str]:
    """Units announced within the given number of months of the UK's unit."""
    u = d["units_in"].set_index("unit_id")
    uk = pd.Timestamp(u.loc["GBR", "announced_date"])
    return [x for x in unit_order(d) if pd.Timestamp(u.loc[x, "announced_date"]) <= uk + pd.DateOffset(months=months)]


def early_window(d) -> dict:
    """How many months the 'founded early' window can widen, up to 24, before another unit
    falls inside it, and the units that join one month later."""
    base = set(early_units(d))
    m = EARLY_MONTHS
    while set(early_units(d, m + 1)) == base and m < 24:
        m += 1
    joined = [x for x in early_units(d, m + 1) if x not in base]
    return {"stable": m, "next": m + 1, "joined": joined}


def unit_conditions(d) -> dict[str, dict[str, bool]]:
    """For each unit, whether it was founded early (announced within EARLY_MONTHS of the UK's
    unit), signed a developer agreement, and belongs to the Five Eyes."""
    u = d["units_in"].set_index("unit_id")
    early = set(early_units(d))
    signed = set(agreement_pairs(d).unit_id)
    return {x: {"early": x in early,
                "agree": x in signed,
                "five": u.loc[x, "five_eyes"] == "true"} for x in unit_order(d)}


def condition_test(d) -> pd.DataFrame:
    """For each condition (founded early, signed a developer agreement, Five Eyes member), the
    other units that have it and which of them have a primary record of a pre-release test."""
    acc = access_summary(d)
    cond = unit_conditions(d)
    others = [x for x in unit_order(d) if x != "GBR"]
    rows = []
    cap = lambda t: t[:1].upper() + t[1:]
    for key, label in CONDITIONS:
        units = [x for x in others if cond[x][key]]
        test = [x for x in units if acc[x] == "before_release"]
        # Five Eyes is a condition of the country, so that row names countries
        names = units_prose(d, units) if key == "five" else aisi_prose(d, units)
        rows.append({"Condition": label, "Other units with it": cap(names),
                     "Of those, conduct pre-release testing": cap(units_prose(d, test)) or "None",
                     "n_units": len(units), "n_test": len(test)})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- numbers


@functools.cache
def metrics() -> dict:
    """Values that content.toml can insert as {name}, all computed from data/."""
    d = load()
    a = d["counted_activities"]
    pr = a[a.access_level == "unreleased_model"]
    mat = mandate_activity_matrix(d)
    mandated = mat[mat["Mandate passages"] > 0]
    pairs = agreement_pairs(d)
    no_own_powers = int((d["units_in"].statutory_powers_over_developers != "true").sum())

    tr = translation_counts().sum(axis=0)

    # Values for the overview and findings text
    units = d["units_in"]
    p = d["counted_passages"]
    n_units = len(units)
    eval_units = [u for u in unit_order(d) if ((p[f"unit_{u}"] == "true") & (p.function_EVAL == "true")).any()]
    br = p[p.access_reading.isin(BEFORE_RELEASE_READS)]
    br_units = [u for u in unit_order(d) if (br[f"unit_{u}"] == "true").any()]
    primary_units = sorted(set(pr[pr.source_type != "secondary"].unit_id))
    devs = list_values(d, "activity", "developer")
    pr_devs = sorted(set(devs[devs.record_id.isin(pr.activity_id)].value))
    low_staff = low_staff_ids(d)
    powers = units[units.statutory_powers_over_developers == "true"].unit_id.tolist()
    enf = a[a.unit_id.isin(powers) & (a.activity_type == "enforcement_action")].sort_values("date")
    # "the UK has 18, the US 7, and Australia 1, from a secondary source"
    pr_counts = []
    for u in unit_order(d):
        ru = pr[pr.unit_id == u]
        if not len(ru):
            continue
        name = units_prose(d, [u])
        part = f"{name} has {len(ru)}" if not pr_counts else f"{name} {len(ru)}"
        if (ru.source_type == "secondary").all():
            part += ", from a secondary source"
        pr_counts.append(part)
    staff = staff_table(d)
    uk_pf = staff[staff.unit_id == "GBR"].per_function.iloc[0] if (staff.unit_id == "GBR").any() else float("nan")
    low_pf = [round(x) for x in staff[staff.unit_id.isin(low_staff)].per_function]
    unmatched = unmatched_pairs(d)
    newest = unit_order(d)[-1]
    newest_gap = unmatched[unmatched.unit_id == newest]
    ew = early_window(d)
    members = units[units.network_member == "true"].unit_id.tolist()
    non_members = units[units.network_member != "true"].unit_id.tolist()
    return {
        "n_units_word": word(n_units),
        "eval_units_phrase": f"all {word(n_units)}" if len(eval_units) == n_units
        else f"{word(len(eval_units))} of {word(n_units)}",
        "eval_units_phrase_cap": (f"All {word(n_units)}" if len(eval_units) == n_units
        else f"{word(len(eval_units)).capitalize()} of {word(n_units)}"),
        "n_counted_documents": p.doc_id.nunique(),
        "prerelease_primary_units": aisi_prose(d, primary_units),
        "prerelease_developers": join_and(pr_devs),
        "before_release_mandate_units": aisi_prose(d, br_units),
        "agreement_no_primary_units": aisi_prose(d, agreement_no_primary_ids(d)),
        "prerelease_primary_units_or": aisi_prose(d, primary_units, "or"),
        "prerelease_developers_or": join_and(pr_devs, "or"),
        "first_prerelease_month": month_year(pr[pr.source_type != "secondary"].date.min()),
        "n_public_only_word": word(sum(v == "released" for v in access_summary(d).values())),
        "secondary_prerelease_note": " ".join(secondary_only_notes(d)),
        "n_activity_only": int((mat.State == "Activity only").sum()),
        "low_staff_units": aisi_prose(d, low_staff),
        "powers_units": aisi_prose(d, powers),
        "first_enforcement_month": month_year(enf.date.iloc[0]) if len(enf) else "",
        "n_network_members_word": word(len(members)),
        "non_member_units": units_prose(d, non_members),
        "data_as_of": content_text()["site"]["data_as_of"],
        "n_functions": len(FUNCTIONS),
        "n_near_event_word": word(int((announcement_proximity(d)["Days apart"] <= NEAR_EVENT_DAYS).sum())),
        "near_event_days_word": word(NEAR_EVENT_DAYS),
        "n_influence": len(d["reporting_influence"]),
        "n_influence_docs": d["reporting_influence"].source_url.nunique(),
        "influence_developers": join_and(sorted(set(d["reporting_influence"].developer))),
        "n_unmatched_pairs": len(mandated) - int((mandated["Activity records"] > 0).sum()),
        "n_translations_machine": int(tr.get("machine", 0)),
        "n_translations_claude": int(tr.get("claude", 0)),
        "n_translations_official": int(tr.get("official", 0)),
        # Translations made with AI, by the research agent, a browser, or Claude
        "n_translations_ai": int(tr.get("machine", 0) + tr.get("claude", 0)),
        **translation_phrases(),
        "n_units": len(d["units_in"]),
        "n_documents": d["passages"].doc_id.nunique(),
        "n_passages": len(d["passages"]),
        "n_counted_passages": len(d["counted_passages"]),
        "n_activities": len(d["activities"]),
        "n_counted_activities": len(a),
        "n_prerelease_records": len(pr),
        "n_prerelease_primary": int((pr.source_type != "secondary").sum()),
        "n_pairs": len(mandated),
        "n_pairs_active": int((mandated["Activity records"] > 0).sum()),
        "n_budget_units": int((d["units_in"].budget_status == "reported").sum()),
        "n_staff_units": int((d["units_in"].staff_status == "reported").sum()),
        "n_staff_units_word": word(int((d["units_in"].staff_status == "reported").sum())),
        "n_enforcement_word": word(len(enf)),
        "prerelease_counts": join_and(pr_counts),
        "n_no_own_powers": no_own_powers,
        "n_agreement_pairs": len(pairs),
        "n_agreement_pairs_2026": int((pairs["First year"] == "2026").sum()),
        "n_attachments_without_url": int((_read("activity_attachments.csv").attachment_url == "").sum()),
        "eval_units_all_cap": "All" if len(eval_units) == n_units
        else f"{word(len(eval_units)).capitalize()} of {word(n_units)}",
        "function_list": join_and([d["function_labels"].get(f, f).lower() for f in FUNCTIONS]),
        "public_only_units_long": aisi_prose(d, [u for u, v in access_summary(d).items() if v == "released"], long=True),
        "no_agreement_units": aisi_prose(d, [u for u in unit_order(d) if u not in set(pairs.unit_id)]),
        "n_agreement_units_word": word(pairs.unit_id.nunique()),
        "n_agreement_no_primary_word": word(len(agreement_no_primary_ids(d))),
        "n_staff_table_word": word(len(staff)),
        "uk_per_function": round(uk_pf),
        "low_per_function_range": (f"{min(low_pf)} to {max(low_pf)}" if low_pf and min(low_pf) != max(low_pf)
                                   else str(low_pf[0]) if low_pf else ""),
        "influence_developers_by_count": join_and(d["reporting_influence"].developer.value_counts().index.tolist()),
        "influence_units_or": aisi_prose(d, d["reporting_influence"].unit_id.unique(), "or"),
        "influence_units_and": join_and([aisi_label(u) for u in unit_order(d)
                                         if u in set(d["reporting_influence"].unit_id)]),
        "n_unmatched_pairs_word": word(len(unmatched)),
        "newest_unit": aisi_name(newest),
        "newest_started_month": month_year(units.set_index("unit_id").established_date[newest]),
        "newest_gap_word": word(len(newest_gap)),
        "newest_gap_functions": join_and([FUNCTION_GERUND[f] for f in newest_gap.code]),
        **secondary_prerelease(d),
        "early_months_word": word(EARLY_MONTHS),
        "early_stable_months_word": word(ew["stable"]),
        "early_next_months_word": word(ew["next"]),
        "early_next_units": aisi_prose(d, ew["joined"]),
        "early_next_announced": join_and([month_year(units.set_index("unit_id").announced_date[u]) for u in ew["joined"]]),
        "uk_aus_budget_ratio": budget_ratio(d, "GBR", "AUS", "2026", "2027"),
        # Values for the evidence buttons and the Data page
        "n_access_passages": len(access_passages(d)),
        "n_before_release_counted": int(br.passage_id.nunique()),
        "n_staff_figures": int((d["unit_figures"].figure_type == "staff").sum()),
        "n_budget_figure_units_word": word(d["unit_figures"][d["unit_figures"].figure_type == "budget"].unit_id.nunique()),
        "n_agreement_records": pairs.activity_id.nunique(),
        "n_enforcement": len(enf),
        "near_event_days": NEAR_EVENT_DAYS,
        "n_tables": len(list(DATA.glob("*.csv"))),
        "version_number": content_text()["site"]["version"].removeprefix("Version "),
        "data_year": data_cutoff().year,
        "first_record_id": d["activities"].activity_id.iloc[0],
    }


# Function names as verb phrases for running text ("supporting its own government")
FUNCTION_GERUND = {"EVAL": "evaluating models", "RES": "research", "INT": "cooperating internationally",
                   "GOV": "supporting its own government", "STD": "standards and guidance",
                   "MON": "monitoring risks", "ECO": "promoting innovation", "ENF": "overseeing developers"}

# Australian dollars per pound sterling, for comparing UK and Australian budgets. Bank of England
# spot rate (series XUDLADS) for October 30, 2026, the last business day before the data cutoff.
AUD_PER_GBP = 1.9043
TO_GBP = {"GBP": 1.0, "AUD": 1 / AUD_PER_GBP}


def budget_ratio(d, a: str, b: str, start: str, end: str) -> str:
    """How many times unit a's allocation for one period is unit b's, in pounds, rounded."""
    f = d["unit_figures"]
    f = f[(f.figure_type == "budget") & (f.budget_kind == "allocation") & (f.budget_scope == "unit")
          & (f.period_start == start) & (f.period_end == end)]
    val = lambda u: sum(float(r.value) * TO_GBP[r.currency] for r in f[f.unit_id == u].itertuples())
    return str(round(val(a) / val(b))) if val(b) else ""


def secondary_prerelease(d) -> dict:
    """The unit whose only pre-release test records come from a secondary source."""
    acc = access_summary(d)
    sec = [u for u in unit_order(d) if acc[u] == "before_release_secondary"]
    if not sec:
        return {"secondary_prerelease_unit": "", "n_secondary_prerelease_word": "",
                "secondary_prerelease_month": "", "secondary_prerelease_url": ""}
    a = d["counted_activities"]
    pre = a[(a.unit_id == sec[0]) & (a.access_level == "unreleased_model")].sort_values("date")
    return {"secondary_prerelease_unit": aisi_name(sec[0]), "n_secondary_prerelease_word": word(len(pre)),
            "secondary_prerelease_month": month_year(pre.date.iloc[0]),
            "secondary_prerelease_url": pre.source_url.iloc[0]}


# Tables with translation_source columns
TRANSLATED_TABLES = ["activities", "mandates", "milestones", "unit_figures", "unit_evidence",
                     "activity_attachments", "candidates", "candidate_passages"]
TRANSLATORS = ["machine", "claude", "official", "professional"]


@functools.cache
def translation_counts() -> pd.DataFrame:
    """Counts of English translations by who made them, one row per table."""
    rows = {}
    for name in TRANSLATED_TABLES:
        t = _read(f"{name}.csv")
        cols = [c for c in t.columns if c.endswith("translation_source") and not c.startswith("doc_")]
        vals = pd.concat([t[c] for c in cols]) if cols else pd.Series(dtype=str)
        rows[name] = {k: int((vals == k).sum()) for k in TRANSLATORS}
    return pd.DataFrame.from_dict(rows, orient="index")


def translation_phrases() -> dict:
    """Translation counts per table as phrases. For example, 'tr_are_<table>' reads
    '41 are `machine` and 11 are `claude`' and 'tr_<table>' reads '41 `machine` and
    11 `claude`'."""
    out = {}
    for name, r in translation_counts().iterrows():
        parts = [(int(r[k]), k) for k in TRANSLATORS if r[k]]
        out[f"tr_are_{name}"] = join_and([f"{n} are `{k}`" if n != 1 else f"{n} is `{k}`" for n, k in parts]) or "none"
        out[f"tr_{name}"] = join_and([f"{n} `{k}`" for n, k in parts]) or "none"
    return out


class _Safe(dict):
    def __missing__(self, key):
        return "{" + key + "}"


def fill(text: str) -> str:
    return text.format_map(_Safe(metrics()))


# Sentences in docs/codebook.md that state counts from the data. The codebook has the numbers
# written out so it reads on its own, on GitHub and in the zip. codebook_text() fills each
# template from the data and stops the build if the codebook does not contain the result.
CODEBOOK_COUNTS = [
    "`attachment_url` is empty for the {n_attachments_without_url} files attached",
    "all {n_activities} activity quotes and all {n_passages} mandate passages",
    "Of the non-English activity quotes, {tr_are_activities}. Of the mandate passages, {tr_are_mandates}. "
    "Milestones have {tr_milestones}, unit figures have {tr_unit_figures}, and unit evidence has "
    "{tr_unit_evidence}. Activity attachments have {tr_activity_attachments}. Candidates have "
    "{tr_candidates}, and candidate passages have {tr_candidate_passages}.",
]


def codebook_text() -> str:
    """docs/codebook.md, after checking that its counts match the data."""
    text = (ROOT / "docs" / "codebook.md").read_text(encoding="utf-8")
    stale = [fill(t) for t in CODEBOOK_COUNTS if fill(t) not in text]
    if stale:
        raise SystemExit("docs/codebook.md has counts that do not match the data. It should say:\n"
                         + "\n".join(f"  {s}" for s in stale))
    return text


def data_zip() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(DATA.glob("*.csv")):
            z.write(f, f"data/{f.name}")
        z.writestr("codebook.md", codebook_text())
        z.write(ROOT / "LICENSE-DATA", "LICENSE")
    return buf.getvalue()
