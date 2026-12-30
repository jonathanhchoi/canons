"""Build the data files for the Canons and the Court website.

Reads the dataset behind the article (freeze v7, 30 December 2026: decisions through December 2026), the coding of how
each opinion treated each canon, and the passage around each quotation. Writes:
  docs/data/meta.json            totals, decade denominators, field codes, corrections summary
  docs/data/canons.json          one row per canon
  docs/data/canon/CNxxxx.json    observations of one canon (loaded when a canon page opens)
  docs/data/case/NNN.json        observations of each case, sharded by CourtListener cluster id
  docs/data/detail/NNN.json      passage around the quotation + canon restatement, sharded by unique_id
  docs/data/cases.json           case index (case -> canons)
  docs/data/justices.json        Justices with counts and top canons
  docs/downloads/*.csv, *.sqlite

Usage:  python build/build_site.py [--project ...]
"""
import argparse, csv, gzip, json, os, re, shutil, sqlite3, sys
from collections import Counter, defaultdict
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
DOCS = os.path.join(REPO, "docs")

ap = argparse.ArgumentParser()
ap.add_argument("--project", default=r"G:\My Drive\Colab Notebooks\nina_project_code")
args = ap.parse_args()
OUTS = os.path.join(args.project, "outputs")
FREEZE = os.path.join(OUTS, "2026-12-30_dataset_freeze_v7")
EXT = os.path.join(OUTS, "2026-12-21_extension_2024_2026")                       # opinions after April 17, 2024
RELEASE = os.path.join(OUTS, "2026-12-24_public_release", "source")              # treatment codes; checked opinion links
EVIDENCE = os.path.join(OUTS, "2026-10-09_round4_v002", "data", "source_evidence.jsonl.gz")

DATA_VERSION = "December 2026 preview"
DATA_SOURCE = "the dataset analyzed in the article, covering decisions through December 2026"
N_SHARDS = 64
CONSENSUS_MIN = 20


def log(*a):
    print(*a, flush=True)


# ---------------------------------------------------------------- observations
obs = pd.read_csv(os.path.join(FREEZE, "variants", "main", "observations_corrected.csv.gz"), dtype={"unique_id": str}, low_memory=False)
t4 = json.load(open(os.path.join(FREEZE, "variants", "main", "table4_corrected.json"), encoding="utf8"))
exc = pd.read_csv(os.path.join(FREEZE, "variants", "main", "excluded_observations.csv"), dtype={"unique_id": str})
OPTYPE_CODES = {"010combined": "M", "020lead": "L", "025plurality": "L", "015unamimous": "L", "030concurrence": "C",
                "035concurrenceinpart": "P", "040dissent": "D", "050statement": "S", "070rehearing": "H"}

# How each opinion treated the canon: one coding per opinion and canon (the coding behind the article's 92.0%).
# An opinion can take up a canon on more than one statutory issue, so a pair can have several answers.
rtu = pd.read_csv(os.path.join(RELEASE, "approval_row_to_unit.csv.gz"), dtype=str)
units = pd.read_csv(os.path.join(RELEASE, "approval_units.csv.gz"), dtype=str, usecols=["unit_id", "canon_status"]).set_index("unit_id").canon_status
iss = pd.read_csv(os.path.join(RELEASE, "approval_observations.csv.gz"), dtype=str, usecols=["unit_id", "applied", "raised_by"])
applied = iss.groupby("unit_id").applied.agg(set).to_dict()
raised = iss.groupby("unit_id").raised_by.agg(lambda s: "; ".join(sorted(set(s)))).to_dict()


def treatment(unit):
    status = units.get(unit, "")
    if status == "considered":
        a = applied[unit]
        return "B" if {"yes", "no"} <= a else "A" if "yes" in a else "N" if "no" in a else "U"
    return {"not_considered": "X", "recited_only": "X"}.get(status, "")


assert len(rtu) == len(obs) and not rtu.duplicated(["unique_id", "canon_id"]).any()
unit_of = {(u, c): x for u, c, x in zip(rtu.unique_id, rtu.canon_id, rtu.unit_id)}

