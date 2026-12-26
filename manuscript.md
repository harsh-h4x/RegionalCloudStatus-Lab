---
title: "Temporal Leakage in Regional Cloud Incident Benchmarks"
subtitle: "A longitudinal audit of archived Google Cloud Service Health records, 2022–2026"
author: "Harsh Sharma"
date: "27 December 2026"
geometry: "margin=0.85in"
fontsize: 11pt
papersize: a4
documentclass: article
colorlinks: true
linkcolor: blue
urlcolor: blue
fig-pos: "H"
---

**Research manuscript — author review**

**Abstract.** Public cloud incident archives expose both location identifiers attached to individual messages and a consolidated account of historical impact. A benchmark that substitutes the latter for the former can reward or penalize an alert router using information that was not encoded in the message being evaluated. Retained messages may also differ from earlier observed versions. We examine 5,028 changes to an unofficial Git archive of Google Cloud's public Service Health JSON feed from November 2020 through November 2026, of which 5,023 are parseable. Applying a conservative schema and completeness rule to the 993 distinct stable incident identifiers yields 200 closed incidents beginning March 2022–October 2026 and 811 active updates with populated location arrays. With the special global identifier removed, substituting the final location inventory changes 100/811 update sets (12.33%); 33/200 incidents exhibit disagreement. The substitution introduces 1,036 update–location pairs absent from the retained message and omits 67 present pairs. A separate matched analysis of 766 active messages from 185 incidents, observed while open within 24 hours of recorded update creation, finds 13 changes to non-global location sets between first archived and retained versions (1.70%). Among 186 incidents first observed while open within 24 hours of recorded creation, 139 have a different final onset. These are measured properties of public reporting records, not actual missed notifications or cloud service outages. The findings motivate versioned, observation-time benchmark labels and transparent temporal provenance. We provide analysis code, derived factual tables and immutable commit references.

**Keywords:** Cloud reliability; incident communication; hindsight bias; temporal leakage; service health; alert routing; reproducible measurement.

# 1. Introduction

A regional cloud incident has at least two descriptions. It has the evolving scope that a service provider associates with incident communications as events unfold, and it has a retrospective inventory of locations associated with the incident after closure. These descriptions need not coincide. Locations can be affected at different times, initial assessments can be revised, and a final incident report may broaden or narrow the documented scope. Both descriptions can be valid for their intended purpose, yet they are not interchangeable. In particular, an evaluation of a regional notification system needs to define whether its reference labels represent an input message, the initial state seen by a collector, or the eventual historical assessment.

Google Cloud Service Health's public JSON schema separates affected locations associated with an update from currently and previously affected locations associated with the incident [1,2]. At closure, the previously affected list describes the historical inventory of impact. The update-level field describes the locations reported as affected at the time of posting. A classifier benchmark that uses the closed inventory as if it were the locations available at each earlier decision collapses these temporal roles. Thus a discrepancy is not in itself a provider defect. It is a difference between two legitimate label sources that can become misleading when used outside their intended roles.

Our pilot analyzed a single response on 26 December 2026 and found discrepant active updates in two of seven eligible incidents. A single retained response cannot establish whether earlier scope was itself subsequently edited; further, a handful of incidents cannot characterize the distribution or sensitivity of this measurement. The present study expands the evidence using snapshots stored in an existing public Git archive. It tests whether an observed location set for the same message changes over time, separates this phenomenon from the intentional distinction between a message and the final incident inventory, and inspects revisions to onset fields without treating modification timestamps as evidence of substantive change.

We make three contributions:

1. A temporally indexed archive audit, with explicit coverage limitations, stable identifiers, a conservative schema-completeness gate, and incident-level denominators.
2. A directional quantification of how substitution of final incident scope changes benchmark labels; sensitivity comparisons for aggregate locations, the reported end, first-active-only observations, and incident-cluster resampling.
3. A matched version analysis directly measuring changes in archived update scopes and incident onset values before and after closure, rather than inferring edits from timestamp gaps.

The work is intentionally limited to public reporting. We neither measure private service telemetry nor infer a provider's intention, system reliability, customer impact or notification delivery performance from an archived message. Our question is what benchmark objective a given historical record can legitimately support.

