# Research artifact release and archive checklist

**Status:** author-review draft. This project is not a peer-reviewed publication or a deposited research archive. The [citation metadata](../CITATION.cff) identifies the draft; the [machine-readable reproducibility record](../reproducibility.json) records the exact existing source revision, upstream revision and Git blob identifiers for selected material.

## Before a research release or archive deposit

- [ ] The human author reviews the manuscript, methods, attribution, AI-assistance disclosure, limitations, aggregate counts and the treatment of third-party material.
- [ ] Reproduce the analysis at the pinned source and archive revisions, without executing upstream code or contacting live cloud services. Record Python, Git, Matplotlib and NumPy versions and operating system; compare aggregate results including the 200-incident cohort and the 811-update analysis.
- [ ] Reproduce all figures from the verified aggregates and compare their plotted values. Do not treat font/layout differences or a successful figure render as statistical validation.
- [ ] Audit every file included in a prospective release for privacy and redistribution rights. The license covers original analysis and rendering scripts only. Do not bundle the upstream narratives or normalized per-update archive.
- [ ] In a fresh working directory, generate an explicit manifest of release file names and SHA-256 digests; independently verify the final files after publishing. The Git blob identifiers in the current provenance file are not SHA-256 release hashes.
- [ ] Review the citation metadata and describe the artifact as a draft until the author's review is complete. Confirm actual versions and dates, not hypothetical publication identifiers.
- [ ] For a future archive, choose a suitable repository only after reviewing the author's rights, policies, fees if any, account requirements, and public visibility. Do not claim a DOI until one has actually been assigned and verified.
- [ ] Separate any future archive deposit or journal submission from peer-review acceptance; record the exact public status and link at the time it changes.

This checklist is a readiness aid; no external archive submission, DOI registration, or journal claim has been made. The source and aggregate data pointers can be inspected against the [pinned project commit](https://github.com/harsh-h4x/RegionalCloudStatus-Lab/tree/f2715940a7b1858479201f4de6c9c9902f6b220a), with the unofficial [public archive source](https://github.com/outages/gcp-outages) acquired independently under applicable terms.