# A case is a caption plus a decision year, as in the article. The year is added to the address only where two decisions share a caption.
years = obs.groupby("case_key").decision_year.transform("nunique")
case_id = obs.case_key.where(years == 1, obs.case_key + "-" + obs.decision_year.astype(str))

# Decisions after April 17, 2024 come from the Court's website; their record numbers (90,000,001 and up) are ours, not CourtListener's.
new_texts = pd.read_csv(os.path.join(FREEZE, "data", "new_rows_texts.csv"), dtype=str).set_index("unique_id")
links = pd.read_csv(os.path.join(RELEASE, "opinion_links.csv"), dtype=str)
assert (links.status == "200").all(), "a link to an opinion no longer opens"
links = links.set_index("file").url.to_dict()
body = {}
with open(os.path.join(EXT, "text", "opinions.jsonl"), encoding="utf8") as f:
    for line in f:
        r = json.loads(line)
        body[(r["file"], r["first_page"], r["caption"])] = r
ops = pd.read_csv(os.path.join(FREEZE, "logs", "new_opinions_2024_2026.csv"), dtype=str, encoding="utf-8-sig").set_index("opinion_id")
new_url = {u: f"{links[ops.file[o]]}#page={ops.first_page[o]}" for u, o in new_texts.opinion_id.items()}
new_docket = {u: ops.docket[o] for u, o in new_texts.opinion_id.items()}


def label_source(x):
    """How the opinion's type and author were assigned, in the reader's terms."""
    x = str(x)
    for start, text in [("CourtListener", "CourtListener"), ("supremecourt.gov", "Supreme Court website"),
                        ("2020-24 split: text split", "opinion caption"), ("author from opinion caption", "opinion caption"), ("caption over the quoted passage", "opinion caption"), ("kind of opinion from the printed caption", "opinion caption"),
                        ("2020-24 split: SCDB", "Supreme Court Database"), ("author from SCDB", "Supreme Court Database"), ("per curiam (SCDB)", "Supreme Court Database"),
                        ("2020-24 split: hand-checked", "hand check"), ("author hand-checked", "hand check"),
                        ("author from CourtListener", "CourtListener"), ("per curiam (CourtListener", "CourtListener"),
                        ("author not determined", "not determined")]:
        if x.startswith(start):
            return text
    raise ValueError(x)


fr = pd.DataFrame({
    "uid": obs.unique_id, "canon_id": obs.canon_id, "canon_label": obs.canon_label, "ctype": obs.canon_type,
    "slug": case_id, "cl_slug": obs.slug, "case_name": obs.case_name, "date_filed": obs.date_filed,
    "year": obs.decision_year.astype(int), "cluster_id": obs.courtlistener_cluster_id.astype(int),
    "optype": obs.opinion_type, "author": obs.author.fillna(""), "justice": obs.justice.fillna(""),
    "author_str": obs.author_as_recorded.fillna(""), "label_source": obs.label_source.map(label_source),
    "quotation": obs.quotation.fillna("")})
