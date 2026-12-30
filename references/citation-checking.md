# Citation checking

For each use of a source, check **PubMed → Scite → publisher**. At each stop, independently check the reference, the reported numbers, and the claim. Continue after a match, a miss, or a blocked source. Record only evidence actually available at that stop.

## Build the inventory

1. Identify the manuscript version and scope. For a complete audit, include the abstract, body, tables, captions, notes, and supplied supplements. Check visible text against the formatted file if citation fields, superscripts, grouped ranges, or OCR make extraction uncertain.
2. Map each in-text citation to its reference entry. Split compound statements into individual testable claims. Expand grouped citations and assign each source to the clause it appears to support. Give each claim and reference pair a unique ID at each location. Reuse retrieved records for a repeated paper but reassess every use.
3. Save the original wording, printed reference, numbers and context before looking anything up. Keep interval bounds with their estimate. Flag ambiguous links, duplicates, unused references and missing entries. Separate the author's own findings from estimates attributed to another paper.
4. Use the [audit worksheet](#audit-worksheet) for a manuscript. For a single question, an inline table with the same checks is sufficient. For a bibliography alone, check identity and notices across all three sources, mark both content fields as na, and request the citing passages if needed.

## Apply these tests at every source

| Test | Compare the manuscript with what you actually found |
| --- | --- |
| Reference | Check title, author order as available, journal, online and issue years, volume, pages or article number, DOI, PMID, and version. Explain differences in dates. Record corrections, expressions of concern, withdrawals and retractions. |
| Numbers | Compare every count, denominator, percentage, unit, sign, estimate, confidence level and bounds, P value or threshold. Match the population, subgroup, outcome, time point, reference group, exposure contrast, weighting, adjustment set, and model. Show the manuscript and source values side by side. |
| Claim | Check direction, scope, uncertainty, study design, methods, and strength of inference. Distinguish association from causation, null evidence from proof of no effect, and a study's findings from its discussion of other studies. State exactly which part is supported or missing. |

A correct number can accompany an unsupported claim. A risk ratio, odds ratio, and hazard ratio are distinct measures. A per-doubling result cannot establish a comparison between quartiles. If the paper reports a different value for the target model, flag the mismatch even when the quoted value appears in an adjacent column. If the target estimate is absent from accessible material, leave it unverified.

Accept rounding only when the source value rounds to the reported precision. Show both values. Label justified calculations or conversions as derived and show the formula, inputs, and units. Never add precision or infer an exact P value from a threshold. A valid identifier or search snippet alone cannot establish content.

## 1. PubMed

- Search [PubMed](https://pubmed.ncbi.nlm.nih.gov/) by PMID or DOI, then exact title with author and year if necessary. When an identifier points elsewhere, keep the printed and candidate records separate. Confirm the correct work using multiple fields.
- Read the actual entry, including abstract, publication type and linked notices. To retrieve records by PMID in batches or if the page fails, run `python3 scripts/pubmed_records.py PMID [PMID ...]` from the skill root and save its JSON output locally. Inspect its missing IDs and linked records. Search by title before concluding a paper was not found.
- Record the PMID link, identity differences, exact numbers and supporting or conflicting language available in the abstract. Mark details missing from the abstract as unverified. Lack of a PubMed record says nothing about the truth of the claim. Keep PMC full text separate from the PubMed abstract.

## 2. Scite

- Use the connected Scite tools when available. Run `verify_papers` on the printed references or DOIs in batches of up to 20. Inspect matched identifiers, authors and publication details with `search_literature` as needed. Record discrepancies and editorial notices.
- Check each claim with `check_claim` scoped to **one matched DOI** using `dois`. Use concise public terms for the reported finding and try a synonym if the first search misses. Look up the paper by PMID or title when the DOI is missing. Inspect `read_fulltext` or targeted `search_literature` excerpts for the corresponding model, numbers and context. Check the returned source type. An abstract fallback gives abstract-level evidence.
- Confirm that direct text belongs to the target DOI and describes the relevant result. In `matchedStatements`, look for `stance=states` from the target paper. Smart Citations, including those marked supporting or contrasting, describe what **other authors** say. Report relevant challenges separately. Citation counts and Scite's verified label cannot settle either content test.
- If the connector is unavailable, try the accessible Scite record. If only metadata or citing statements can be read, record that limit and leave both content tests unverified. A failed keyword search alone cannot disprove a claim.

## 3. Publisher

- Follow the DOI to the journal's article page or find the exact article on the publisher's site. For datasets, guidelines or reports, use the responsible agency or issuing organization's official page. Record the actual destination and version.
- Check the version of record, correction notices, and any replacement or retraction. Read the relevant methods, results, tables, figure axes, legends, footnotes, and supplements. For a table value, capture table number, row, column, model and defining footnotes. Inspect the rendered page if extracted columns or symbols are ambiguous.
- Verify all three tests again. Identify the exact evidence location and any discrepancy between the abstract and full text. Respect access restrictions. A publisher abstract can support only what it states. Document access limits and the specific missing table or text. Use an authorized PDF or PMC copy as **separately labeled** evidence, including version and source. Keep the publisher access status accurate.

## Reconcile and report

- Keep all three observations visible. Shared abstracts count as one underlying piece of evidence. Prefer the corrected version of record for the same analysis and explain any conflicts. Never resolve a disagreement by voting. A retracted or withdrawn paper warrants a prominent warning even when the quotation is accurate.
- For grouped references, explain what each source contributes and whether the set covers the claim. For conflicting or incomplete results, give the relevant manuscript location, reported and published values, source link and pinpoint, reason, and smallest justified correction or next check. Keep proposed changes separate from the manuscript.
- Lead with materially wrong citations, numbers, or interpretations. Then report unresolved items, access gaps, and any editorial notices. Count distinct references and claim–reference pairs separately. Report coverage by stage, including how much was abstract-only. Distinguish an attempted check from direct verification. State any unreviewed scope. Link to the worksheet for larger audits.

## Audit worksheet

Use a fresh project output directory. The commands below assume the skill root as the working directory and absolute paths to the project files. Both helpers use Python 3 and the standard library.

Create a UTF-8 `pairs.csv` with columns `id,location,reference,claim,reported_numbers`. Use a stable ID per pair, the reference as printed, and `na` for a nonnumeric claim. For a reference without citing text, put `na` in both content fields. Retain the original inventory to detect omitted or changed rows.

```sh
python3 scripts/citation_audit.py init /path/to/pairs.csv /path/to/checks.csv
python3 scripts/citation_audit.py check /path/to/pairs.csv /path/to/checks.csv
```

Run `init` once, then `check` after completing the worksheet. Fill the three rows per pair in sequence. Save progress as you work. Use CSV-aware writing so commas and quotation marks survive. Record the access level actually examined. For absent or inaccessible records, use unverified identity. When only metadata is available or the work cannot be identified, use unverified for all applicable content checks. Use ISO dates and the following fields.

| Column | Values |
| --- | --- |
| access | `full_text`, `excerpt`, `abstract`, `metadata`, `not_found`, `unavailable`. Use excerpt only for direct passages in the target work. |
| source, locator | Record URL or DOI, then section, page, or table cell. When absent, record the lookup and specific reason. |
| identity | `match`, `metadata_error` (same work, incorrect citation details), `wrong_work`, `unverified` |
| numbers, observed | `match`, `rounded`, `derived`, `mismatch`, `unverified`, `na`. Record source values for every numerical decision. For a missing detail, record any partial values and specify what is missing. |
| support | `supported`, `partial`, `contradicted`, `unsupported`, `unverified`, `na`. Reserve unsupported for adequate examination showing the source does not address the claim. Contradicted requires affirmative conflicting evidence. |
| evidence, notices, date | Explain the comparison or access gap, identify notices or enter `none_found` or `unchecked`, and record the date checked as YYYY-MM-DD. |

Run `check` before delivery. Correct recording errors from actual evidence. Report any incomplete work honestly. The helper checks coverage and consistency. It cannot judge a scientific claim or detect a citation omitted from the initial inventory.