# 2. Related work and operational context

## 2.1 Measuring service failures

Oppenheimer, Ganapathi and Patterson studied problem reports from large Internet services to characterize failure causes and prevention opportunities [3]. That work illustrates the value of incident records and the distinction between underlying component failures and service-visible outcomes. It also demonstrates why a public record cannot substitute for access to complete operational observations. Hauer and colleagues later formalized a user-perceived availability metric that distinguishes patterns of unavailability across time windows [4]. Their work addresses measurement of failure experience and system behavior; ours focuses on a property of supplier communication records.

The distinction is relevant to site reliability engineering. Monitoring is designed around user-facing signals and actionable decisions [5]. A message from a third-party provider may be an input to a regional alert decision, but it cannot replace customer-specific measurements or independent availability probes. Google distinguishes broadly reported public incidents from individualized Personalized Service Health [1]. The public feed therefore does not enumerate all disruptions affecting every customer project. Our numerator is a difference between fields, not a count of actual failures.

## 2.2 Historical incident corpora

Akintade, Bello and Ekpobimi reconstructed 4,181 cloud incident lifecycles across four providers from archived public status records, demonstrating the importance of archival recovery and risks posed by rolling histories [6]. Their work examines incident duration, reporting delay and lifecycle reconstruction. We ask whether a regional benchmark label changes with the choice and version of a structured field. We do not claim that reconstruction of status histories, onset-delay measurement, or cloud outage datasets are new.

The Cloud Uptime Archive provides failure and availability traces across Internet services, sometimes with both operator-reported and user-reported observations [7]. Its framing reinforces the importance of explicitly specifying the source and observation unit. Rather than combine incompatible provider schemas or merge external user reports with provider records, we study one provider's fields. This permits matched comparisons without inventing cross-provider regional mappings.

## 2.3 Regional status fields

The official Google documentation distinguishes update-level location scope from the consolidated previously affected inventory [1,2]. Substitution of the latter for the former is therefore a counterfactual benchmark rule, not a proposed correction of provider data. We measure its consequences because it is a plausible shortcut when using historical incident records.

A separate issue is versioning. The schema contains created, when and modified timestamps. A modification time is a useful record attribute, but it is not sufficient evidence of what actually changed. Matching content under a stable update key across archived versions allows a more direct assessment, subject to capture limitations.

# 3. Research questions

**RQ1 — Terminal field substitution.** For active updates in an eligible closed incident, how often does using the final location inventory instead of retained update-level scope change the reference set? Which direction does the difference take?

**RQ2 — Sensitivity and clustering.** How sensitive are counts to the interpretation of aggregate location tokens, exclusion of post-end messages, weighting of incidents versus updates, and the mix of observed incidents?

**RQ3 — Recorded revisions.** For a message observed in an open incident and subsequently retained in the closed record, how often does its non-global location set differ at the same creation timestamp? How does capture lag affect the comparison?

**RQ4 — Onset revisions.** For incidents first observed while open, how often does recorded incident onset change by the last closed snapshot, and what is the direction and magnitude of the shift?

The questions were operationalized before computing full-archive results. The study is exploratory, builds upon a previously examined pilot and is not a preregistered confirmatory trial. We do not use hypothesis tests to claim population-level generalization.

# 4. Data and provenance

## 4.1 Archived public status observations

Our source is the unofficial Git repository outages/gcp-outages [8], which stores the provider's public status feed in gcp_outages.json. Its documented workflow periodically fetches the provider's JSON endpoint [9] and commits changes. The pinned tip analyzed here is 1cccb9f1f68d888414b23cf62974c91a5ae16a37 (5 November 2026, 08:00:53 UTC); the first file-changing commit is 5d10d42d6f75f758e477b732687f96001c2810ca (7 November 2020, 01:44:15 UTC). We traverse the file revisions chronologically and read Git objects locally without executing archive code. A programmed polling schedule is not an independently verified collection schedule. A snapshot's commit timestamp is a proxy for when the collector persisted a modified response, not exact retrieval time or earliest public availability.

