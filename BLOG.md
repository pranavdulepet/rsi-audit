# Would you ship the winning edit?

[Waiting for Gödel](https://arxiv.org/html/2612.06167v1#S4) is an interesting paper in which two agents are given three different tries to improve a coding assistant. One of the agents is a self-improved editor agent and the other is not. The original editor has an average score of 71.7 and the one that has gone through some self-improvement loops got 74.1. You might think that self-improving helps until you realize the original coding assistant scored a 75.0 on its own.

RSI is the thing everyone is talking about recently from big labs to independent researchers on X. We can define RSI (recursive self improvement) as when an AI system improves an AI system in a loop over time. [OpenAI](https://openai.com/index/research-acceleration-jagged-frontier/), [Anthropic](https://www.anthropic.com/research/ai-changing-ai-research) and many others have been exploring this. OpenAI says experiments per researcher are 2.83 times the number last year and Anthropic says AI is leading research loops now -- though with human supervision.

I wanted to better understand RSI and how we can build frameworks to evaluate it. So, I decided to look at the question: when an editor agent gives us a higher score, how can we determine if it got better at giving us future improvements? I used Qwen4-35B-A3B and GPT-6.2 Astra for these editing agent tasks.

Going back to Waiting for Gödel, the scores are from the Kimi K3.1 Pro panel on Polyglot (a multi-language coding benchmark), on one of the two 75.0 scores. On the other one, both editors gave us 72.9 as an average score. I wanted to better understand how often selecting the winner of a comparison gives you a worse score.

From all the 45 comparisons from that figure, the self-improved editor agent got a better score than the original editor 27 times. When compared with the original score, 16 of the wins were higher, three tied, and eight were lower.

![On the lowest-scoring targets, nine of ten editor wins beat no edit. On the highest, three of eleven did.](figures/fig1_godel_leave_alone.png)

One key point was that the original score mattered a lot. I ranked the three original scores and saw that on the lowest scores, nine out of 10 editor wins also win over just doing nothing. On the highest scores, only three out of 11 did using plot order to break ties in the two tied scenarios. Reversing that gives three out of 10.

However, these are quite noisy. Three tries for each editor is not nearly enough to draw conclusions from. It’s also especially hard to improve upon already strong scores. One key thing is the self-improved editors also tended to use fewer tokens.

## When the metric disagrees with the output

I used the two models Astra and Qwen to answer questions and write editing instructions for the model that is answering. After seeing feedback from round one, each model rewrites its own instructions, and both the original and revised editors get three tries from the same starting model. I tested this on [SlopBench](https://github.com/Dan-Cleary/slopbench/blob/276f97d2ce31a11203ad5138272114e147979f89/scripts/scoring.ts), a writing benchmark that flags stock phrases, bullet lists, and repeated em dashes, so fewer flags should mean cleaner writing.

The revised editor model got flags down from five to three for Astra. There were zero flags from the editor in round one. The original answers had two. For Qwen, the revision pushed flags up from 17 to 42. There were 21 flags for the editor in round one, and 44 for the original answers.

I then did some cross-checking by having each model judge the other model’s answers blindly. I mitigated position bias by switching answer order and marked conflicting orders as ties.

| Writer (blind judge) | Original preferred | Revised preferred | Ties | Missing |
|---|---:|---:|---:|---:|
| [Astra (judged by Qwen)](data/writing_astra.json) | 32 | 1 | 19 | 1 |
| [Qwen (judged by Astra)](data/writing_qwen.json) | 12 | 34 | 7 | 0 |

I found that the count of flags and the judge’s verdict did not match for both models. I decided to only keep non-formatting flags and then got zero and zero for Astra and 17 and 16 for Qwen. Astra also got shorter answers down to 36 from 125 words. After looking more into that, the shorter replies tripped fewer formatting rules while dropping useful content. One thing to note is that each model only had one run here, and an LLM judge is not a human reader.

## Noisy validation and random baselines

I also wanted to try tasks that were not writing.

![Glass cutting separates the raw random-prompt winner from what validation actually kept; FinScope compares self-revision against fixed-parent and random choice.](figures/fig2_frontier_self_revision.png)

I tested an [industrial glass cutting benchmark](https://roadef.org/challenge/2018/en/instances.php) (ROADEF / Saint-Gobain), where a solver packs cuts onto glass sheets to maximize material utilization. Astra’s first edit to a relatively weaker starting point got glass utilization to 84.62% from 36.02% on Set B and 84.10% from 25.55% on Set X.

I compared Astra’s revised editing instructions with its original ones and got no significant difference. For Qwen, the revised instructions failed the checker and got 0.00% raw on both sets, so validation rolled it back to the starter.

The best raw Astra program came from a random prompt. The 5-order validation split rejected it, scoring 78.03% against 79.03% for the first edit, so the random arm deployed at 84.62% and 84.10%. If we report the raw winner without checking what was kept or not, the loop gets credit for edits that are rejected.

I also tested whether editors trained on prior office-task histories transferred to [FinScope valuation in RSI-Exam](https://arxiv.org/abs/2612.12838), a financial forecasting benchmark that predicts company valuations (lower median error is better).

Leaving the forecaster alone gave us 20.72% and the revised editors gave us 21.02% for Astra and 19.78% for Qwen. Both had higher error (worse) than the parent revision and random choice, though the confidence intervals crossed zero.

I don’t think self-revision was useful here.

## How an eight-point lead flipped across 12 languages

I built a small 12-weight ranker for translation retrieval. It picks parallel sentence pairs that teach a fresh student to match foreign sentences against roughly a thousand English candidates. I wanted to see if letting an updated teacher choose an earlier batch helped more than interrupting the chain and falling back to the starting spelling rule. After seeing a sign flip on my first set of languages, I froze a follow-up test across 12 unseen languages on two multilingual translation benchmarks, Tatoeba and FLORES-200.

Inside each run, I kept the positive sentence pairs identical and only changed how the eight wrong answers (negatives) were picked during training. One arm used hard rivals picked with spelling plus the starting dictionary. The other arm used random rivals.

![Swapping hard dictionary-biased negatives for random negatives flips the updated teacher's gain from positive to negative in all 12 languages on both tests.](figures/fig3_bitext_reversal.png)

| Setup | Tatoeba | FLORES-200 |
|---|---:|---:|
| Hard negatives (updated vs. interrupted) | 22.77% vs. 14.93% (+7.84) | 49.27% vs. 41.52% (+7.74) |
| Random negatives (updated vs. interrupted) | 24.41% vs. 25.35% (-0.94) | 50.46% vs. 51.85% (-1.39) |
| Hard negatives, 1 dict weight zeroed (gap) | +0.32 | +0.43 |
| Earlier teacher rule (baseline) | 25.21% | 51.38% |
| Pooling all three batches (baseline) | 29.02% | 58.61% |

With hard negatives, updating the teacher looked like a clear win. Switching only the negatives to random flipped the sign in all 12 languages on both tests (24 out of 24 reversals). The updated model improved with random rivals too, but the interrupted model jumped much more.

The starting dictionary caused the flip. Since it helped pick the hard negatives, strong dictionary agreement kept showing up among the wrong answers the ranker had to reject. Both models learned to penalize it, flipping the fitted dictionary weight from strongly positive under random negatives to negative under hard negatives.

The interrupted model penalized it harder, which made the updated model look better by comparison. Zeroing that single weight after training nearly erased the gap. Doing that only neutralized the penalty rather than fixing generalization, though it isolated where the difference came from. Simple baselines also beat the updated hard-negative model. Hard negatives are useful in general; here they created a fake teaching gain.

## Better labels and broader coverage

Even when a later teacher trains a better fresh student, it might not be better at picking which examples to teach. I ran two small experiments to separate those effects.

![Left: adding just one random slot per block eliminates most excess compression cost. Right: on longest-run strings, label quality drives the fresh-student cross while the separate refreshed model drops sharply under shift.](figures/fig4_compression_and_labels.png)

The first task was finding the leftmost longest run of a repeated digit in a string (like `122233344` giving three 2s), adapted from a sequence-reasoning benchmark by [Shin et al.](https://arxiv.org/html/2611.00452v1) I trained a 10,320-parameter character model on lengths 6 to 10 and tested on longer strings up to length 83. Shin et al.'s exact test split is not public, so I cannot compare directly to their reported 97.6%.

To see why late teachers beat early teachers on fresh students (128 updates each), I crossed who picked the examples against who supplied the labels:

| Selection | Labels | Fresh-student accuracy | Change vs. early/early |
|---|---|---:|---:|
| Early | Early | 89.73% | baseline |
| Early | Late | 93.42% | +3.69 pp |
| Late | Early | 86.54% | -3.19 pp (95% CI -4.17 to -2.20) |
| Late | Late | 93.74% | +4.01 pp (+0.32 pp vs. early/late; CI -1.03 to +1.67) |

Almost the entire gain came from cleaner labels. Switching selection alone hurt, and adding late selection on top of late labels had a confidence interval crossing zero. As Figure 4 (right) shows, a separate refreshed model that hit 98.34% on uniform strings still dropped below 50% on stickier repeated digits and tie or near-miss strings like `1122` and `11122`.

The second test was lossless compression on standard file-compression benchmarks: 24 files from the Canterbury and Calgary corpora. A 46-weight learner adjusted 12 probability estimates per 4 KiB block using selection rules from Gemini 4 Neon and Qwen4-35B-A3B. Scores are ideal bits per byte, so lower is better.

| Policy / training data | Ideal bits/byte |
|---|---:|
| Random repairs directly (no training) | 3.0898 |
| Simple heuristic directly | 2.6765 |
| Fresh student trained on random outcomes | 2.6757 |
| Fresh student trained on Gemini / Qwen chains | 2.6798 / 2.6836 |
| Full-pool reference | 2.6752 |

Random repairs compress poorly on their own. Yet training a fresh student on the verified outcomes of those random repairs beat all seven repair-selection policies, including both teaching chains. The gaps are tiny and standard `xz` still beats all of them on disk. Figure 4 (left) explains why the random student won: the original rules barely explored (visiting fewer than 85 states on average), and adding a single random slot out of 12 removed most of the extra bit cost by broadening state coverage.

## Verified self-training on tree mazes, and where it broke

The clearest positive result came from a synthetic path-finding benchmark on 30-node trees from [Lee et al. (ICML 2025)](https://proceedings.mlr.press/v267/lee25d.html). On a tree there is only one simple path between two nodes, so a cheap checker can verify every proposed route for a valid start, a valid end, real edges, and no repeated nodes.

I trained three 2,066-parameter recurrent graph networks on 1 to 9 hop paths, then let them self-train on their own verified paths up to 27 hops along a fixed human schedule. I tested them on 89,088 public queries, including 6,144 at 28 and 29 hops beyond anything in training.

| Training setup | Correct / 89,088 | Accuracy |
|---|---:|---:|
| Short paths only (1 to 9 hops) | 36,902 | 41.42% |
| Frozen teacher | 53,218 | 59.74% |
| Refreshed teacher | 89,085 | 99.9966% |
| 3-model ensemble (6,198 active params) | 89,088 | 100.00% |

Under the same candidate tries and optimizer steps, refreshed teachers produced valid training paths almost every time (99.62%) compared to frozen teachers (16.88%). I am not calling this a leaderboard win over Lee et al.'s 14M-parameter Transformer (95.72% average). My networks got an explicit graph parser and a fixed human hop schedule, evaluation was local rather than on an organizer leaderboard, and plain BFS solves trees trivially. Still, it shows verified bootstrapping working once the model can supply valid longer paths to itself.

Then I checked what happens when graphs have loops.

![Left: the frozen maze ensemble solves 384/384 graphs when all loops are even, but drops sharply when an odd loop appears, all the way to 0/384 on six-edge graphs. Right: a human-designed bipartite double cover recovers 512/512 with frozen weights.](figures/fig5_maze_parity_cliff.png)

I added six edges to fresh trees, keeping the same tree, endpoints, and first five edges, and picked the sixth edge so either every loop stayed even or an odd loop appeared. The frozen ensemble dropped from 384/384 to 0/384, with every failure bouncing back and forth between two nodes. It was not universal: with one off-route odd loop it still solved some graphs (Figure 5, left). In an eight-network follow-up trained from the same short-path data, five networks failed on almost every odd-loop graph while three solved nearly all of them.

Making a light and dark copy of every node so every edge flips color turns every loop into an even loop. This bipartite double cover recovered 512/512 shortest paths across three new graph sets with the weights frozen, while both the unchanged graphs and a random two-copy control stayed near zero (Figure 5, right).

I also tested bounded symbolic search in a small cycle-measuring and edge-editing language to see if it could find a fix on its own. It rediscovered edge subdivision (splitting each edge in two) and tied uniform random search on the main odd-loop cases (384/384 each). Because subdividing every edge doubles route length, accuracy on longer odd-loop paths dropped to 11.98% (vs. 17.97% for uniform search). Once odd loops broke what the weights could represent, more self-training on those same weights could not fix it.

## Five checks before shipping a self-improvement loop

Before trusting a claim that an AI system learned to improve itself or another model, I would check five things:

1. Does it beat leaving the system alone? Keep the untouched baseline in the comparison, and report gains and regressions separately.
2. Would you ship what validation selects? Pick edits on validation, evaluate on held-out data, and count rejected tries instead of reporting raw test winners.
3. What caused the improvement? Separate better teaching from better labels, broader exploration, negative-sampling artifacts, or metric shortcuts.
4. Does it hold up under fresh seeds and distribution shift? Test new targets, fresh random seeds, and inputs that break shortcuts. In [*R³*](https://arxiv.org/html/2612.35479v2), a study on self-improving repair agents, a 56.8% relative gain on selection runs shrank to 8.3% with fresh sampling seeds.
5. Can the next generation repeat the gain? Test whether the updated system improves a fresh target better than the original editor, direct training, or an editor rebuilt from the same logs. [*RSI-Kernel*](https://arxiv.org/html/2612.33075v1#S3.SS4), a GPU kernel-optimization study, reports one case where inheriting a learned policy helped under matched feedback.

Next, I want to run this same setup with a coding agent learning from real bug reports. Give a second agent the same reports and compute budget, see which one can teach a fresh solver to fix unfamiliar bugs in held-out repos, and then let each train its successor.
