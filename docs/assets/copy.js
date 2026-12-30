'use strict';
/* Every word on the site that is not data. {placeholders} are filled in from data/meta.json by app.js.
   Strings are HTML. data.page and about.page are lists of [heading, text]. */
const COPY = {
  "home.title": "A database of the canons the U.S. Supreme Court uses to interpret statutes",
  "home.intro": "We identified {ls.observations} uses of {ls.canons} language and substantive canons in {ls.cases} cases, from the Court’s first decisions through {yearMax}. Each use includes the passage where it appears. The data accompany {citation}.",
  "home.search.label": "Search canons, cases, and Justices",
  "home.search.placeholder": "Canon wording, case, or Justice",
  "home.search.examples": "For example:",
  "home.search.none": "No matches for “{q}”. Search covers canons’ wording and common names, case names, and Justices’ names; it does not search opinion text.",
  "home.example.heading": "An example from the database",
  "home.example.canon.note": "We found {n} uses of the rule of lenity in {cases} cases.",
  "home.example.explain": "A canon is a principle or presumption that courts use to interpret statutes. We count a passage as one use of a canon if it states the principle, as this one does, or applies it without spelling it out.",
  "home.top.heading": "The ten most-used language and substantive canons",
  "home.top.note": "The article groups related canons under headings from Scalia and Garner’s <i>Reading Law</i>, so its list of ten differs in order and counts.",
  "home.top.all": "All {ls.canons} canons",
  "home.types.heading": "Canons by type",
  "home.types.language": "Principles about how statutory words and grammar ordinarily work, such as expressio unius or the rule against surplusage.",
  "home.types.substantive": "Presumptions that promote values apart from the text, such as the rule of lenity or the presumption against preemption.",
  "home.types.meta": "Broader principles about method, such as the plain meaning rule or consulting legislative history. Many readers would not call them canons; the article sets them aside, and so do our headline counts.",
  "home.chart.heading": "Uses of language and substantive canons by decade",
  "home.chart.note": "Raw totals rise and fall partly with the number and length of the Court’s opinions; the article reports rates per 10,000 words. The 2020s run through December {yearMax}.",
  "canons.heading": "Canons",
  "canons.intro": "Each canon groups the passages across the Court’s opinions that state or apply the same interpretive principle. The list opens with the article’s {consensusCanons} <a href=\"#/about\">consensus canons</a>: the language and substantive canons used at least {consensusMin} times.",
  "canons.search.placeholder": "Search canon wording or ID",
  "canons.include": "Include canons used fewer than {consensusMin} times",
  "canons.none": "No canons match. Try including canons used fewer than {consensusMin} times, or select all types.",
  "canons.spark.note": "The bars show cases by decade, from the 1790s through the 2020s. Each row has its own scale.",
  "canon.chart.heading": "Use over time",
  "canon.chart.toggle.count": "Cases",
  "canon.chart.toggle.share": "Share of cases using canons",
  "canon.chart.note.count": "Cases per decade in which this canon appears at least once. The 2020s run through December {yearMax}.",
  "canon.chart.note.share": "Cases using this canon as a share of all cases using any canon that decade. Decades with fewer than 25 such cases are omitted. The 2020s run through December {yearMax}.",
  "canon.treatment.heading": "How opinions treated it",
  "canon.treatment.note": "Whether the author used the canon on a disputed question of statutory meaning, coded by a language model from the full opinion. See <a href=\"#/about\">About</a>.",
  "canon.kinds.heading": "Opinion type",
  "canon.kinds.note": "“Not separated in source” means CourtListener stores the case’s opinions as one text, so we cannot tell what kind of opinion contains the passage.",
  "canon.justices.heading": "Justices who used it most",
  "canon.uses.heading": "Uses and passages",
  "canon.uses.search.placeholder": "Search case names and quotations",
  "canon.uses.none": "No uses match.",
  "canon.rare": "There are too few uses to chart.",
  "canon.copylink": "Copy link",
  "context.show": "Show context",
  "context.hide": "Hide context",
  "context.restate": "Our restatement for this passage:",
  "opt.L": "Majority or lead opinion",
  "opt.C": "Concurrence",
  "opt.P": "Concurring and dissenting in part",
  "opt.D": "Dissent",
  "opt.S": "Statement respecting an order",
  "opt.H": "On rehearing",
  "opt.M": "Not separated in source",
  "usage.A": "Applied",
  "usage.N": "Considered, not applied",
  "usage.B": "Applied on one issue only",
  "usage.U": "Unclear",
  "usage.X": "Not on a disputed question",
  "ei.E": "Explicit",
  "ei.I": "Implicit",
  "author.none": "Author not recorded",
  "cases.heading": "Cases",
  "cases.intro": "Look up a case to see the canons we recorded in it. This list covers the {cases} cases with at least one canon, including meta-canons.",
  "cases.search.placeholder": "Case name (e.g., Bostock)",
  "cases.idle": "Enter a case name or year range. Below are the 25 cases with the most distinct canons.",
  "cases.none": "No cases match.",
  "case.note": "When several opinions in a case discuss the same canon, the database usually keeps one. This page can miss a dissent’s answer to the majority, for example, so read the opinions themselves.",
  "justices.heading": "Justices",
  "justices.intro": "The {nJustices} Justices whose opinions use at least one canon, most recent first.",
  "justices.note": "Of the {observations} uses in the data, {unattributed} ({pct}) have no single author: {perCuriam} appear in per curiam opinions, {joint} in jointly written opinions, and {noAuthor} in opinions whose author we could not determine. See <a href=\"#/about\">About</a> for how we assigned authors.",
  "justice.types.heading": "Canon types",
  "justice.kinds.heading": "Opinion types",
  "justice.top.heading": "Most-used canons",
  "data.page": [
    [
      "Data",
      "<p>The files below hold every canon and every recorded use on this site, with each quoted passage and a link to the opinion. To work in a spreadsheet, open <a href=\"downloads/observations.csv\" download>observations.csv</a> in Excel; each row is one use of one canon in one opinion, so you can filter by case, Justice, year, or canon.</p><ul><li><a href=\"downloads/observations.csv\" download>observations.csv</a> ({size.observations.csv}): {observations} rows, one for each use of a canon.</li><li><a href=\"downloads/canons.csv\" download>canons.csv</a> ({size.canons.csv}): {canons} rows, one for each canon.</li><li><a href=\"downloads/canons.sqlite\" download>canons.sqlite</a> ({size.canons.sqlite}): the same two tables as a SQLite database, for working in code. You can also <a href=\"{datasetteUrl}\">query it in your browser</a>; it takes a minute to load and works best on a computer.</li></ul>"
    ],
    [
      "Notes on counting",
      "<p>Each row is a use, not a case. A case has a separate row for each canon used in it, so count distinct values of <code>case_id</code> to count cases. A passage also appears once for each canon it reflects, and those rows share an <code>observation_id</code>.</p><p>To match the article’s main counts, leave out rows where <code>canon_type</code> is <code>meta-canon</code>, which leaves {ls.observations} rows. Opinions decided after April 17, 2024 were coded later in a run that finds somewhat more canons; check <a href=\"#/about\">About</a> before comparing those years with earlier ones.</p>"
    ],
    [
      "What is not here",
      "<p>The article also relies on canons from 12,610 briefs and the word counts behind its rates, alongside our code and prompts. All of those will be in the archived release that accompanies the article.</p>"
    ],
    [
      "Citation, license, and sources",
      "<p>Please cite {citation}. The data license will be announced with the public release.</p><p>Supreme Court opinions are in the public domain. Their text comes from <a href=\"https://www.courtlistener.com/\">CourtListener</a> (Free Law Project) and, for decisions after April 17, 2024, from the <a href=\"https://www.supremecourt.gov/opinions/opinions.aspx\">Supreme Court’s website</a>. Some opinion authors were checked against or taken from the <a href=\"https://scdb.psu.edu\">Supreme Court Database</a>.</p>"
    ],
    [
      "Columns in observations.csv",
      "<table class=\"guide\"><thead><tr><th>Column</th><th>Meaning</th></tr></thead><tbody><tr><td><code>observation_id</code></td><td>A number for the passage.</td></tr><tr><td><code>canon_id</code>, <code>canon_type</code>, <code>canon_label</code></td><td>The canon’s number, its type (language, substantive, or meta-canon), and our statement of it.</td></tr><tr><td><code>case_name</code>, <code>date_decided</code>, <code>year</code></td><td>The case and when it was decided. For some older cases, the day is approximate.</td></tr><tr><td><code>justice</code></td><td>The opinion’s author. Blank for per curiam and jointly written opinions, and where we could not determine the author.</td></tr><tr><td><code>opinion_type</code></td><td>Majority or other lead opinion, concurrence, dissent, and so on. “Combined text” means the source did not separate the case’s opinions.</td></tr><tr><td><code>explicit_or_implicit</code></td><td>Explicit if the opinion states the general principle or names the canon; implicit if it only applies the reasoning.</td></tr><tr><td><code>treatment</code></td><td>What the author did with the canon: applied it, considered but did not apply it, applied it on one issue but not on another, or did not use it to resolve a disputed question of statutory meaning. A few uses are marked unclear or not coded. <a href=\"#/about\">About</a> explains how this was coded.</td></tr><tr><td><code>raised_by</code></td><td>Who brought up the canon: the opinion’s author, a party, an amicus or the court below, a quoted precedent, or another opinion in the case. Blank if the canon was not used on a disputed question or its treatment was not coded.</td></tr><tr><td><code>quotation</code></td><td>The passage that reflects the canon.</td></tr><tr><td><code>opinion_url</code></td><td>Link to the opinion on CourtListener or the Supreme Court’s website.</td></tr><tr><td><code>case_id</code></td><td>A short name for the case, the same in every row from that case.</td></tr><tr><td><code>courtlistener_cluster_id</code>, <code>docket_number</code></td><td>For matching with other data: CourtListener’s number for the case or, for decisions after April 17, 2024, the Court’s docket number.</td></tr><tr><td><code>opinion_label_source</code></td><td>Where the opinion’s type and author come from: CourtListener, the Court’s website, the opinion’s own caption, the Supreme Court Database, or a check by hand.</td></tr><tr><td><code>opinion_author_as_recorded</code></td><td>The author’s name as the source has it, often garbled by scanning. Use <code>justice</code> instead.</td></tr></tbody></table>"
    ],
    [
      "Columns in canons.csv",
      "<table class=\"guide\"><thead><tr><th>Column</th><th>Meaning</th></tr></thead><tbody><tr><td><code>canon_id</code>, <code>label</code>, <code>canon_type</code></td><td>The canon’s number, our statement of it, and its type. Numbers are not a ranking, and some are skipped.</td></tr><tr><td><code>observations</code>, <code>cases</code>, <code>opinions</code></td><td>How many times the canon was used, and in how many distinct cases and opinions.</td></tr><tr><td><code>explicit_observations</code>, <code>implicit_observations</code></td><td>How many uses were explicit and how many implicit.</td></tr><tr><td><code>first_year</code>, <code>first_explicit_year</code>, <code>last_year</code></td><td>Years of the first use, the first explicit use, and the latest use.</td></tr><tr><td><code>consensus_canon</code></td><td>1 if the canon is a language or substantive canon used at least {consensusMin} times.</td></tr></tbody></table><p>Data version: {version}, built {built}.</p>"
    ]
  ],
  "about.page": [
    [
      "About",
      "<p>This site presents the dataset behind {citation}. It records when the Justices used canons of statutory interpretation, by name or in their reasoning, from the Court’s first reported decisions through December {yearMax}.</p>"
    ],
    [
      "What counts as a canon",
      "<p>We define a canon as a principle, rule, presumption, or maxim used to resolve or address statutory meaning. We did not start from a list or exclude principles we thought illegitimate, so rare and novel principles appear alongside familiar ones. A principle counts only if an opinion stated it explicitly at least once.</p><p>Language canons ({byType.language.canons}) describe how statutory words and grammar ordinarily work, such as expressio unius or the rule against surplusage. Substantive canons ({byType.substantive.canons}) are presumptions that promote values apart from the text, such as the rule of lenity or the presumption against preemption. Meta-canons ({byType.meta-canon.canons}) are broader principles about method, such as the plain meaning rule or consulting legislative history; many readers would not call them canons, and the article sets them aside.</p>"
    ],
    [
      "How the canons were found",
      "<p>We started from Supreme Court opinions on CourtListener and, for decisions after April 17, 2024, on the Court’s website. One language model found paragraphs containing any statutory interpretation (23,491 cases). A second model identified explicit and implicit canons in those paragraphs, followed by several rounds of automated review. We grouped like uses into canons and reviewed the resulting groups by hand. Finally, a third model read every use again to decide whether the opinion states the canon or only applies it. The article’s Methods section and Appendix describe each step.</p><p>The results are good, though imperfect. The article explains how we tested them and reports the error rates.</p>"
    ],
    [
      "Reading the numbers",
      "<p>A “use” (or observation) is one passage in one opinion reflecting one canon; a passage can reflect more than one. Explicit uses state the general principle or name the canon; implicit uses apply its reasoning without doing either. The {consensusCanons} language and substantive canons used at least {consensusMin} times are consensus canons, accounting for {consensusPct} of language and substantive uses. A count shows only that a canon appeared in an opinion; it does not show that the canon decided the case.</p><p>To code treatment for each canon in an opinion, a language model read the full opinion to judge whether the author considered the canon on a disputed question of statutory meaning and, if so, applied it. Mentions serving only as background, or in interpreting something other than a statute, are marked “not on a disputed question.” We did not check these answers one by one, so read the passage before relying on them. A few uses were not coded.</p>"
    ],
    [
      "Site counts and article counts",
      "<p>Headline totals match the article: {ls.observations} uses of {ls.canons} language and substantive canons in {ls.cases} cases and {ls.opinions} opinions. With meta-canons, the database holds {observations} uses of {canons} canons in {cases} cases and {opinions} opinions.</p><p>Two figures in the article are counted differently. Its list of the ten most-used canons groups related canons under headings from Scalia and Garner’s <i>Reading Law</i>. Its approval rates count each disputed question separately, so an opinion taking up a canon on two questions counts twice.</p>"
    ],
    [
      "Decisions after April 17, 2024",
      "<p>These {newObservations} uses were coded in December 2026 under the same instructions. Because the model used for the first, simple screening step had been retired, a newer model ran that step. Across 195 earlier decisions run through both versions, the newer model found about 11% more language and substantive canons. Small shifts after that date may therefore reflect the coding rather than the Court.</p>"
    ],
    [
      "Corrections to the source data",
      "<p>Early volumes of the United States Reports (Dallas’s Reports) include decisions of Pennsylvania and other courts that CourtListener files with the Supreme Court; we removed {adjustments.otherCourts} uses from those decisions. Older reports also print the reporter’s summary and arguments of counsel before the opinion; we removed {adjustments.notAnOpinion} uses from that text. Because CourtListener often holds one decision in several records, we removed {adjustments.duplicates} duplicate uses.</p><p>We also removed {adjustments.setAside} uses that, on a second look, did not involve the canon recorded for them, and {adjustments.neverExplicit} uses of principles that no opinion states explicitly.</p><p>For 2020 to 2024, CourtListener stores each decision as one text block, so dissents looked like part of the majority opinion. We split those decisions at their captions (“JUSTICE X, dissenting.”) and assigned each use its opinion’s type and author. We fixed garbled scanned author names from older opinions, crediting a Justice only if that Justice sat on the Court that year. We also corrected decision years that the source had wrong, most by a single year.</p>"
    ],
    [
      "Remaining limits",
      "<p>When several opinions in a case discuss the same canon, the database usually keeps one. In <i>Loper Bright Enterprises v. Raimondo</i>, for example, the canon of deference to an agency’s reasonable interpretation has a passage from the dissent defending it and none from the majority rejecting it. Read the opinions too when studying a particular case. Before 2020, especially before the 1940s, CourtListener often stores a case’s opinions as one text, so we cannot always tell a majority opinion from a concurrence or dissent.</p><p>Each canon’s wording is our summary of the grouped uses, not a quotation. Each passage shown here covers only the text around the quotation; follow the link for the full opinion.</p><p>Data version: {version}, built {built}.</p>"
    ]
  ],
  "footer": "<p>Please cite: {citation}.</p><p>Data version: {version}. Opinion text from <a href=\"https://www.courtlistener.com/\">CourtListener</a> (Free Law Project) and the Supreme Court’s website.</p>",
  "preview": "Preview for the authors and editors. Data version: {version}",
  "notfound": "Page not found.",
  "meta.description": "Canons of statutory interpretation in U.S. Supreme Court opinions, from the Court’s first decisions through 2026, with quoted passages and data.",
  "chart.numbers": "See the numbers",
  "canon.aka": "Also called:",
  "canon.filters": "Filter by year, opinion type, or treatment",
  "canon.chart.pick": "Select a bar to read that decade’s uses.",
  "canon.figures": "Treatment, opinion types, and Justices",
  "usage.none": "Not coded",
  "justices.scope": "Counts include meta-canons. A Justice who served longer or wrote more had more chances to use a canon, so the totals do not show who relied on canons most.",
  "justice.years": "Years in the data"
};