The path has 5,028 file-changing revisions. Five failed JSON parsing; we retain their commit identifiers in the summary and exclude them rather than interpreting them as empty incident lists. The 5,023 valid snapshots supply 993 distinct stable incident IDs. The archive also includes 33 distinct number-only legacy identifiers. We do not add these to the stable-ID count since migration may create overlaps. No duplicate stable incident ID was present within a valid snapshot and file-changing commit times were monotonic in the traversed history.

![Figure 1. Valid file-changing snapshots by UTC commit year. The first and last calendar years are partial; the counts do not measure polling attempts.](figures/archive-coverage.png){width=90%}

Figure 1 illustrates uneven coverage. The archive counts measure captured changes, not scheduled poll attempts. A long period between commits could be a period in which the feed did not change or an interval in which data collection did not succeed; the commit history does not distinguish those cases.

## 4.2 Unit and eligibility

The incident key is the stable provider ID. Within incidents, the update key is its creation timestamp normalized to UTC (with the when field used as fallback during ingestion if created is absent). Missing and duplicate keys are detected. Display names are not used as keys because the provider identifies them as unstable. For each incident, we preserve its first and last observed states and the first and last observed versions of each update. These include corresponding Git commits, observation times, structured location IDs, status and onset/end fields. Text is hashed for internal version comparison, without reproducing narratives in the distributed package.

We select the last closed record of each stable incident, requiring a defined onset, a present historical location array, at least one retained update with status SERVICE_DISRUPTION or SERVICE_OUTAGE, and populated location arrays for every such active retained update. Records with ambiguous within-incident update keys are excluded. We distinguish missing arrays from empty arrays; both are ineligible for the complete active-scope cohort. We do not infer regions from message text.

| Stage / reason | Count |
|---|---:|
| File-changing commits attempted | 5,028 |
| Valid JSON array snapshots | 5,023 |
| Stable incident IDs, last observed closed | 993 |
| Excluded: historical location array absent | 133 |
| Closed records with historical location array | 860 |
| Excluded: no retained active-status update | 499 |
| Closed records with at least one active update | 361 |
| Excluded: active scope missing or empty | 161 |
| Eligible closed incidents | 200 |
| Active retained updates in eligible incidents | 811 |

*Table 1. Cohort selection. Exclusions are sequential; count definitions are not interchangeable.*

All 993 stable IDs have a closed last-observed record, not proof that every real-world incident eventually closed. Only 200 meet the complete active-scope rule. The first eligible incident is recorded as beginning on 18 March 2022, and the last on 20 October 2026. We impose schema eligibility rather than presuming a single calendar date as the exact introduction of regionalized fields. Records excluded due to incomplete structured scope are not necessarily erroneous or unimportant. Older schemas, information-only notices and omitted fields can cause exclusion.

## 4.3 Location representation

Each location set contains the exact identifiers present in the relevant array with duplicates removed. We remove the special global identifier from the primary comparison, because it is not a concrete geographic region, while retaining other identifiers as supplied. We do not expand multi-region labels into constituent regions, because this requires date- and service-specific mappings.

For sensitivity, we use a region-shaped identifier subset matching the pattern ^[a-z]+-[a-z]+[0-9]+$. This is an explicitly syntactic rule, not an exhaustive provider-approved ontology. Identifiers such as us-central1 are included and nam5 is excluded. We preserve the update denominator even if applying this rule produces an empty set. A future study could use dated catalog snapshots to model additional semantics.

# 5. Methods

## 5.1 Static substitution

Let $A_{it}$ denote the non-global location set carried by retained active update $t$ in incident $i$, and $F_i$ denote the non-global final historical inventory. A reference generator using the static rule assigns $F_i$ to every active update. The disagreement indicator is $D_{it}=1$ when $A_{it}$ differs from $F_i$, and zero otherwise.

We count shared identifiers (intersection of the sets), omitted identifiers (present in the message but absent from the final list) and added identifiers (present in the final list but absent from the message). Our report includes the update-weighted proportion of $D=1$, incident-level share with any discrepancy, and the macro average of incident-level proportions. Directional location pairs are not unique physical regions: an identifier can contribute one pair per update.

