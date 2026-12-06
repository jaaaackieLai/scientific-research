---
name: paper-search
description: Search deep learning papers by year and keyword families, verify publication or acceptance, inspect PDF first-page affiliations, check universities against current QS top 200 and official code, and report qualifying, excluded, and unresolved papers. Use when the user asks to find papers, related work, surveys, or check a paper's eligibility.
---

# paper-search

Find relevant papers and apply explicit eligibility thresholds. Do not score or rank papers. Eligibility is not proof of correctness or reproducibility.

## Resources

- `references/venues.md`: accepted publication venues and excluded tracks.
- `references/institutions.md`: institution identities, company/research-institute allowlist, QS evidence format, and missing-alias issue reporting.
- `references/aliases.json`: alternative names and disambiguation used by `match.py`.
- `scripts/arxiv_meta.py`: batch arXiv metadata, HTML clues, and PDF first-page evidence. Install `requirements.txt` from this skill directory for PDF support.
- `scripts/match.py`: venue matching and QS/non-university decisions.
- `scripts/check_repo.py`: GitHub existence and implementation clues. Existence alone does not satisfy G3.

Use absolute script paths and batch independent lookups. Search can supplement missing or conflicting evidence, including an apparent script `fail` caused by incomplete metadata or an alias.

## 1. Build the candidate set

Follow the requested topic, years, and result limit. For a year range, search each year separately with multiple keyword families: topic name, related methods, and applications. For diffusion, possible terms include `diffusion models`, `score-based generative models`, `consistency distillation`, `rectified flow`, `image editing`, and `diffusion language model`. Keep only terms relevant to the request.

**Keyword combinations.** With three or more distinct user-supplied keywords/keyphrases, search every combination containing at least two of them, starting with the full combination. For A, B, C, run A+B+C, A+B, A+C, and B+C. For four keywords, run all 11 combinations of sizes 2–4. Each query must include every term in its combination; `+` denotes co-occurrence, not OR. Treat a multiword keyphrase as one keyword. Synonyms and agent-generated query variants do not add new keywords to this combination count. Apply the requested year range to each combination. Log each combination, including empty results and access failures.

Within each year, cover proceedings, official acceptance records, and preprints. Supplement keyword search with references and citing papers from relevant candidates. Log queries and coverage gaps. This is a search sample, not an exhaustive census.

Record first-public year and acceptance/publication year separately. A search-engine date is not a publication year. For “published in 2024”, use formal publication year; show accepted-but-unpublished work and preprints separately. Deduplicate arXiv, OpenReview, and proceedings versions, including title changes.

**Stopping condition.** By default, find **10 distinct qualifying papers in total**, across all years and query combinations. Use a different count when the user specifies one. Excluded papers, pending papers, and duplicate versions do not count. Search hits become candidates when selected for verification; keep checking relevant candidates until the qualifying count is reached. Complete every required keyword combination and the citation follow-up before stopping, even if an early query already finds 10. Check the pooled results and return the requested number of qualifying papers; extra unreviewed hits are not exclusions. If those searches leave no further unreviewed relevant candidates, or access failures block further verification, return the verified shortfall and explain it. Keep unresolved evidence pending and retain the eligibility thresholds.

## 2. Inspect first-page evidence

```bash
python scripts/arxiv_meta.py ID1 ID2 > meta.json
python scripts/arxiv_meta.py --pdf paper.pdf https://example.org/paper.pdf
```

Read page 1 of every candidate PDF, preferring the accepted/camera-ready version. The script downloads the PDF but extracts only page 1. Review `first_page_text` and links, then record the author-to-institution mapping and source URL. HTML affiliations remain clues until checked against the PDF. Render page 1 if extraction is empty, garbled, or loses superscript mappings.

A first page can be anonymous or omit affiliations. Locate the identified accepted version, explicit affiliation section, or author/institution page for the paper's time period. Record the fallback source. If still unresolved, keep the paper pending. An email domain alone does not establish an affiliation.

Before `match.py meta`, replace `affiliations` with verified institution names, one institution per item. Keep the raw first-page text and source for audit. Scripts provide evidence, not a substitute for reading the author block.

## 3. Verify publication and institutions

**Publication (G1/G2).** Search for the newest formal version even if arXiv Comments says workshop, under review, or nothing. Use the publisher/proceedings page or the official conference OpenReview decision and track. OpenReview is a platform, not a venue. Official main-track `Accept` satisfies G1 before proceedings exist. Submission status, review scores, author claims, and workshop acceptance do not establish main-track acceptance.