fr["new"] = obs.coding_run.notna()
fr["author_in"] = fr.author
unknown_types = set(fr.optype.dropna()) - set(OPTYPE_CODES)
assert not unknown_types, unknown_types
fr["opt"] = fr.optype.map(OPTYPE_CODES).fillna("")
fr["eic"] = obs.explicit_or_implicit.map({"explicit": "E", "implicit": "I"})
assert fr.eic.notna().all() and set(fr[fr.new].uid) <= set(new_texts.index)
fr["unit"] = [unit_of[k] for k in zip(fr.uid, fr.canon_id)]
fr["usage"] = fr.unit.map(treatment)
fr["raised_by"] = fr.unit.map(raised).fillna("")
fr["url"] = [new_url[r.uid] if r.new else f"https://www.courtlistener.com/opinion/{r.cluster_id}/{r.cl_slug}/" for r in fr.itertuples()]
fr["ref"] = fr.url.where(fr.new, fr.cl_slug)          # what the page needs to build the link: a full address, or CourtListener's name for the case
fr["ls"] = fr.ctype != "meta-canon"                    # language and substantive canons, the article's subject
types = fr.drop_duplicates("canon_id").set_index("canon_id").ctype.to_dict()
OPINION = ["slug", "optype", "author_in"]
n_opinions = lambda d: int(d[OPINION].astype(str).drop_duplicates().shape[0])
LS = fr[fr.ls]
size = LS.canon_id.value_counts()
got = {"rows": len(fr), "canons": fr.canon_id.nunique(), "rows_LS": len(LS), "canons_LS": LS.canon_id.nunique(), "consensus_canons": int((size >= CONSENSUS_MIN).sum()),
       "consensus_rows": int(size[size >= CONSENSUS_MIN].sum()), "cases_LS": LS.slug.nunique(), "opinions_LS": n_opinions(LS), "cases_any": fr.slug.nunique(), "opinions_any": n_opinions(fr)}
assert all(t4[k] == v for k, v in got.items()), {k: (t4[k], v) for k, v in got.items() if t4[k] != v}          # the site must show the article's Table 4
R = exc.reason.value_counts()
dates = pd.read_csv(os.path.join(FREEZE, "logs", "case_keys_changed_2026-12-23.csv"), dtype=str, encoding="utf-8-sig")
adj = {"otherCourts": int(R[[k for k in R.index if k.startswith("not a Supreme Court")]].sum()),
       "notAnOpinion": int(R[[k for k in R.index if "front matter" in k or "not the Court's reasoning" in k]].sum()),
       "duplicates": int(R[[k for k in R.index if "another record" in k]].sum()),
       "setAside": int(R[["the opinion does not use this canon", "the opinion does not clearly use this meta-canon"]].sum()), "neverExplicit": int(R[["no opinion states or names this canon", "canon no longer used explicitly after corrections"]].sum()),
       "relabelled2020s": int(obs.label_source.str.startswith("2020-24").sum())}
log(got, adj)

uids = set(fr.uid[~fr.new])
ev = {}
with gzip.open(EVIDENCE, "rt", encoding="utf8") as f:
    for line in f:
        m = json.loads(line)["source_metadata"]
        if m.get("unique_id") in uids:
            ev[m["unique_id"]] = m
assert not (uids - set(ev)), "observations without an evidence record"

# ------------------------------------------------------------- labels
def clean_label(s):
    s = re.sub(r'^[\s:;,"\']+', "", str(s)).strip()
    if s.count('"') % 2 == 1 and s.endswith('"'):
        s = s[:-1].rstrip()
    return s


labels = fr.drop_duplicates("canon_id").set_index("canon_id").canon_label.map(clean_label).to_dict()

# ------------------------------------------------------------- output folders
DATA = os.path.join(DOCS, "data")
DL = os.path.join(DOCS, "downloads")
for d in (os.path.join(DATA, "canon"), os.path.join(DATA, "detail")):
    if os.path.isdir(d):
        shutil.rmtree(d)
    os.makedirs(d)
os.makedirs(DL, exist_ok=True)


def dump(obj, path):
    with open(path, "w", encoding="utf8") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))