This is not a count of actual false or missing notifications. The chosen reference is the retained message, and the static rule changes that reference. For a different benchmark objective, the terminal inventory may itself be appropriate. We quantify the consequences of treating both as interchangeable, rather than attributing error to the provider.

## 5.2 Sensitivity and uncertainty

We repeat the calculation with global included; restrict to region-shaped identifiers; retain updates at or before the reported end; and take only the first active update per incident. The first two variants alter representation while preserving the update denominator. The latter two modify the eligible update set. Year and severity strata are descriptive.

We sample the 200 observed incidents with replacement in 10,000 replicate analyses (seed 20261226), computing pooled disagreement in each replicate. This incident-cluster resampling respects the nesting of updates within incidents that share the same terminal scope. Its empirical percentile range describes sensitivity to the mix of observed incidents, not a statistically representative sample of all cloud incidents. No binomial test treating messages as independent is used.

## 5.3 Paired archive versions

For each eligible retained update we identify its first archived version with a structured location array; its incident must be open, its status active and its location array populated. The update key is unchanged. We compute observation lag from recorded update creation to the corresponding repository commit timestamp, selecting nonnegative lags within 24 hours and comparing sensitivity within one hour.

Let $O_{it}$ be the first observed scope. The matched cohort supports three comparisons: first-observed scope versus terminal retained update; first-observed scope versus terminal incident inventory; and terminal retained update versus terminal inventory. The first directly measures an observed content difference for a message key; the other two address whether using the final inventory is appropriate for different reference definitions. Because a recorded observation could follow an unobserved earlier version, the analysis does not enumerate every revision.

We compare digests of the full update text in the first structured and terminal versions. Different digests demonstrate that the strings differ but do not classify semantic significance. Changes to the modified field, text hash and location set are separately counted; none is silently interpreted as a causal explanation.

## 5.4 Onset revisions

We select eligible incident records whose initial archived state was open, with nonnegative observation lag within 24 hours of its recorded incident creation. We compare first-observed begin with the begin in the last closed observation. Negative shifts indicate an earlier retrospective onset and positive shifts a later one. We report direction, median signed and absolute nonzero shifts, and extrema. A 1-hour cutoff is a sensitivity analysis. Neither version is independently verified as the true onset experienced by customers.

# 6. Results

## 6.1 RQ1: terminal inventory substitution

The primary sample includes 200 incidents, 811 active updates and a median of three active updates per incident (range one to 41). The static inventory rule changes 100/811 location sets (12.33%). At least one update differs in 33/200 incidents (16.5%); 167 have identical non-global sets throughout. Five incidents contain an omitted pair, 29 contain an added pair, and one contains both.

| Quantity | Value |
|---|---:|
| Active updates | 811 |
| Different sets | 100 (12.33%) |
| Incidents with at least one difference | 33/200 (16.50%) |
| Shared update–location pairs | 7,732 |
| Omitted update–location pairs | 67 |
| Added update–location pairs | 1,036 |
| Retained message pairs | 7,799 |
| Static-rule pairs | 8,768 |

*Table 2. Non-global reference comparison. Pair totals count repeated membership at distinct update keys.*

The net addition of 969 pairs conceals both directions. The static rule introduces 1,036 pairs absent from corresponding retained messages and removes 67 retained pairs. This asymmetry is consistent with the final inventory's aggregate purpose: earlier messages may list fewer locations than were ultimately attributed to an incident. The final inventory is not invariably a superset of every retained message, however, because omissions occur in five incidents. Comparing the union of all available structured retained update scopes (including inactive messages) with the final inventory once per incident yields 42 non-global incident–location pairs present only in the update union and one pair present only in the final inventory. The latter result illustrates that fields need not reconcile as a simple union of retained updates.

The 2026 pilot results are reproduced within the larger archive's eligible terminal cohort: seven incidents, 50 active updates, 14 differences, 11 omitted and six added pairs. Its higher descriptive rate is not inconsistent with the broader sample; the observed incidents were different across years. It is a useful consistency check, not an independent temporal holdout.

## 6.2 RQ2: sensitivity to location policy and cohort mix

