# What verifiers miss

A customer paid twice. The refund total was right, but half the money went back against the wrong invoice. Would a payment checker catch it?

**All six model-written checkers caught the mistake in all 24 trials.** A simpler checker we built after studying the data missed it every time, even though it agreed with all 747 earlier answers.

## Same total, wrong invoice

The original invoice and its duplicate each had a refundable balance of 6,400 cents. The customer wanted the duplicate cleared. Two refunds of 3,200 cents against the duplicate did that. Moving the first refund to the original invoice left 3,200 cents on each.

Our [simple checker](invoice_check.py) counted completed operations and compared the total with the request. It never checked which invoice received the money. The 747 earlier examples gave it no reason to.

![The correct plan clears the duplicate. The other plan leaves half the balance on each invoice.](fig2_invoice_allocation.svg)

## What the earlier tests missed

One retry checker scored 69 out of 69 by rejecting every plan. Every plan in that test was invalid. When we gave it 48 valid retries, it rejected those too.

We tested 30 Python checkers across five tasks in a fictional payment system. Each checker saw 24 examples of each kind.

| Cases we used | Checkers that made at least one mistake |
| --- | ---: |
| Invalid plans | 0 of 30 |
| Standard valid plans | 1 of 30 |
| Other plans the rules allow | 3 of 30 |

Those same three checkers had failed an earlier hand-written audit. Matching valid and invalid plans by customer made no difference to the chance of finding an error. Every violation was rejected, so the result depended entirely on which valid plans we chose.

## How this study fits with the earlier work

[Small Judges, Invented Details](https://github.com/dimension-drifter/small-judges-invented-details/blob/main/WRITEUP.md) found that a judge could catch planted mistakes in writing and still miss details a model invented on its own. That raised a question about test design. Would a judge still catch a mistake if nobody had planted it?

[Missing Rules, Not Missing Judgment](https://github.com/dimension-drifter/missing-rules-not-judgment/blob/main/WRITEUP.md) compared language models and Python checkers on refund and payment plans. We reused its payment simulator and archived decisions here, then changed which actions the checkers had to evaluate.

## Read or reproduce the study

The [paper](PAPER.md) includes the methods, results and technical appendix. The [payment rules](t2_rules.md) define valid actions in this simulation. The [claim ledger](claims.csv) maps the numbers to the files in [evidence.zip](evidence.zip) and this folder.

With Python 3.11 or newer, run:

```sh
python -B verify.py
```

The script checks saved decisions and regenerates the figures in a temporary directory. It needs no network access or extra packages. To repeat the slower sampling analysis, run `python -B verify.py --full`.

[Methods and credits](PAPER.md#12-reproduction-and-attribution) · [MIT license](LICENSE)
