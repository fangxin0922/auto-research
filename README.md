# Auto Research

Auto Research is a modular Codex skill for scientific writing and research. Its first module checks whether a manuscript describes its cited sources accurately.

## Citation checking

For every claim and each paper cited for it, Auto Research visits **PubMed → Scite → the publisher** in order. Each stage records three separate answers.

| Question | What gets checked |
| --- | --- |
| Is this the right reference? | Authors, title, journal, publication dates, identifiers, version, corrections and retractions |
| Do the numbers match? | Estimates, interval bounds, P values, denominators, units, groups, models and time points |
| Does the work support the claim? | What the authors measured, what they found and how far the interpretation can go |

For example, a paper may report 25 cases. If a draft calls them *25 new cases*, the count can match while the source leaves the word *new* unverified.

A full audit produces a summary, a claim inventory, and a CSV worksheet showing the evidence, links, and access limits at each stage. You can trace a discrepancy to a specific table cell or passage. The manuscript stays unchanged unless you request edits.

## Install in Codex

Clone the repository into a new skill directory on macOS or Linux.

```sh
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
git clone https://github.com/fangxin0922/auto-research.git \
  "${CODEX_HOME:-$HOME/.codex}/skills/auto-research"
```

Open a new Codex task and attach a manuscript or give its path. Provide the supplement too if it contains citations to check.

```text
Use $auto-research to audit the citations in my manuscript and supplement.
Check every cited number and claim. Show discrepancies and evidence locations.
```

For a smaller task, paste the citing sentence and its reference.

```text
Use $auto-research to check whether this paper supports the comparison
and the confidence interval in this sentence.
```

## Access and limitations

Codex needs web access for source checks. Connect Scite for its reference and claim tools. Publisher access depends on the article and your subscriptions. The audit records unavailable material and distinguishes abstracts, direct passages and full text. A reference list alone supports a bibliographic review. To assess claims, include the citing text.

The Python helpers use the standard library. One retrieves PubMed records by PMID. The other checks worksheet coverage and consistency. Codex reviews the evidence and interprets the findings. Keep manuscripts and generated reports in your project directory, outside this repository.

## Modules and development

[Citation checking](references/citation-checking.md) is the first module. To add another, place its instructions under `references/` and register its task in [SKILL.md](SKILL.md). Add a helper under `scripts/` only when a repeatable operation benefits from one. Run the offline tests from the repository root with `python3 -m unittest discover -s tests -v`.