| Alternative definition | Different / eligible | Shared | Omitted | Added |
|---|---:|---:|---:|---:|
| Non-global (primary) | 100/811 | 7,732 | 67 | 1,036 |
| Include all identifiers | 123/811 | 7,942 | 68 | 1,066 |
| Region-shaped identifiers only | 74/811 | 7,534 | 65 | 827 |
| Through recorded end | 88/710 | 7,164 | 65 | 998 |
| First active per incident | 26/200 | 1,901 | 39 | 185 |

*Table 3. Exploratory sensitivity. The directional columns count pairs; the second column counts updates.*

![Figure 2. Sensitivity of update-set disagreement and directional location-pair counts. Omission is plotted on the left and addition on the right.](figures/sensitivity.png){width=98%}

Counting global increases disagreement to 15.17%; retaining region-shaped IDs reduces it to 9.12% while keeping the 811-update denominator. Both interpretations can be useful when specified by an alerting application; the variation demonstrates that the representation must be explicit. There are 101 retained active updates after the reported end, of which 12 disagree. The end-limited analysis yields 12.39% (88/710) but removes those 101 records. It is not our primary rule, since a live collector cannot know that a later incident summary will retrospectively place the end before a message timestamp. The one-first-active variant yields 13%, while the macro average of per-incident disagreement proportions is 10.66%.

| Start year | Incidents | Active updates | Different | Omitted | Added |
|---|---:|---:|---:|---:|---:|
| 2022 | 50 | 240 | 17 | 0 | 237 |
| 2023 | 63 | 249 | 33 | 0 | 403 |
| 2024 | 70 | 239 | 24 | 25 | 209 |
| 2025 | 10 | 33 | 12 | 31 | 181 |
| 2026 | 7 | 50 | 14 | 11 | 6 |

*Table 4. Observed eligible cohorts by UTC start year. Different archive capture and eligibility rates prevent a claim about outage frequency.*

![Figure 3. Year-stratified disagreement with update and incident denominators. The 2025 and 2026 sample sizes are relatively small.](figures/annual-disagreement.png){width=90%}

The 2022–2024 incidents dominate the complete cohort. The higher descriptive fractions in 2025 and 2026 cannot establish a deterioration trend: these are smaller cohorts, archive coverage is uneven, and the reporting population may have evolved. The high-severity stratum contains 43/248 discrepant updates, the medium stratum 57/556, and the low stratum zero out of seven. The latter represents only three incidents, so we make no broad claim about severity.

Incident-cluster resampling yields a median pooled disagreement of 12.27% and 2.5th–97.5th empirical percentiles of 7.52%–17.93%. These are variations under resampling the observed 200 incidents rather than population confidence limits. The one incident with the highest number of discrepancies contributes 11/100 changes. Large multi-location incidents contribute many repeated location pairs across updates, motivating our separate reporting of updates, incidents and directional pairs. None of these quantities is a calibrated customer notification failure probability.

## 6.3 RQ3: matched versions establish observed scope changes

Of 811 eligible terminal active updates, 767 had their first structured observation in an open incident. One was not an active, populated first structured version. The remaining 766 satisfy the nonnegative 24-hour lag requirement, spanning 185 incidents. Commit-time lag has a median of 605.5 seconds (10.1 minutes), a minimum of 11 seconds and maximum of 11,588 seconds (3.22 hours). Of these, 746 were observed within one hour. These are lags to repository commit from the recorded creation field, not measurements of provider publication or delivery delay.

| Matched comparison | Different / eligible | Shared | Omitted | Added |
|---|---:|---:|---:|---:|
| First observed vs retained | 13/766 (1.70%) | 7,427 | 97 | 21 |
| First observed vs final inventory | 91/766 (11.88%) | 7,412 | 112 | 952 |
| Retained vs final inventory | 88/766 (11.49%) | 7,383 | 65 | 981 |

*Table 5. The first set is the reference and the second is the substitute in each row. All rows exclude global and retain the same 766 update keys.*

![Figure 4. Three reference comparisons on the matched 24-hour cohort. Scope revisions and final-inventory substitution are distinct measurements.](figures/temporal.png){width=90%}