fr["decade"] = (fr.year // 10) * 10
LS = fr[fr.ls]
decades = list(range(int(fr.decade.min()), int(fr.decade.max()) + 10, 10))
dec_ix = {d: i for i, d in enumerate(decades)}
decade_cases = fr.groupby("decade").slug.nunique().reindex(decades, fill_value=0).astype(int).tolist()
decade_obs = LS.groupby("decade").size().reindex(decades, fill_value=0).astype(int).tolist()

# ------------------------------------------------------------- canons.json
canons = []
for cid, g in fr.groupby("canon_id", sort=False):
    ex = g[g.eic == "E"]
    dc = g.groupby("decade").slug.nunique()
    dvec = [0] * len(decades)
    for d, n in dc.items():
        dvec[dec_ix[d]] = int(n)
    auth = Counter(a for a in g.justice if a)
    canons.append({
        "id": cid, "label": labels[cid], "type": types[cid],
        "n": int(len(g)), "cases": int(g.slug.nunique()),
        "opinions": n_opinions(g),
        "explicit": int((g.eic == "E").sum()), "implicit": int((g.eic == "I").sum()),
        "first": int(g.year.min()), "firstExplicit": int(ex.year.min()) if len(ex) else None,
        "last": int(g.year.max()),
        "consensus": bool(len(g) >= CONSENSUS_MIN and types[cid] != "meta-canon"), "common": bool(len(g) >= CONSENSUS_MIN),
        "usage": dict(Counter(u for u in g.usage if u)),
        "opt": dict(Counter(o for o in g.opt if o)),
        "dec": dvec,
        "topAuthors": auth.most_common(5),
    })
canons.sort(key=lambda c: -c["n"])
rank = Counter()          # language and substantive canons are ranked together, meta-canons apart
for c in canons:
    group = "meta" if c["type"] == "meta-canon" else "ls"
    rank[group] += 1
    c["rank"] = rank[group]
dump(canons, os.path.join(DATA, "canons.json"))
log("canons.json", len(canons))

# ------------------------------------------------------------- per-canon observations
OBS_FIELDS = ["uid", "case", "date", "author", "opt", "ei", "usage", "quote", "cl", "slug", "cs"]
fr = fr.sort_values(["canon_id", "date_filed", "uid"])
for cid, g in fr.groupby("canon_id"):
    obs = [[r.uid, r.case_name, r.date_filed, r.author, r.opt, r.eic, r.usage,
            (r.quotation or "").strip(), int(r.cluster_id), r.slug, r.ref] for r in g.itertuples()]
    dump({"id": cid, "fields": OBS_FIELDS, "obs": obs}, os.path.join(DATA, "canon", f"{cid}.json"))

# ------------------------------------------------------------- detail shards
# The site shows the passage around each quotation, not the opinion's full text (readers follow the CourtListener
# link for that). Older opinions are often stored as one block of text, so long "paragraphs" are cut to a window
# around the quotation.
EXCERPT_MAX, PAD, HARD_MAX = 1800, 650, 3200

def quote_fragments(q):
    out = []
    for p in re.split(r"\s*(?:\.\s?\.\s?\.|…)\s*", q or ""):
        p = re.sub(r"^[\"“”'‘’]+|[\"“”'‘’]+$", "", p.strip()).strip()
        if len(p) >= 20:
            out.append(p)
    return out

def excerpt(par, quote):
    par = re.sub(r"\s+", " ", par or "").strip()
    if len(par) <= EXCERPT_MAX:
        return par
    hits = [(par.find(f), len(f)) for f in quote_fragments(quote)]
    hits = [(i, n) for i, n in hits if i >= 0]
    if hits:
        a = max(0, min(i for i, _ in hits) - PAD)
        b = min(len(par), max(i + n for i, n in hits) + PAD)
    else:
        a, b = 0, EXCERPT_MAX
    b = min(b, a + HARD_MAX)
    if a > 0:
        s = par.rfind(" ", 0, a)
        a = s + 1 if s > 0 else a
    if b < len(par):
        s = par.find(" ", b)
        b = s if s > 0 else b
    return ("… " if a > 0 else "") + par[a:b].strip() + (" …" if b < len(par) else "")

# For the 2024-2026 opinions the passage is the paragraph the model read when it recorded the canon.
placed = pd.concat([pd.read_pickle(os.path.join(EXT, "run", "place", x, "placed.pkl")) for x in ("new", "neworders")], ignore_index=True)
par = {(r.opinion_id, r.general_canon, r.canon_quotation): r.paragraph for r in placed.itertuples()}
new_passage = {u: {"paragraph": par[(r.opinion_id, r.general_canon, r.canon_quotation)], "general_canon": r.general_canon} for u, r in new_texts.iterrows()}
shards = defaultdict(dict)
q_by_uid = fr.drop_duplicates("uid").set_index("uid").quotation.to_dict()
for u in fr.uid.unique():
    m = ev[u] if u in ev else new_passage[u]
    shards[int(u) % N_SHARDS][u] = {"p": excerpt(m.get("paragraph"), q_by_uid.get(u)), "s": (m.get("general_canon") or "").strip()}
for k, v in shards.items():
    dump(v, os.path.join(DATA, "detail", f"{k:03d}.json"))
log("detail shards", len(shards))

# ------------------------------------------------------------- cases.json
cases = []
for slug, g in fr.groupby("slug"):
    r0 = g.iloc[0]
    cnt = Counter(g.canon_id)
    cases.append([slug, r0.case_name, r0.date_filed, int(r0.cluster_id), [[c, n] for c, n in cnt.most_common()], r0.ref])
cases.sort(key=lambda c: c[2] or "")
dump({"fields": ["slug", "case", "date", "cl", "canons", "ref"], "cases": cases}, os.path.join(DATA, "cases.json"))
log("cases.json", len(cases))

# case shards: observations of each case, sharded by CourtListener cluster id
CASE_FIELDS = ["uid", "canon", "author", "opt", "ei", "usage", "quote", "cl", "cs"]
cdir = os.path.join(DATA, "case")
if os.path.isdir(cdir):
    shutil.rmtree(cdir)
os.makedirs(cdir)
cshards = defaultdict(dict)
for slug, g in fr.groupby("slug"):
    cl = int(g.cluster_id.iloc[0])
    cshards[cl % N_SHARDS][slug] = [[r.uid, r.canon_id, r.author, r.opt, r.eic, r.usage, (r.quotation or "").strip(), int(r.cluster_id), r.ref]
                                    for r in g.itertuples()]
for k, v in cshards.items():
    dump({"fields": CASE_FIELDS, "cases": v}, os.path.join(cdir, f"{k:03d}.json"))
log("case shards", len(cshards))

# ------------------------------------------------------------- justices.json
justices = []
for a, g in fr[fr.justice != ""].groupby("justice"):
    justices.append({"name": a, "n": int(len(g)), "cases": int(g.slug.nunique()),
                     "first": int(g.year.min()), "last": int(g.year.max()),
                     "opt": dict(Counter(o for o in g.opt if o)),
                     "types": dict(Counter(g.ctype)),
                     "top": Counter(g.canon_id).most_common(15)})
justices.sort(key=lambda j: j["first"])
dump(justices, os.path.join(DATA, "justices.json"))
log("justices.json", len(justices))

# ------------------------------------------------------------- meta.json
meta = {
    "version": DATA_VERSION, "source": DATA_SOURCE,
    "built": pd.Timestamp.now().strftime("%Y-%m-%d"),
    "totals": {"observations": got["rows"], "distinctObservations": int(fr.uid.nunique()), "canons": got["canons"], "cases": got["cases_any"], "opinions": got["opinions_any"],
               "ls": {"observations": got["rows_LS"], "canons": got["canons_LS"], "cases": got["cases_LS"], "opinions": got["opinions_LS"]},
               "consensusCanons": got["consensus_canons"], "consensusObservations": got["consensus_rows"],
               "byType": {t: {"canons": int(fr[fr.ctype == t].canon_id.nunique()), "observations": int((fr.ctype == t).sum())}
                          for t in ["meta-canon", "substantive", "language"]},
               "attributedToJustice": int((fr.justice != "").sum()),
               "unattributed": {
                   "noAuthor": int(((fr.justice == "") & (fr.author == "")).sum()),
                   "perCuriam": int((fr.author == "Per Curiam").sum()),
                   "other": int(((fr.justice == "") & ~fr.author.isin(["", "Per Curiam"])).sum())},
               "newObservations": int(fr.new.sum()),
               "yearMin": int(fr.year.min()), "yearMax": int(fr.year.max()), "lastDecision": fr.date_filed.max()},
    "adjustments": adj,
    "decades": decades, "decadeCases": decade_cases, "decadeObs": decade_obs,
    "nShards": N_SHARDS, "consensusMin": CONSENSUS_MIN,
    "codes": {
        "opt": {"L": "Lead opinion (majority or plurality)", "C": "Concurrence",
                "P": "Concurrence in part / dissent in part", "D": "Dissent", "S": "Statement respecting an order (e.g., denial of certiorari)", "H": "Opinion on rehearing",
                "M": "Combined text (CourtListener did not separate the opinions)"},
        "ei": {"E": "Explicit", "I": "Implicit"},
        "usage": {"A": "Applied", "N": "Considered but not applied", "B": "Applied on one issue but not on another",
                  "U": "Unclear", "X": "Not used to resolve a disputed question of statutory meaning"},
    },
}

# ------------------------------------------------------------- downloads
OPT_TXT, EI_TXT, US_TXT = meta["codes"]["opt"], meta["codes"]["ei"], meta["codes"]["usage"]
canon_cols = ["canon_id", "label", "canon_type", "observations", "cases", "opinions", "explicit_observations",
              "implicit_observations", "first_year", "first_explicit_year", "last_year", "consensus_canon"]
canon_rows = [[c["id"], c["label"], c["type"], c["n"], c["cases"], c["opinions"], c["explicit"], c["implicit"],
               c["first"], c["firstExplicit"], c["last"], int(c["consensus"])] for c in canons]
RAISED = {"author": "the opinion's author", "party_or_court_below": "a party, an amicus or the court below", "quoted_precedent": "a precedent the author quotes and adopts", "other_opinion_in_case": "another opinion in the case"}
obs_cols = ["observation_id", "canon_id", "canon_type", "canon_label", "case_name", "date_decided", "year", "justice", "opinion_type", "explicit_or_implicit",
            "treatment", "raised_by", "quotation", "opinion_url", "case_id", "courtlistener_cluster_id", "docket_number", "opinion_label_source", "opinion_author_as_recorded"]
fr = fr.sort_values(["date_filed", "uid", "canon_id"])
obs_rows = [[r.uid, r.canon_id, r.ctype, labels[r.canon_id], r.case_name, r.date_filed, r.year, r.justice, OPT_TXT.get(r.opt, ""), EI_TXT[r.eic],
             US_TXT.get(r.usage, "Not coded"), "; ".join(RAISED[x] for x in r.raised_by.split("; ") if x), (r.quotation or "").strip(), r.url, r.slug,
             "" if r.new else int(r.cluster_id), new_docket.get(r.uid, ""), r.label_source, r.author_str if isinstance(r.author_str, str) else ""]
            for r in fr.itertuples()]
for name, cols, data in [("canons.csv", canon_cols, canon_rows), ("observations.csv", obs_cols, obs_rows)]:
    with open(os.path.join(DL, name), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        w.writerows(data)
dbp = os.path.join(DL, "canons.sqlite")
if os.path.exists(dbp):
    os.remove(dbp)
con = sqlite3.connect(dbp)
con.execute(f"CREATE TABLE canons ({', '.join(canon_cols)}, PRIMARY KEY (canon_id))")
con.executemany(f"INSERT INTO canons VALUES ({','.join('?' * len(canon_cols))})", canon_rows)
con.execute(f"CREATE TABLE observations ({', '.join(obs_cols)})")
con.executemany(f"INSERT INTO observations VALUES ({','.join('?' * len(obs_cols))})", obs_rows)
for col in ["canon_id", "year"]:
    con.execute(f"CREATE INDEX idx_obs_{col} ON observations ({col})")
con.commit()
con.execute("VACUUM")
con.close()
meta["downloads"] = {}
for n in sorted(os.listdir(DL)):
    meta["downloads"][n] = os.path.getsize(os.path.join(DL, n))
    log(f"downloads/{n}: {meta['downloads'][n] / 1e6:.1f} MB")
dump(meta, os.path.join(DATA, "meta.json"))
log("done")
