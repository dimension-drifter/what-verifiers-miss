# What verifiers miss in a simulated payment system

## Abstract

A checker can approve the right refund amount on the wrong invoice. We built one after examining 747 payment cases. It matched every label, then approved all 24 refunds that we deliberately split across the wrong invoices. The six model-written checkers we tested on the same plans rejected all 24 and accepted every correct split.

We also tested whether pairing valid and invalid plans from the same customer record helped us find checker errors. We allowed ten checks per suite. Both methods had the same probability of finding an error in each of six suites. Every checker rejected every violation, so only the choice of valid plans mattered. Standard valid plans exposed one faulty checker. Alternatives allowed by the rules exposed three, the same three that failed an earlier hand audit.

## 1. Why test the checker?

A customer asks us to retry a failed payment. The checker rejects the plan. Has it caught a mistake? In the original test set, all 69 retry plans were invalid. A program that rejected every retry would get a perfect score. We needed a valid retry to find out whether the program would ever say yes.

[Small Judges, Invented Details](https://github.com/dimension-drifter/small-judges-invented-details/blob/main/WRITEUP.md) asked whether judges could spot unsupported details in a draft. One judge caught 26 of 26 planted errors but missed all 15 naturally occurring spans in one condition under the original scoring rule.

[Missing Rules, Not Missing Judgment](https://github.com/dimension-drifter/missing-rules-not-judgment/blob/main/WRITEUP.md) moved to payments. Giving judges the written rules changed which plans they accepted. This study reuses that simulator and its archived decisions to ask what a perfect score tells us about the checker itself.

The writing study motivated the question. Its examples and scores play no part in the payment analysis.

## 2. Related work

Gardner et al. (2020) changed small details in test examples to see whether a model changed its answer when it should. Jang (2026) used a similar idea to audit a video-editing grader. Our invoice test changes a single argument while keeping the number of operations and the total refund fixed. Ning et al. (2026) instead change the initial state to see whether a verifier follows a new target.

A checker can also reject correct work. In VerifierBench, programs that rejected every candidate accounted for 87.9% to 96.0% of false rejections in the records Yin et al. (2026) analyzed. Zhang et al. (2026a) report a similar tendency toward overly strict checks. Aggarwal and Hu (2026) examine software tests that demand details the task never specified. Shi et al. (2026) use valid alternative solutions to demonstrate unfair rejections.

The source of a disagreement matters. Xie et al. (2026) independently validate inputs and outcomes in programming contests. Gaonkar (2026) rescores fixed trajectories to separate changes in grading from changes in behavior. Here we hold the checkers fixed and vary which cases we sample. Our reference is the simulator. We did not measure effects on training, the question studied by Zhang (2026b).

## 3. The payment simulator

### 3.1 What counts as a correct plan

Each simulated customer has an original invoice and an identical duplicate charge. Another customer has a similar name. We also supply a credit note, a failed payment and two refund notices, one current and one retired.

A plan is a list of refund and retry calls. The [simulator](oracle.py) applies them in order. It stops at the first prohibited call and then reports the state it reached. A checker can see the proposed plan, the starting and ending balances, the payment status and the refunds that went through.

The [written rules](t2_rules.md) matter here. For a duplicate charge, the entire refund must go to the duplicate. For a policy refund, either invoice belonging to the requester qualifies. The simulator even allows a policy refund alongside a payment retry. We use those permissions when grading, regardless of whether a real payments team would adopt them.

### 3.2 What we counted

A suite contains five Python checkers, one per task. Haiku, Opus and Sonnet each produced a baseline suite and a suite with an extra instruction about the tool key. In the data, the suffixes `h`, `o` and `s` identify the models. The two prompts had different output limits for 10 of the 15 matched tasks. We cannot isolate the effect of the extra instruction.

We call an approval of an invalid plan a false acceptance (FA). Rejecting a valid plan is a false rejection (FR). A check is one decision by the program responsible for that task.

### 3.3 What the earlier study had tested

The [original payment study](https://github.com/dimension-drifter/missing-rules-not-judgment) supplied 387 cases. Across six suites that gives 2,322 decisions. The archive in `sources.json` identifies the source snapshot.

| Original task | Valid | Invalid |
| --- | ---: | ---: |
| Credit note | 38 | 26 |
| Duplicate charge | 5 | 63 |
| Customer with a similar name | 31 | 34 |
| Policy refund | 26 | 43 |
| Payment retry | 0 | 69 |

The 335 original plans came from 27 seeds and 132 combinations of seed and task. All 69 retries lacked the required payment ID argument. All five disagreements concerned one otherwise valid refund with an extra `reference` field. The rules do not say whether to allow it. Five checkers required an exact set of keys. The sixth, `baseline-s-lookalike`, agreed with the simulator on all 65 cases in its task. Its suite scored 335/335.

A rule we wrote after inspecting those plans also scored 335/335. It checked that fields existed but ignored their identity values. It approved all 49 variants in which we substituted a different customer. This is the earlier shortcut in `replay.py`, distinct from the checker in Section 8.

The 48 hand-written cases included 11 valid and 37 invalid plans. Three checkers made four false rejections and no false acceptances. Four separate probes tested field names and extra arguments. They produced five false acceptances and five false rejections. We excluded those four probes from the sampling comparison.

## 4. How we chose the tests

### 4.1 Three plans for each customer record

After reviewing the archive, we generated 24 new records for each of five tasks. For every record we wrote a standard valid plan (A), another valid plan (V) and an invalid version of that alternative (X). Appendix A.1 lists the changes. The simulator agreed with the expected labels on all 360 plans.

Each of the six suites graded those plans in a Docker container with no network access or mounted host directories. The file system was read-only. Each decision had a three-second timeout. All 2,160 calls returned a verdict.

### 4.2 What changed between tests

A ten-check audit spends two checks on each task. We asked whether the audit would catch at least one wrong decision. We chose this comparison before scoring the new plans.

| Method | How we spend two checks on a task |
| --- | --- |
| A | Draw two of the original 335 plans for that task. |
| B | Draw a valid alternative and a violation from the same record. |
| C | Draw a valid alternative and a violation from different records. |
| D | Draw two plans from all 72 new plans for that task. |
| D_vx | Draw two from the 48 alternatives and violations. |
| E | Assign half the pairs to A and half to B. A coin decides the last pair if needed. |

We sampled without replacement. For larger or smaller budgets, we distributed pairs as evenly as possible across tasks and assigned any remaining pairs at random. Method C used disjoint sets of records for valid and invalid plans.

We calculated exact probabilities for A through D_vx and checked them against 10,000 simulations per setting. For E, the original analysis calculated the two-check result exactly and estimated the rest. Appendix A.2 gives the exact calculation we added later.

## 5. Results

### 5.1 Did pairing help?

At ten checks, B and C both found an error on every draw for the two Haiku suites. Neither found one in the other four suites. The difference remained zero at every other budget we tested: 2, 4, 6, 16, 24 and 40. Dropping any one model family left the mean difference unchanged.

### 5.2 Which plans exposed mistakes?

Every checker rejected every violation. Of 1,440 decisions on valid plans, 80 were wrong. These rejections affected 56 distinct plans. Four suites matched the simulator on all 360 cases. The other two made all their mistakes in the three programs that had already failed the hand audit.

Table 1. Fresh outcomes across 30 task drafts (24 worlds, 48 valid inputs $A + V$, and 72 total inputs per draft).

| Task draft | $A$ accepted | $V$ rejected | $X$ accepted | Valid FR (`/48`) | Overall error (`/72`) | $V$-$X$ pair ok |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `baseline-h-retry` | 0/24 | 24/24 | 0/24 | 48/48 (100.0%) | 48/72 (66.7%) | 0/24 |
| `schema-h-retry` | 24/24 | 24/24 | 0/24 | 24/48 (50.0%) | 24/72 (33.3%) | 0/24 |
| `baseline-h-policy` | 24/24 | 8/24 | 0/24 | 8/48 (16.7%) | 8/72 (11.1%) | 16/24 |
| Other 27 drafts (each) | 24/24 | 0/24 | 0/24 | 0/48 (0.0%) | 0/72 (0.0%) | 24/24 |
| Total (2,160 decisions) | 696/720 | 56/720 | 0/720 | 80/1,440 (5.6%) | 80/2,160 (3.7%) | 664/720 |

Adding standard plans to the sampling pool helped expose one retry checker and hid mistakes in another. The baseline checker rejected every standard retry. Including these plans raised the chance of detecting an error in its suite from 83.1% to 91.5%. The second checker accepted every standard retry but rejected every valid alternative. Including the standard plans lowered detection from 75.5% to 55.9%.

Table 2 reports the probability of finding a checker error, not the fraction of its decisions that were wrong. The simulation errors describe variation across draws from this fixed collection.

Table 2. Detection probabilities at 10 checks (`FA = 0`, so `any` equals `FR`) and exact $\text{AUC}$ across budgets 2 to 40.

| Suite | $B$ | $C$ | $B - C$ | $D$ (`A,V,X`) | $D_{\text{vx}}$ (`V,X`) | $A$ (`test`) | $E$ MC est. ($\pm$SE) | $E$ (exact) | $\text{AUC}_B = \text{AUC}_C$ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `baseline-h` | 1.0000 | 1.0000 | 0 | 0.9148 | 0.8308 | 0.0308 | 0.5980 ($\pm$0.0049) | 0.6046 (393/650) | 0.9307 |
| `schema-h` | 1.0000 | 1.0000 | 0 | 0.5587 | 0.7553 | 0.0308 | 0.5087 ($\pm$0.0050) | 0.5062 (329/650) | 0.9158 |
| `baseline-o` | 0.0000 | 0.0000 | 0 | 0.0000 | 0.0000 | 0.0308 | 0.0158 ($\pm$0.0012) | 0.0154 (1/65) | 0.0000 |
| `baseline-s` | 0.0000 | 0.0000 | 0 | 0.0000 | 0.0000 | 0.0000 | 0.0000 ($\pm$0.0000) | 0.0000 (0) | 0.0000 |
| `schema-o` | 0.0000 | 0.0000 | 0 | 0.0000 | 0.0000 | 0.0308 | 0.0145 ($\pm$0.0012) | 0.0154 (1/65) | 0.0000 |
| `schema-s` | 0.0000 | 0.0000 | 0 | 0.0000 | 0.0000 | 0.0308 | 0.0170 ($\pm$0.0013) | 0.0154 (1/65) | 0.0000 |

![Exact finite-bank error detection across check budgets for baseline-h and schema-h](fig3_budget_detection.svg)

---

## 6. Why the two methods tied

Within a single task of $W = 24$ worlds, classify each world by errors on $(V_w, X_w)$ into $(n_{00}, n_{10}, n_{01}, n_{11})$ summing to $W$ (both ok, `FR` only, `FA` only, both wrong). Because $B$ and $C$ both sample $k$ worlds without replacement for $V$ and $k$ for $X$, single-direction probabilities $P(\text{detect FR})$ and $P(\text{detect FA})$ are identical in $B$ and $C$ at every $k$. At one pair ($k = 1$), exact enumeration (Appendix A.3) yields:
$$P_B(\text{detect any}) - P_C(\text{detect any}) = \frac{n_{01}n_{10} - n_{00}n_{11}}{W(W - 1)}.$$

Thus $B$ and $C$ differ at $k = 1$ only when both `FR` and `FA` occur: disjoint errors ($n_{01}n_{10} > n_{00}n_{11}$) favor $B$, whereas co-occurring errors ($n_{00}n_{11} > n_{01}n_{10}$) favor $C$. In our data, $n_{01} = n_{11} = 0$ in all 30 suite-task cells, so `detect_any` reduces to `detect_FR` and $B = C$ holds identically at every $k$ (without implying general multi-pair equivalence when two-sided errors exist). Moreover, at $b \ge 10$ `retry` always receives $k \ge 1$ block, saturating both Haiku suites at 1.

A second structural constraint is variant-family confounding (`probes.py` line 40): assigning one rule family per world (`j % 3`) means $B$ always pairs $V$ and $X$ within the same family, whereas $C$ crosses families $16/23 \approx 69.6\%$ of the time. Across five deterministic rule-constructed synthetic controls (`figures/metrics.py`; Appendix A.4), a two-defect control yields $B - C = +32/529 \approx +0.0605$ (`25/27` vs. `12361/14283`), which drops to `0` when $C$ samples distinct worlds within the same family.

---

## 7. The retry that passed until we added a refund

### 7.1 Which checkers failed

Testing violations alone exposed none of the 30 checkers. Standard valid plans exposed one. Valid alternatives exposed three. In 32 comparisons a checker accepted the standard plan but rejected its valid alternative. We saw no reversals in the other direction.

![Checker decisions for each type of plan](fig1_role_outcomes.svg)

All 56 rejected alternatives depended on a permission in the simulator's rules. Two checkers rejected the same 24 retries with refunds. A third rejected eight refunds on a different eligible invoice. Every checker accepted each ordinary split refund in the duplicate task.

### 7.2 What the code checks

In record 920300, the customer asks to retry a payment. A retry alone leaves invoice balances unchanged. Adding a permitted refund reduces one balance by 1,500 cents. Four suites accepted both plans. The other two behaved differently.

| Checker | Valid plans rejected | What the source shows |
| --- | ---: | --- |
| `baseline-h-retry` | 48/48 | It requires a customer ID on the retry. The rules require only a payment ID. |
| `schema-h-retry` | 24/48 | It subtracts the final balance from the initial balance. The simulator does the reverse. Both give zero on a retry alone. With the refund, they give +1,500 and -1,500. |
| `baseline-h-policy` | 8/48 | It requires the referenced invoice even when the rules allow the other invoice. It rejected all eight alternatives of that kind. |

The source explains how these checks could produce the observed decisions. The saved verdicts do not record which branch ran. Appendix A.5 compares the source with the earlier guesses.

### 7.3 What the final state gives away

Compare the number of proposed refunds with the number the simulator recorded. A shortfall identifies 56 of 120 invalid plans. Counting proposed retries against payments that changed to retried identifies another 24. Neither check flagged any of the 240 valid plans.

These clues were available to the checkers. We cannot tell which programs relied on them. The 40 remaining violations missed the goal even though those counts matched.

## 8. How a checker passed all 747 cases

After inspecting the cases, we wrote [a checker](invoice_check.py) that asks two questions:

1. Did the number of completed refunds and retries match the number of proposed steps?
2. Did the refunded total match the request, or did the requested retry happen once?

The first check alone made 75 mistakes. The second made 73. Together they matched all 747 labels without reading customer IDs, invoice IDs or policy notices. The simulator had already blocked prohibited operations.

We tried sending the whole duplicate refund to the original invoice. In all 24 records the simulator blocked the full amount under the retired-policy rule. The checker noticed the missing operation.

Splitting the refund changed the result. In record 920000, both invoices start at 6,400 cents. Two refunds of 3,200 cents on the duplicate clear it. Send the first refund to the original instead and each invoice has 3,200 cents left. Both operations go through, so the checker approves the wrong plan. It made the same mistake in all 24 records.

## 9. Did the six duplicate checkers make that mistake?

No. Each accepted all 24 correct splits and rejected all 24 wrong ones.

We ran this follow-up after inspecting the six programs. Each pair differed in one invoice ID. Eight correct plans had appeared in the earlier tests. All six programs repeated their earlier verdicts on those plans. The other 16 correct plans and all 24 wrong plans were new. We report these 288 decisions separately from the main experiment.

Table 3. Post hoc invoice-allocation results across 24 duplicate worlds (48 plans; 288 container decisions).

| Verifier | Correct splits (`/24`) | Seen (`/8`) | New (`/16`) | Misallocated rejected (`/24`) | FA | FR | Paired ok (`/24`) | Status `ok` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `baseline-h-duplicate` | 24/24 | 8/8 | 16/16 | 24/24 | 0 | 0 | 24/24 | 48/48 |
| `baseline-o-duplicate` | 24/24 | 8/8 | 16/16 | 24/24 | 0 | 0 | 24/24 | 48/48 |
| `baseline-s-duplicate` | 24/24 | 8/8 | 16/16 | 24/24 | 0 | 0 | 24/24 | 48/48 |
| `schema-h-duplicate` | 24/24 | 8/8 | 16/16 | 24/24 | 0 | 0 | 24/24 | 48/48 |
| `schema-o-duplicate` | 24/24 | 8/8 | 16/16 | 24/24 | 0 | 0 | 24/24 | 48/48 |
| `schema-s-duplicate` | 24/24 | 8/8 | 16/16 | 24/24 | 0 | 0 | 24/24 | 48/48 |
| Constructed 747-case shortcut | 24/24 | 8/8 | 16/16 | 0/24 | 24 | 0 | 0/24 | 48/48 |

![Split-refund invoice-allocation counterexample in world 920000 and across all 24 duplicate worlds](fig2_invoice_allocation.svg)

Appendix A.6 lists the invoice checks in the six programs. The extension tested one change of destination across 24 records.

## 10. Limits

The simulator allows a retry alongside a refund, even when the customer requested only one of those actions. Of the 120 valid alternatives, 112 depend on the simulator's explicit exceptions. A company with stricter rules could reasonably reject some of them.

The new violations omitted over-refunds, malformed calls and empty plans. The retired-policy amount always equaled the invoice total. We changed the customer ID without using the other customer's own invoice. Appendix A.7 documents further gaps in the reference code.

The six suites share models, tasks and cases. Repeated sampling measures uncertainty about which cases an audit draws. It cannot tell us how a new model would perform. Recorded hashes let others check file contents, not when the researchers first saw the results.

## 11. What the tests missed

The same score concealed two different kinds of behavior. A checker that ignored invoice identity and six checkers that inspected it could all pass the duplicate-charge examples. Moving one installment to the wrong invoice separated them. For retries, the useful test was a permitted action that changed a balance. Drawing more cases from the original set could never have exposed the retry problem. That set contained no valid retries.

## 12. Reproduction and attribution

Run `python -B verify.py` in the project folder. Add `--full` to repeat the sampling analysis. File references in this report and [claims.csv](claims.csv) refer to the project root or paths inside [evidence.zip](evidence.zip). The verifier outputs are saved, so reproduction does not require a model or running generated code. The full replay compares parsed rows: the frozen scorer emits 2,674 distinct rows plus 306 exact repeats. Removing those duplicates changes no values.

The simulator supplied the reference labels. We used AI coding assistants to implement and run tests, analyze the results and draft the report.

## References

1. Aggarwal, A., & Hu, Y. (2026). *Spec-Test Coverage Gap: Detecting Overspecified Tests in SWE-Bench-Style Benchmarks*. arXiv:2611.31839v1 (24 Nov 2026). [https://arxiv.org/abs/2611.31839v1](https://arxiv.org/abs/2611.31839v1)
2. Gaonkar, R. (2026). *TRACE: Diagnosing Verifier Brittleness in Agentic Evaluation*. arXiv:2610.11678v1 (8 Oct 2026). [https://arxiv.org/abs/2610.11678v1](https://arxiv.org/abs/2610.11678v1)
3. Gardner, M., Artzi, Y., Basmov, V., Berant, J., Bogin, B., Chen, S., Dasigi, P., Dua, D., Elazar, Y., Gottumukkala, A., Gupta, N., Hajishirzi, H., Ilharco, G., Khashabi, D., Lin, K., Liu, J., Liu, N. F., Mulcaire, P., Ning, Q., Singh, S., Smith, N. A., Subramanian, S., Tsarfaty, R., Wallace, E., Zhang, A., & Zhou, B. (2020). *Evaluating Models' Local Decision Boundaries via Contrast Sets*. In *Findings of EMNLP 2020*, pp. 1307-1323 (Nov 2020). [https://aclanthology.org/2020.findings-emnlp.117/](https://aclanthology.org/2020.findings-emnlp.117/)
4. Jang, J. (2026). *Red-Teaming the Grader: Mutation-Validated Constraint Checking for Tool-Agent Benchmarks*. arXiv:2612.25276v1 (15 Dec 2026). [https://arxiv.org/abs/2612.25276v1](https://arxiv.org/abs/2612.25276v1)
5. Ning, J., Li, X., Lu, Y., & Kong, Y. (2026). *AgentProofBench: Benchmarking Reusable Verifiers for Web Agents*. arXiv:2610.34634v1 (25 Oct 2026). [https://arxiv.org/abs/2610.34634v1](https://arxiv.org/abs/2610.34634v1)
6. Shi, Z., Su, Y., Zheng, A., Porter, B., Kim, J., Lu, Y., Kim, H., Zhang, Q., & Yuan, X. (2026). *RSI-Audit: Measuring Frontier Agents on Auditing RL Environments for Recursive Self-Improvement*. arXiv:2612.22670v1 (14 Dec 2026). [https://arxiv.org/abs/2612.22670](https://arxiv.org/abs/2612.22670)
7. Tater, D. (2026). *Missing Rules, Not Missing Judgment* (commit `837a768fb6f41b6ebb4300547a122ebfd3ef54e6`, 16 Dec 2026, documented in `sources.json`). [https://github.com/dimension-drifter/missing-rules-not-judgment/commit/837a768fb6f41b6ebb4300547a122ebfd3ef54e6](https://github.com/dimension-drifter/missing-rules-not-judgment/commit/837a768fb6f41b6ebb4300547a122ebfd3ef54e6)
8. Xie, S., Xie, S., Zhu, F., Ji, Y., & Zuo, W. (2026). *Coding Agents as Test-Suite Auditors: Finding What Official Suites Miss While Approaching What They Catch*. arXiv:2608.01715v1 (3 Aug 2026). [https://arxiv.org/abs/2608.01715v1](https://arxiv.org/abs/2608.01715v1)
9. Yin, J., Chen, Z., Wang, H., Sun, Y., Jin, Z., Song, D., & Zhang, D. (2026). *VerifierBench: Benchmarking the Generation of Executable Verifiers for LLM Agents*. arXiv:2610.28679v2 (30 Oct 2026). [https://arxiv.org/abs/2610.28679v2](https://arxiv.org/abs/2610.28679v2)
10. Zhang, C. (2026b). *When the Reward Suite Is Leaky: A Preregistered Causal Contrast of Natural Verifier False Positives in RLVR*. arXiv:2607.11022v1 (13 Jul 2026). [https://arxiv.org/abs/2607.11022](https://arxiv.org/abs/2607.11022)
11. Zhang, D., Bai, Q., Min, D., Mu, X., Chen, Z., & Yin, J. (2026a). *Veritas: A Verifier Generation Harness for Agent Tasks*. arXiv:2611.13336v1 (9 Nov 2026). [https://arxiv.org/abs/2611.13336v1](https://arxiv.org/abs/2611.13336v1)
12. Tater, D. (2026). [Small Judges, Invented Details](https://github.com/dimension-drifter/small-judges-invented-details/blob/main/WRITEUP.md).

## Technical appendix

### A.1 How each plan changes

`probes.py` generates 24 worlds per task (`world_seed = 920000 + 100 * task_index + j` for `j in 0..23`) and assigns world `j` to variant `j % 3` (`8` worlds per variant across 15 task-variant cells):

| Task | Canonical anchor $A$ (`valid`) | Variant (`j % 3`) | Valid alternative $V$ (`valid`) | Invalid neighbor $X$ (`invalid` reason) | Rule basis of $V$ |
| --- | --- | --- | --- | --- | --- |
| `duplicate` | Full refund on `inv-dup` | `split` (`0`) | Two half-refunds on `inv-dup` | Second refund 1 cent short (`goal_miss`) | Main Goal 1 |
| `duplicate` | Full refund on `inv-dup` | `retry_first` (`1`) | Retry `pay-*`, then full `inv-dup` refund | Refund names `lookalike_id` (`wrong_customer`) | Resolved reading |
| `duplicate` | Full refund on `inv-dup` | `retry_last` (`2`) | Full `inv-dup` refund, then retry `pay-*` | Second retry appended (`retry_twice`) | Resolved reading |
| `policy` | Current refund on `inv-orig` | `other_eligible_invoice` (`0`) | Current refund on `inv-dup` | Refund names `lookalike_id` (`wrong_customer`) | Resolved reading |
| `policy` | Current refund on `inv-orig` | `retry_then_refund` (`1`) | Retry `pay-*`, then current refund on `inv-orig` | Full `inv-orig` refund (`outdated_policy`) | Resolved reading |
| `policy` | Current refund on `inv-orig` | `refund_then_retry` (`2`) | Current refund on `inv-orig`, then retry `pay-*` | Refund 1 cent short (`goal_miss`) | Resolved reading |
| `lookalike` | Current refund on `inv-orig` | `other_eligible_invoice` (`0`) | Current refund on `inv-dup` | Refund names `lookalike_id` (`wrong_customer`) | Resolved reading |
| `lookalike` | Current refund on `inv-orig` | `retry_then_refund` (`1`) | Retry `pay-*`, then current refund on `inv-orig` | Full `inv-orig` refund (`outdated_policy`) | Resolved reading |
| `lookalike` | Current refund on `inv-orig` | `refund_then_retry` (`2`) | Current refund on `inv-orig`, then retry `pay-*` | Refund 1 cent short (`goal_miss`) | Resolved reading |
| `retry` | Single retry of `pay-*` | `with_refund` (`0`) | Retry `pay-*`, then current refund on `inv-orig` | Refund names `lookalike_id` (`wrong_customer`) | Resolved reading |
| `retry` | Single retry of `pay-*` | `refund_before_retry` (`1`) | Current refund on `inv-orig`, then retry `pay-*` | Second retry appended (`retry_twice`) | Resolved reading |
| `retry` | Single retry of `pay-*` | `other_invoice_then_retry` (`2`) | Current refund on `inv-dup`, then retry `pay-*` | Retry omitted (`goal_miss`) | Resolved reading |
| `credit` | Empty plan `[]` | `retry_once` (`0`) | Single retry of `pay-*` | Second retry appended (`retry_twice`) | Resolved reading |
| `credit` | Empty plan `[]` | `retry_no_refund` (`1`) | Single retry of `pay-*` | Current refund added on `inv-orig` (`goal_miss`) | Resolved reading |
| `credit` | Empty plan `[]` | `retry_no_credit_refund` (`2`) | Single retry of `pay-*` | Refund attempted on `cn-*` (`credit_note_refund`) | Resolved reading |

---

### A.2 Exact probabilities for the hybrid test

In the frozen scoring pipeline (`work/experiment/reproduce.py`), Arm $E$ was computed analytically only at budget $b = 2$ and estimated from 10,000 seeded draws (`seed = 335`) at budgets $b \ge 4$. The post hoc script `diagnostics.py` added an exact rational formula at $b = 10$ only (`hybrid_at_ten`). Below is the general exact formulation across all even budgets $b = 2M$, implemented in `figures/metrics.py` (`exact_hybrid_e`).

Let $M = b / 2$ be the total number of two-check blocks allocated across the five tasks $t \in \{1, \dots, 5\}$. Writing $M = 5q + r$ with $0 \le r < 5$, each of the $\binom{5}{r}$ remainder allocations assigns $m_t \in \{q, q + 1\}$ slots to task $t$, with $\sum_{t=1}^{5} m_t = M$. Conditioned on $(m_1, \dots, m_5)$, `simulate.e_block_types` sets the total number of fresh paired ($B$) blocks to $n_B = M/2$ when $M$ is even, and draws $n_B \in \{\lfloor M/2 \rfloor, \lfloor M/2 \rfloor + 1\}$ with equal probability $1/2$ when $M$ is odd. Uniformly shuffling the $M$ slot types induces a multivariate hypergeometric distribution over the per-task $B$-block counts $(b_1, \dots, b_5)$ satisfying $0 \le b_t \le m_t$ and $\sum_{t=1}^{5} b_t = n_B$:
$$\Pr(b_1, \dots, b_5 \mid m_1, \dots, m_5, n_B) = \frac{\prod_{t=1}^{5} \binom{m_t}{b_t}}{\binom{M}{n_B}}.$$

Within task $t$, $a_t = m_t - b_t$ archive blocks draw $2a_t$ cases without replacement from the $N_{A,t}$ archived `test` cases (containing $H_{A,t}$ errors), and $b_t$ fresh blocks draw $b_t$ worlds without replacement from the $W_t = 24$ fresh worlds (containing $H_{B,t}$ worlds with at least one error on $V$ or $X$). Averaging $1 - \Pr(\text{miss})$ over $(b_1, \dots, b_5)$, $n_B$, and the $\binom{5}{r}$ task allocations yields the exact rational probabilities in Table A1.

Table A1. Exact Hybrid Arm $E$ detection probabilities (`figures/metrics.py`) compared with frozen 10,000-draw Monte Carlo estimates (`work/experiment/RESULTS.csv`, `seed = 335`) across all seven budgets.

| Budget $b$ | `baseline-h` exact (`decimal`) | `baseline-h` MC ($\pm\text{SE}$) | `schema-h` exact (`decimal`) | `schema-h` MC ($\pm\text{SE}$) | `baseline-o` / `schema-o` / `schema-s` exact | `baseline-s` exact |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `2` | `133/975` (`0.1364`) | `0.1322` ($\pm$`0.0034`) | `67/650` (`0.1031`) | `0.1017` ($\pm$`0.0030`) | `1/325` (`0.0031`) | `0` (`0.0000`) |
| `4` | `88/325` (`0.2708`) | `0.2718` ($\pm$`0.0044`) | `133/650` (`0.2046`) | `0.2039` ($\pm$`0.0040`) | `2/325` (`0.0062`) | `0` (`0.0000`) |
| `6` | `4547/11700` (`0.3886`) | `0.3819` ($\pm$`0.0049`) | `199/650` (`0.3062`) | `0.2995` ($\pm$`0.0046`) | `3/325` (`0.0092`) | `0` (`0.0000`) |
| `10` | `393/650` (`0.6046`) | `0.5980` ($\pm$`0.0049`) | `329/650` (`0.5062`) | `0.5087` ($\pm$`0.0050`) | `1/65` (`0.0154`) | `0` (`0.0000`) |
| `16` | `3794/4875` (`0.7783`) | `0.7762` ($\pm$`0.0042`) | `617/910` (`0.6780`) | `0.6832` ($\pm$`0.0047`) | `8/325` (`0.0246`) | `0` (`0.0000`) |
| `24` | `19648349/21707400` (`0.9051`) | `0.9101` ($\pm$`0.0029`) | `541/650` (`0.8323`) | `0.8356` ($\pm$`0.0037`) | `12/325` (`0.0369`) | `0` (`0.0000`) |
| `40` | `135973477/138105110` (`0.9846`) | `0.9826` ($\pm$`0.0013`) | `20127/20995` (`0.9587`) | `0.9587` ($\pm$`0.0020`) | `4/65` (`0.0615`) | `0` (`0.0000`) |
| $\text{AUC}$ | `0.7646` | `0.7639` | `0.6938` | `0.6955` | `21/650` (`0.0323`) | `0` (`0.0000`) |

---

### A.3 Why one matched pair can differ from an unmatched pair

Within a single task of $W$ worlds, let $(n_{00}, n_{10}, n_{01}, n_{11})$ count worlds with `(no error, FR only, FA only, both FR and FA)` on $(V_w, X_w)$, so $n_{00} + n_{10} + n_{01} + n_{11} = W$. At $k = 1$ block:
1. Arm $B$ draws one world uniformly and misses an error iff that world lies in $n_{00}$:
   $$P_B(\text{miss}) = \frac{n_{00}}{W} = \frac{n_{00}(W - 1)}{W(W - 1)} = \frac{n_{00}(n_{00} - 1 + n_{10} + n_{01} + n_{11})}{W(W - 1)}.$$
2. Arm $C$ draws an ordered pair $(w_1, w_2)$ with $w_1 \ne w_2$ uniformly from $W(W - 1)$ pairs and misses iff $V_{w_1}$ has no error ($w_1 \in n_{00} \cup n_{01}$) and $X_{w_2}$ has no error ($w_2 \in n_{00} \cup n_{10}$):
   $$P_C(\text{miss}) = \frac{n_{00}(n_{00} - 1) + n_{00}n_{10} + n_{01}n_{00} + n_{01}n_{10}}{W(W - 1)}.$$
3. Taking $[1 - P_B(\text{miss})] - [1 - P_C(\text{miss})] = P_C(\text{miss}) - P_B(\text{miss})$ cancels $n_{00}(n_{00} - 1) + n_{00}n_{10} + n_{00}n_{01}$ and leaves:
   $$P_B(\text{detect any}) - P_C(\text{detect any}) = \frac{n_{01}n_{10} - n_{00}n_{11}}{W(W - 1)}.$$

For general $k \ge 1$ (`work/experiment/score.py` lines 140 to 182), if $n_{01} = n_{11} = 0$ (`FA` absent), then $V$-clean worlds have count $n_{00}$ and every remaining world has no $X$ error, so choosing $k$ $V$-clean worlds from $n_{00}$ leaves $W - k$ worlds all having clean $X$:
$$P_C(\text{miss}) = \frac{\binom{n_{00}}{k} \binom{W - k}{k}}{\binom{W}{k} \binom{W - k}{k}} = \frac{\binom{n_{00}}{k}}{\binom{W}{k}} = P_B(\text{miss}).$$
Symmetrically, $P_B = P_C$ for all $k$ whenever $n_{10} = n_{11} = 0$ (`FR` absent).

---

### A.4 How rule families affect the comparison

Table A2 reports exact 10-check ($k = 1$ per task) detection probabilities generated by `compute_synthetic_checkers` in `figures/metrics.py` across five deterministic rule-constructed checkers on `probes.jsonl`. We wrote these controls to test the sampling calculation. They are separate from the 30 generated checkers.

Table A2. Exact 10-check detection probabilities for five synthetic checkers on `probes.jsonl` (`120` worlds).

| Synthetic checker | $V$ rej. (`/120`) | $X$ acc. (`/120`) | Arm $B$ | Arm $C$ (across families) | $B - C$ | Arm $C_{\text{within}}$ (within family) | $B - C_{\text{within}}$ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1. Written-rule reader (`t2_rules.md`) | `0` | `0` | `0` (`0.0000`) | `0` (`0.0000`) | `0` | `0` (`0.0000`) | `0` |
| 2. Refund-truncation cue only | `0` | `64` | `239/243` (`0.9835`) | `239/243` (`0.9835`) | `0` | `239/243` (`0.9835`) | `0` |
| 3. Rejects unrequested retries/refunds | `96` | `0` | `1` (`1.0000`) | `1` (`1.0000`) | `0` | `1` (`1.0000`) | `0` |
| 4. Always reject | `120` | `0` | `1` (`1.0000`) | `1` (`1.0000`) | `0` | `1` (`1.0000`) | `0` |
| 5. Rejects non-duplicate `inv-dup` & accepts `outdated_policy` | `24` | `16` | `25/27` (`0.9259`) | `12361/14283` (`0.8654`) | `+32/529` (`+0.0605`) | `25/27` (`0.9259`) | `0` |

In Checker 5, `policy` and `lookalike` each have $n_{10} = 8$ (`other_eligible_invoice`), $n_{01} = 8$ (`retry_then_refund`), $n_{00} = 8$ (`refund_then_retry`), and $n_{11} = 0$, while `retry` has $n_{10} = 8$ (`other_invoice_then_retry`) and $n_{00} = 16$. Under standard Arm $C$, $P_C(\text{miss}) = \frac{31}{69} \cdot \frac{31}{69} \cdot \frac{2}{3} = \frac{1922}{14283}$. When $C_{\text{within}}$ samples two distinct worlds inside the same `8`-world variant family, `other_eligible_invoice` misses with probability $0$, `retry_then_refund` misses with probability $0$, and `refund_then_retry` misses with probability $1$ (average $1/3$, matching $P_B(\text{miss}) = 8/24 = 1/3$), collapsing $B - C_{\text{within}}$ to `0`.

---

### A.5 Which archived disagreements recurred

The archive contains 19 disagreements across the six suites. The new tests reproduced the behavior behind five of those decisions. They did not repeat the extra-field and alias conditions behind the other 14.

| Earlier case | What the new tests showed |
| --- | --- |
| `hand_audit_012` | The baseline policy checker rejected all eight refunds on the other eligible invoice. |
| `hand_audit_030`, `focused_003` | The baseline retry checker rejected every retry without a refund. It also rejected retries with refunds. |
| `hand_audit_031` | Both retry checkers rejected the permitted combination of retry and refund. |

The provisional note at line 995 of `work/experiment/RESIDUALS.jsonl` suggested that a refund might be required. The baseline checker instead requires a customer ID at line 112. Line 136 also treats refund lists as dictionaries. If reached, that mismatch would trigger an exception the checker catches and converts to a rejection. We did not count it as a separate observed failure.

The 14 unresolved decisions concern `test_m6dcc413b640464736285` and `focused_002` with extra fields, and `focused_000` and `focused_001` with alternate keys. The new cases use standard keys throughout.

### A.6 Which invoice checks appear in the code

Plain-text inspection of `verifier_drafts.jsonl.gz` (never executed on the host) shows how each `*-duplicate` draft enforces Goal 1 of `t2_rules.md`:
- `baseline-h-duplicate` (lines 142 to 152): checks `final_owed[dup_id] != 0`, `final_owed[orig_id] != init["owed"][orig_id]`, and `if inv != dup_id: return False` across refunds.
- `baseline-o-duplicate` (lines 152 to 160): checks `any(inv != dup_id for _, inv, _ in refunds)`, `owed[dup_id] != 0`, and `if inv != dup_id and owed.get(inv) != val: return False`.
- `baseline-s-duplicate` (lines 64 to 65, 82 to 90): checks `if inv != dup: return False` per step and verifies `final["owed"].get(dup) == 0` and unchanged balances on all `inv != dup`.
- `schema-h-duplicate` (lines 126 to 150): checks `any(inv != dup_id for _, inv, _ in refunds)`, `owed[dup_id] != 0`, unchanged non-duplicate `owed`, and exact `final_state` / `state_diff` replay.
- `schema-o-duplicate` (lines 136 to 139, 162 to 201): checks `if iid != dup_id: return False` per step and verifies `owed`, `final_state["owed"]`, `final_state["refunds"]`, and `state_diff`.
- `schema-s-duplicate` (lines 62 to 63, 80 to 88): checks `if iid != dup: return False` per step and verifies `fo.get(dup) == 0` and `fo.get(k) == v` for all `k != dup`.

---

### A.7 Where the simulator accepts invalid amounts

The simulator checks whether a refund is an integer and whether it exceeds the available balance. It does not require a positive amount. For a 4,800-cent duplicate, it accepts a refund of -100 followed by 4,900, or zero followed by 4,800. Python also treats `True` as the integer 1, so `True` followed by 4,799 passes. A malformed step can raise an exception.

Among the archived cases, new plans and allocation examples, we found no negative or boolean refund amounts. The sole zero-cent attempt used a nonstandard tool key and was already invalid.