The 13 first-to-retained differences provide direct evidence that the structured scope of a captured message can differ from its later retained version without changing its creation key. They are not explained merely by observing the modified timestamp. In total, this comparison yields 97 omitted and 21 added pairs relative to initial captured scope. Including global yields 18 changes; retaining only region-shaped IDs gives eight. Among the 746 updates captured within an hour, the 13 first-to-retained changes persist (13/746); 89 first-to-final differences remain.

Examples in the paired-result table make the observations inspectable at exact source commits. For incident RjNTHWDbP1x8zQk8U7nL, a message with recorded creation 2023-12-04 03:56:29 UTC contains 39 non-global identifiers at first observation and no non-global identifiers in the retained version, which contains global. In the July 2026 VMware incident T8gmtofFSTGT5tbhyciF, the message created 2026-07-15 00:13:18 UTC changes from three to four non-global identifiers. In the 2025 incident ow5i3PPK96RduMcb1SsW one matched message loses 11 non-global identifiers and another gains 13. These descriptions compare public fields for the same timestamp; they are not independent evidence of user impacts. The first and terminal Git references accompany the CSV.

Text hash differs for 78/766 matched messages and the modified timestamp changes for 269/766. These are not equivalent counts of changed scope. Across the 200 eligible terminal incidents, 271 of 1,154 adjacent update pairs have an earlier modified time equal to the next creation time (23.48%). The December pilot's 59/62 alignment was therefore not representative of the complete cohort. An adjacent timestamp match must not be interpreted as a count of substantive editing. A digest comparison establishes that strings differ, not why or how they changed.

## 6.4 RQ4: recorded onset is revised

Fourteen of the 200 eligible incidents were first captured in a closed state and do not enter the onset-version comparison. The remaining 186 were first observed while open within 24 hours of recorded incident creation. The final begin field differs in 139/186 (74.73%): 135 move earlier, four later and 47 remain unchanged. The median signed nonzero shift is −4,840 seconds (−80.7 minutes), and its median absolute magnitude is 5,030 seconds (83.8 minutes). Extreme changes are −1,120,919 seconds (approximately 12.97 days) and +777,600 seconds (nine days).

![Figure 5. Direction and magnitude of changes in first-observed versus terminal onset. The magnitude panel shows the empirical cumulative distribution over 139 nonzero shifts, with a logarithmic time axis.](figures/onset-shifts.png){width=96%}

When we require first observation within one hour of incident creation, 136/182 (74.73%) begin fields change (132 earlier and four later). Hence the observed pattern persists in the more immediate cohort. We do not interpret these changes as evidence of actual system outage length, provider delay, or deception. An initial begin may be provisional or already revised. A benchmark that computes reporting delay against the terminal onset can differ from one using the onset as observed at the relevant decision time. It must identify which timing definition it is evaluating.

# 7. Implications for benchmark design

The terminal and temporal comparisons answer different questions. A retrospective inventory of impact appropriately uses the historical incident fields. A replay of retained communication uses the scope stored on the message, but that scope may incorporate revisions. A benchmark of a historical collector's routing decision ideally uses an observed version and a collection timestamp. Treating these references as equivalent can contaminate evaluation even when each field is valid for its intended purpose.

We propose the following minimal provenance record for regional alert benchmark observations:

| Field | Purpose |
|---|---|
| Stable incident and update IDs | Join comparable records |
| Provider creation and modification times | Preserve source metadata |
| Collector observation time and source digest | Anchor recorded observations |
| Observed scope and status | Define the reference version |
| Terminal historical inventory | Preserve a separate impact reference |
| Dated location policy / mapping | Specify aggregate-region semantics |
| Missing, empty or failed observation | Avoid imputation of unknowns |

*Table 6. Suggested benchmark record schema. This requires an authorized source or prospective observation stream, not privileged access to a cloud provider.*

An evaluation suite can explicitly distinguish observed-message scope, retained-message scope and final-inventory scope. It can report directional pair discrepancies under each reference and preserve the three inputs alongside a model's output. When actual notification delivery is the outcome, independent delivery receipts and recipient scope would be needed. A difference in provider metadata alone is not evidence that a person was alerted unnecessarily or missed a warning.