Run `python scripts/match.py venue "verified venue and track"`. Resolve conflicting versions before applying G2. For preprints, report “no formal version found as of DATE”, not that no formal version exists.

**Institutions (G4).** Look up the latest verifiable **QS World University Rankings overall** edition at search time. Record edition, rank, query date, and official QS URL. Use one edition across the run. The identity table is not a university eligibility whitelist. An absent university can qualify after identity and QS verification. Companies and non-university research institutes retain the allowlist in `institutions.md`.

Follow that reference for QS lookup, canonical names, ambiguous aliases, and missing-alias issues. Pass current-run evidence to the matcher:

```bash
python scripts/match.py inst "canonical university name" --qs qs-evidence.json
python scripts/match.py meta meta.json --qs qs-evidence.json
```

An absent alias or lookup failure is `unknown`. Resolve the identity and rerun. Fail G4 only after all affiliations have been resolved and none qualify. An unmatched department, lab, or acronym does not prove ineligibility.

## 4. Verify official implementation

Check papers that pass **G1 or G2**, together with G4. Surveys and purely theoretical papers are exempt from G3.

Start with paper/first-page/project-page links. Follow official code on any host, including GitHub, GitLab, Hugging Face, institutional archives, and author websites. Batch GitHub repositories through `check_repo.py`; inspect other hosts directly.

Both must hold:
- The authors, their lab, or their institution maintain the implementation, and the paper/project/author page explicitly links to it. A username need not equal an author's legal name. A third-party reimplementation alone does not qualify.
- Actual method implementation is available. Inspect the README and source tree. An empty repo, announcement, or “coming soon” placeholder fails G3 unless the authors link to an implementation elsewhere. Official runnable inference examples can qualify; state whether training code is absent. Weights alone do not qualify.

`implementation_status: needs_review` is not a pass. For `documentation_only: true`, read the README: it may contain runnable examples or links to relocated code. Code presence does not prove full reproducibility.

If extracted links are unrelated, third-party, stale, or placeholders, continue through project/author pages and search the title plus `code`, `implementation`, and `github`. Existing irrelevant links must not suppress this search. A 404 concerns that URL, not every official location. Network errors, rate limits, and unreadable listings remain pending.

## 5. Apply thresholds

| Gate | Pass condition |
|---|---|
| G1 | Verified publication or official acceptance in an allowed venue and main track. |
| G2 | When no formal version is found: a survey with at least 100 verified citations, **or** a first/corresponding author meeting the authority rule below. G2 substitutes for G1, not G3 or G4. |
| G3 | Official implementation, except surveys and purely theoretical papers. |
| G4 | At least one verified author affiliation is a university with QS overall rank ≤ 200, or a company/research institute on the retained allowlist. |

Authority: the first or corresponding author has a G4-qualifying affiliation, or a verified Google Scholar h-index ≥ 40. Check author identity and role. For citation/h-index evidence, record provider, URL, and retrieval date. Look up citations only for G2 or when the user requests highly cited papers. Do not add counts from different providers. A non-survey's citation count alone does not bypass the gates; explicitly report such exclusions when relevant.

For citation counts, public OpenAlex or Semantic Scholar APIs can supplement inaccessible web pages. Match title and DOI/arXiv ID, record the returned work ID, and state whether the provider combines preprint and formal versions. A citation count does not establish acceptance. Respect access errors and rate limits.

University ranks include ties at 200. Subject rankings, regional rankings, reputation, and remembered rankings do not replace current overall-rank evidence. See `institutions.md` for rank bands and unavailable data.

## 6. Report decisions

Group by requested year and distinguish published, accepted awaiting proceedings, and preprint-only status. For each qualifying paper, give:
- Title and formal/acceptance link, arXiv ID if present, and both relevant years.
- Verified institutions, QS edition/rank/source or non-university allowlist basis.
- Official implementation URL and ownership evidence, or G3 exemption.
- G1–G4 status, with the unused alternative gate marked `N/A`, plus material limitations.

Finish with separate **Excluded** and **Pending verification** tables. Give the failing gate and evidence, or the missing fact and attempted lookup. State the qualifying count against the target, completed keyword combinations, and any shortfall or unreviewed hits. For rule audits, distinguish confirmed false negatives, intentional policy exclusions, already-passing papers, and unresolved cases. State sampled coverage and link any alias issues filed.