The same principle applies to timing. If a benchmark measures response speed from a final begin value, it should say that the reference is a retrospectively recorded onset. It cannot assume the terminal value was available to the sending system earlier. A useful diagnostic then compares delays under version-specific and final onset definitions, without conflating either with actual service degradation or notification receipt. Our archive-based comparison of begin fields illustrates the need for such separation.

Preserving input provenance also supports reproducibility. An immutable digest and source commit, together with a normalized factual record where allowed, permit comparison of two versions even when the live provider feed has rolled forward. A benchmark should record failed retrievals, source retention and ambiguity instead of treating them as evidence of an absence of incidents.

# 8. Threats to validity

**Archive coverage.** This is an unofficial collector, not a provider-signed archival record or independent service availability monitor. Commits record changed responses, not every scheduled fetch. The median gap between valid file-changing commits is 1.35 hours; the largest exceeds 51 days. These gaps may be due to unchanged data, missing observations or other collection conditions. The archive does not furnish a complete log of successful requests. A message may have been revised before the first captured observation. Observed scope differences are consequently not every change ever made; absence of a matched difference does not prove that a message was never edited.

**Selection.** The public dashboard covers a defined set of incidents, not all customer-project issues. The complete structured active cohort consists of 200 of 993 stable IDs. This improves interpretability at the cost of coverage and excludes earlier schemas, information-only or differently coded records, and incomplete arrays. Observed annual and severity fractions cannot be generalized to provider-wide outage trends or private tenant experiences.

**Units and clustering.** Repeated updates share an incident's final set, and a multi-location case can contribute many pairs. Reporting the incident denominator and macro average addresses interpretation; cluster resampling gives a descriptive measure of sensitivity to reweighting observed incidents but cannot remove systematic selection. A binomial confidence interval treating 811 messages as independent would overstate the evidence.

**Location ontology.** Global and multiple-region labels remain distinct exact identifiers. The region-shaped subset is a transparent syntactic sensitivity rule, not a complete region ontology. Mapping overlap, zone semantics and product-specific multi-regions requires time-versioned provider definitions. We do not impute missing arrays from text. The observed discrepancy may arise from valid historical aggregation, revised attribution, location granularity or record revision rather than a provider error.

**Temporal interpretation.** Commit time is a proxy for archival observation; actual retrieval and provider-posting times may differ. An archive can observe a record after an earlier revision already occurred. A text digest establishes string inequality but not substantive meaning. A modified timestamp records metadata, not necessarily a scope change. Onset shifts reflect documented values, not true customer-experienced starts. Active updates retained after a retrospectively recorded end may reflect reporting cadence, remediation updates or related follow-up; they do not prove continuing impairment.

**External validity and research rights.** This investigation examines one provider with an unusually usable structured schema. Generalization to other platforms would require a documented alignment of scope and identifier semantics. The source archive is publicly available but its README attributes the data to Google Cloud; public access does not constitute permission to redistribute all narratives. The distributed research package includes original code, factual derived records, and commit-level pointers rather than cloning or republishing the provider's text. The human author should review applicable data terms, intellectual-property rights, any venue data policies, and the draft's AI-assistance disclosure before a public deposit.

# 9. Reproducibility and data availability

The companion contains the pinned Git object references, a script for ingestion of the local archive, scripts for the primary analysis and supplemental onset comparison, five plotted figures, per-incident and per-update factual CSVs, and SHA-256 hashes of distributed files. Ingestion traverses the archived file's Git history using Git object reads; it does not execute the archive's workflow or send any request to provider production services. Each valid inventory row includes the commit hash, timestamp, blob object hash, JSON byte size and record counts; invalid revisions are listed in the machine-readable summary. The analysis includes no synthetic incidents. Figures depict deterministic results of the real archived records.

To reproduce, clone the public source archive [8] through its ordinary access path, preserve the specified commit, then run the companion's ingest_archive.py, analyze_archive.py, supplemental_analysis.py and plot_results.py. The core ingestion and analysis use Python's standard library; plotting requires Matplotlib and NumPy. The independent_check.py script reads the archived Git objects for the selected terminal and matched updates instead of relying on the derived index, and independently reconstructs 811 terminal counts, 766 matched version comparisons, and 186 incident onset pairs. The independent checks reproduce all headline results.

We exclude complete source narratives and the raw cloned archive from the companion. A future public deposit of the reviewed factual tables and original code in a long-term data repository with an immutable identifier would improve accessibility. A DOI identifies an archived object and is not evidence that a paper has been accepted or peer reviewed.

The data originate from existing public provider communication records. No human-subject collection, private customer information, credentials or access to provider workloads is involved. Generative AI assisted with the drafting, analysis code, verification and figure preparation. The manuscript is an author-review draft; Harsh Sharma remains responsible for scientific review, authorship, accuracy and compliance with the target venue's requirements before submission.

# 10. Conclusion

Neither a final regional inventory nor a retained incident update is automatically an independent record of what an earlier receiver saw. We examined 5,028 file changes in a public archive and selected 200 eligible closed incidents with 811 active structured updates. Substituting the final regional inventory changed 100 reference sets and 1,103 directional location pairs. Paired open-to-closed observations identified 13 non-global scope differences across 766 update keys and 139 changed begin fields among 186 matched incident records. These are distinct measurements, requiring distinct reference definitions.

Our practical contribution is a measured case for temporal label provenance. Historical records are valuable, but a benchmark should define the relevant message version, observation time, location policy and intended outcome. With those properties preserved, evaluations can distinguish intentional historical aggregation from observable revision and avoid silently applying later information to earlier decisions. A prospective follow-up should preserve actual delivery receipts, capture failures and customer-specific scope to evaluate notification delivery, which this archive cannot establish.

# References

1. Google Cloud. *Use Google Cloud Service Health as a fallback*. Personalized Service Health documentation, updated 10 December 2026. <https://docs.cloud.google.com/service-health/docs/service-health-fallback>.
2. Google Cloud. *Service Health incident history JSON schema*. Accessed 26 December 2026. <https://status.cloud.google.com/incidents.schema.json>.
3. D. Oppenheimer, A. Ganapathi, and D. Patterson. Why do Internet services fail, and what can be done about it? *4th USENIX Symposium on Internet Technologies and Systems*, 2003. <https://www.usenix.org/conference/usits-03/presentation/why-do-internet-services-fail-and-what-can-be-done-about-it>.
4. T. Hauer, P. Hoffmann, J. Lunney, D. Ardelean, and A. Diwan. Meaningful Availability. *17th USENIX Symposium on Networked Systems Design and Implementation*, pp. 545–557, 2020. <https://www.usenix.org/conference/nsdi20/presentation/hauer>.
5. Google. Monitoring Distributed Systems. In *Site Reliability Engineering*, chapter 6, 2016. <https://sre.google/sre-book/monitoring-distributed-systems/>.
6. A. A. Akintade, W. A. Bello, and H. O. Ekpobimi. The Silence Before the Update: Reconstructing a Decade of Cloud Incident Lifecycles Across Four Providers from the Public Record. *International Journal of Computer Applications*, 187(153), 53–65, 2026. <https://www.ijcaonline.org/archives/volume187/number153/the-silence-before-the-update-reconstructing-a-decade-of-cloud-incident-lifecycles-across-four-providers-from-the-public-record/>.
7. Cloud Uptime Archive — Traces of Cloud/Web/Games Failure and Availability. Dataset, Zenodo record 14712442, 2025. DOI: 10.5281/zenodo.14712442. <https://zenodo.org/records/14712442>.
8. outages/gcp-outages contributors. *gcp-outages: Unofficial Git history of Google Cloud outages*. Pinned revision 1cccb9f1f68d888414b23cf62974c91a5ae16a37 (5 November 2026). <https://github.com/outages/gcp-outages/tree/1cccb9f1f68d888414b23cf62974c91a5ae16a37>. 
9. Google Cloud. *Service Health public incident history*. <https://status.cloud.google.com/incidents.json>. Incident history index: <https://status.cloud.google.com/summary>. Live feeds are not immutable archives.
