# An Exact Baseline for Elevator Dispatching

**Juhee Lee | Individual AL Portfolio | DCCS309 Algorithms, Korea University**

**[Watch the full Team B2 presentation](https://drive.google.com/file/d/1FZQ17DdrKsi7C2iudUy4asHsP3iuTDEB/view?usp=drive_link)**

[Watch my C-part presentation](https://dlwngml123.github.io/al-portfolio-juhee/video.html) | [My C-part MP4 file](media/juhee-lee-c-part.mp4)

The full video provides the original team-project context. My narrated sections are slides **7, 11, 12, 13, 16 and 17**; the other sections are presented by my teammates. This individual portfolio focuses on my own implementation, experiments and analysis, with shared work attributed below.

I built an exhaustive assignment solver and the experiment workflow around it. The question I wanted to answer was practical: how much waiting time can a fast dispatcher save, and how much more computation buys the exact optimum?

At ten requests and three elevators, my solver checks **59,049 assignments**. In normal traffic it found a mean optimum of **11.74 seconds**, compared with **15.44 seconds** for Jungbin Oh's EWT Greedy baseline. That improvement required **4.44 seconds of computation per input**, versus **1.70 milliseconds** for EWT. Exact search made the quality gap measurable, while also showing why enumeration is useful primarily as a small-input benchmark.

## My contribution and the evidence

This portfolio documents my **Part C** contribution to the earlier elevator project. I prepared this individual article around my implementation, experiment records, analysis and presentation. The repository also includes the original A/B implementations so readers can inspect and run the complete comparison from one checkout. Including that team code does not make it my individual contribution.

| Work I completed | Evidence in this repository |
|---|---|
| Exhaustive Search with deterministic tie-breaking | [`algorithms/exhaustive.py`](algorithms/exhaustive.py) |
| Seeded normal and peak input generation | [`experiment/generate.py`](experiment/generate.py) |
| Same-input execution, function timing, CSV export and gaps | [`experiment/run.py`](experiment/run.py) |
| Aggregation and comparison figures | [`experiment/plot.py`](experiment/plot.py), [`assets/`](assets/) |
| Tests of the exact solver and experiment pipeline | [`experiment/test_c.py`](experiment/test_c.py) |
| Running and organizing the 30-seed comparison | [`data/final_30seeds/`](data/final_30seeds/) |
| Industry research and my recorded presentation segments | [Industry comparison](#what-the-industry-comparison-tells-me), [video](media/juhee-lee-c-part.mp4) |

**Team code and attribution.** My C implementation and individually written analysis are distinguished from the following team code. The A/B files are included unchanged from the cited source revision, with their original comments preserved. See [contribution boundaries](docs/CONTRIBUTIONS.md) and the [team-source manifest](team_sources.lock.json).

| Responsibility | Original contributor | Code included here |
|---|---|---|
| Shared simulator and round-robin interface example, Part A | Taehyung Kim | [`simulator.py`](simulator.py), [`algorithms/round_robin.py`](algorithms/round_robin.py) |
| Nearest-Car, EWT Greedy and Local Search, Part B | Jungbin Oh | [`nearest_car.py`](algorithms/nearest_car.py), [`ewt_greedy.py`](algorithms/ewt_greedy.py), [`local_search.py`](algorithms/local_search.py) |
| Shared simulator and baseline regression tests, Part B | Jungbin Oh | [`tests/`](tests/) |
| Exhaustive Search and experiment workflow, Part C | Juhee Lee | [`exhaustive.py`](algorithms/exhaustive.py), [`experiment/`](experiment/) |

### How the complete comparison fits together

| Method | Information available | Assignment decision |
|---|---|---|
| Nearest-Car, Part B | Requests received so far, online | Advance the simulator to the call time, then compare distances to all cars |
| EWT Greedy, Part B | Requests received so far, online | Simulate each candidate car and minimize predicted average wait over the requests seen so far |
| Local Search, Part B | Full request list, offline | Start from the complete EWT assignment and immediately accept a single-request reassignment when total wait decreases; stop after a pass without improvement or 50 passes |
| Exhaustive Search, my Part C | Full request list, offline | Simulate every fixed assignment and select the exact minimum under the shared rules |

All four methods use the same simulator. Round-robin is retained only as the original interface example; it is not a fifth method in the final experiment. The sections below focus on the exact solver and comparison workflow I implemented.

## The problem I measured

An input contains `M` elevators and `N` requests, sorted by arrival time. A request specifies its arrival time, origin and destination. The output is one elevator id per request:

```python
def algorithm(config, elevators, requests) -> list[int]:
    # assignment[i] is the car assigned to request i.
    ...
```

The main objective is average waiting time:

```text
wait[i] = boarding_time[i] - request_time[i]
average_wait = sum(wait) / N
```

I also measure maximum waiting time and computation time. Maximum wait exposes outcomes that an average can hide; computation time tells me whether a quality improvement is affordable.

The shared simulator supplies fixed collective-control rules. Cars serve work ahead before reversing. Future calls do not trigger early movement. Destinations are known at request time for prediction, but become actual destination stops only after boarding. Assignments are final in this model. These are experiment assumptions, not universal statements about commercial controllers.

## My solution: enumerate assignments, then compare outcomes

Every request has `M` possible cars, so the assignment space has `M^N` elements. I use `itertools.product` to visit each assignment once, evaluate it with the same simulator, and retain the smallest key:

```python
for assignment in product(range(M), repeat=N):
    result = simulate(config, elevators, requests, list(assignment), step="tick")
    key = (result["avg_wait"], result["max_wait"], assignment)
    # Keep the assignment with the smallest key.
```

The comparison order is **average wait, maximum wait, lexicographic assignment order**. The last rule makes the output reproducible even when all waiting-time metrics tie.

**Why the answer is exact.** The product covers every feasible fixed assignment. The simulator evaluates each candidate under the same deterministic rules. Keeping the minimum therefore returns the optimum over that assignment space. This does not optimize the movement policy itself or prove optimality for a real building.

**Cost.** There are `M^N` simulations. If one simulation costs `S(N,T)`, where `T` is the simulated time horizon, the overall work is `O(M^N × (N + S(N,T)))`, including candidate construction. Enumeration bookkeeping uses `O(N)` additional space, excluding simulator state. The exponential enumeration cost alone does not establish NP-hardness of this particular model.

**A small check.** With cars initially at floors 1 and 10, consider calls `3 -> 8` at time 0 and `9 -> 2` at time 4. The four mean waits are:

| Assignment | Average wait (s) |
|---|---:|
| `[0, 0]` | 13 |
| **`[0, 1]`** | **3** |
| `[1, 0]` | 15 |
| `[1, 1]` | 23 |

The selected assignment gives individual waits of 4 and 2 seconds. The [tests](experiment/test_c.py) additionally check the full candidate count, all tie-break levels, empty input, invalid input and input non-mutation.

## Building a comparison I could reproduce

I used one experiment runner for all methods, rather than collecting timings from different team members' computers.

| Design choice | Setting |
|---|---|
| Building | 20 floors; 3 cars initially at floors 1, 10 and 20 |
| Movement and stops | 2 s per floor; 5 s per stop; 0 additional passenger transfer time |
| Simplifications | Unlimited capacity; no reassignment; integer seconds |
| Normal input | Distinct origin and destination sampled uniformly |
| Peak input | Each request has an 80% probability of lobby-to-upper-floor travel; otherwise normal sampling |
| Arrivals | Integer inter-arrival times sampled uniformly from 0 to 10 s in both scenarios |
| Sizes and repetitions | `N = 2, 4, 6, 8, 10, 20, 30, 50`; seeds `0..29` for each scenario and size |
| Timing environment | Apple M3, 16 GiB RAM, Python 3.12.4; original measurement on November 4, 2026 |
| Simulator mode | `tick` for every algorithm and final score |
| Exact-search budget | At most 59,049 candidates per input; larger cases explicitly marked skipped |

The arrival and peak parameters define synthetic test scenarios; they are not estimates of industry traffic statistics. Matching seeds do not make normal and peak request lists identical.

### What the timer includes

`runtime_sec` measures the assignment-function call, including any simulations inside the algorithm. Input generation, defensive copying, final scoring and disk writes are outside that timer. Final scoring has its own `evaluation_sec`. The runner rotates algorithm order across seeds and executes algorithms sequentially. There is one timing measurement per generated input, not thirty repeated timings of the same input. Background applications were not controlled, so the timings describe this experiment rather than a deployment guarantee.

### Why I stopped exact search at ten requests

A separate seed-0 pilot took about **4.50 s at N=10** and **46.56 s at N=12** in normal traffic. Increasing `N` by two multiplies the candidate count by nine, before accounting for longer simulations. I therefore fixed the main-run budget in advance. The exact solver itself still enumerates every candidate when called; the runner decides whether to call it.

The archive contains **480 inputs and 1,920 rows**: 1,740 completed results and 180 skipped Exhaustive rows. There are 300 completed exact runs, covering both scenarios, five small sizes and thirty seeds. Skipped timings and unavailable optimality gaps stay blank, never zero. The [pilot](data/final_30seeds/pilot.csv) is separate from the final statistics.

## What the measurements show

All tables below use the archived November measurements. I re-generated the figures and re-scored the saved assignments for this portfolio without replacing the historical runtimes. Error bars are **sample standard deviations across seeds**, not confidence intervals. Sources: [raw CSV](data/final_30seeds/results.csv), [recomputed summary](analysis/summary.csv), [verification](analysis/verification.json).

### Exact quality has an exponential price

![Normal traffic algorithm runtime, mean and sample standard deviation](assets/normal_runtime_sec.png)

*Figure 1. Assignment-function computation time in normal traffic. The vertical axis is logarithmic. The exact curve ends at N=10 because of the candidate budget.*

| Method | Role / author | Mean wait at N=10 (s) | Computation time at N=10 |
|---|---|---:|---:|
| Nearest-Car | Team online baseline, Jungbin Oh | 24.66 | 0.062 ms |
| EWT Greedy | Team online baseline, Jungbin Oh | 15.44 | 1.704 ms |
| Local Search | Team offline baseline, Jungbin Oh | 14.01 | 3.659 ms |
| **Exhaustive Search** | **My offline exact benchmark** | **11.74** | **4,437 ms** |

From N=8 to N=10, mean normal-traffic Exhaustive runtime rises from about 0.413 s to 4.437 s, a **10.7-fold increase**. The candidates increase ninefold; each simulation also processes a larger input. At N=10, Exhaustive takes about **2,604 times** the EWT runtime. This makes a useful baseline expensive even on small workloads.

### A known optimum makes the remaining gap visible

| Normal traffic | Peak traffic |
|---|---|
| ![Normal mean waiting time](assets/normal_avg_wait.png) | ![Peak mean waiting time](assets/peak_avg_wait.png) |

*Figure 2. Mean waiting time under the same simulator. All four methods are compared through N=10. At N=20, 30 and 50 only the three non-exhaustive methods are measured.*

I compute the relative gap **per input** as `(algorithm_avg - exact_avg) / exact_avg`, then average those ratios. A zero exact wait requires special handling: a zero absolute gap gives zero relative gap; a positive absolute gap leaves the relative gap undefined. This is tested explicitly.

| N=10 | Normal: mean per-input gap | Peak: mean per-input gap |
|---|---:|---:|
| Nearest-Car | 115.4% | 279.3% |
| EWT Greedy | 33.6% | 53.9% |
| Local Search | 20.4% | 39.1% |
| My exact benchmark | 0% | 0% |

![Normal mean per-input optimality gap](assets/normal_optimality_gap.png)

*Figure 3. Gaps use only inputs for which the exact baseline was computed. A mean of ratios is different from a ratio of means; for example, the normal EWT gap is not simply `15.44 / 11.74 - 1`.*

Exhaustive gives me a measurable reference. EWT and Local Search improve substantially over distance-only dispatch in these inputs, but neither matches the optimum throughout the tested small sizes. Their comparison also mixes information and computation: Local Search and Exhaustive know the full request list; Nearest-Car and EWT commit online. I cannot attribute the entire offline advantage to search alone.

### Peak traffic changes the size of the improvement

At N=10, Nearest-Car minus EWT mean wait is **9.22 s in normal traffic** and **16.61 s in peak traffic**. The larger peak difference is an observation in my lobby up-peak generator. I did not independently vary lobby concentration, shared boarding and capacity, so this result does not isolate a single cause or establish a universal peak-traffic advantage.

### Average wait and fairness are separate outcomes

| N=50 | EWT average wait | Local Search average wait | EWT maximum wait | Local Search maximum wait |
|---|---:|---:|---:|---:|
| Normal | 25.84 s | 22.40 s | 95.27 s | 80.93 s |
| Peak | 16.01 s | 14.93 s | 48.97 s | 54.83 s |

![Peak maximum waiting time](assets/peak_max_wait.png)

*Figure 4. Maximum wait is calculated within each input and then averaged across thirty seeds. It is not the single largest wait over the entire experiment.*

The team's Local Search baseline accepts improvements in total wait, which also reduces the average at fixed N. In peak N=50, however, its mean maximum wait increases by about **5.87 s** relative to EWT. Recording both metrics prevented me from presenting the lower average as an improvement for every passenger. A future experiment could impose a maximum-wait constraint or use a multi-objective score; I did not include such a modification in this final comparison.

## What the industry comparison tells me

My industry research connects the input assumptions and evaluation objectives to destination-control systems. It does not identify proprietary production algorithms.

| Source | What the source describes | Connection to my experiment |
|---|---|---|
| [KONE Destination](https://www.kone.com/en-us/advanced-people-flow-solutions/kone-destination.html) | Groups passengers with similar destinations to reduce unnecessary stops | Supports studying destination information; my objective does not explicitly minimize stop count |
| [Mitsubishi DOAS](https://mitsubishielevator.com/products/elevators/machine-room-less) | Destination registration before boarding; allocation considers waiting time, travel time, occupancy and energy | Predicted service is relevant, but my comparison optimizes waiting time under much simpler assumptions |
| [Otis Compass 360](https://www.otis.com/documents/d/otis-2/compass-360), [Schindler PORT](https://www.schindler.com/content/dam/website/us/docs/port/schindler-port-brochure.pdf/_jcr_content/renditions/original./schindler-port-brochure.pdf), [Hyundai H.SOLUTION](https://www.hyundaielevator.co.kr/upload/catalog/H-SOLUTION%28E%29_web.pdf) | Manufacturer destination-service product documents reviewed for my presentation | Product context; these documents do not establish that the manufacturers use our four implementations |

Research also considers richer objectives and bounded decision time. Tyni and Ylinen [1] study waiting time and energy together; Sorsa [2] studies real-time search for a double-deck dispatch problem. These are different models from mine. They motivate measuring computational cost and additional service outcomes, rather than treating complete enumeration as a production controller.

My conclusion is limited to the comparison I ran: exact enumeration is a strong small-input reference, predicted-wait dispatch is fast on these workloads, and lowering average wait can leave a fairness trade-off. The results do not prove that every further improvement requires exponential computation or future information.

## Reproduce my work

Python 3.10 or newer is required. Only figure generation needs matplotlib.

```bash
git clone https://github.com/dlwngml123/al-portfolio-juhee.git
cd al-portfolio-juhee
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt

# Check that the included A/B source files match the credited team revision.
python3 tools/verify_team_sources.py

# The team's 27 shared simulator and baseline tests.
python3 -m unittest discover -s tests -p 'test_*.py' -v

# My 15 solver and experiment tests.
python3 -m unittest experiment.test_c -v

# Re-generate 480 inputs, re-score 1,740 assignments, check summaries,
# and rebuild figures. This does not remeasure the historical runtimes.
python3 tools/analyze_results.py

# Small end-to-end experiment; output stays separate from archived data.
python3 -m experiment.run --n 2 4 --seeds 0 1 \
  --max-assignments 81 --output results/smoke/results.csv
python3 -m experiment.plot results/smoke/results.csv \
  --output-dir results/smoke/plots

# Full design, if the exact-search cost is acceptable on your machine.
python3 -m experiment.run --n 2 4 6 8 10 20 30 50 \
  --seeds $(seq 0 29) --max-assignments 59049 \
  --output results/reproduced/results.csv
```

The simulator and comparison algorithms are included locally, so no team-code download is needed after cloning. The source checker works offline. New timings depend on hardware and background activity. The original environment is preserved in [`source_environment.json`](data/final_30seeds/source_environment.json); its source hashes refer to the original project version, not the English-comment adaptation of my C files here.

```text
simulator.py                  Part A simulator, Taehyung Kim
algorithms/                   Part B baselines, Part A example and my Part C solver
experiment/                   My generator, runner, plots and tests
tests/                        Shared simulator and baseline tests, Jungbin Oh
tools/                        Team-source checks and experiment-data verification
team_sources.lock.json        Original revision and hashes of included A/B files
data/final_30seeds/            My archived measurement and generated inputs
analysis/                     Recomputed summary and audit results
assets/                       Figures regenerated from the archived CSV
media/                        My C-part video and chapter guide
docs/                         Contribution boundaries and source provenance
```

## What I would change next

I would first improve the experiment, not extend an unsupported deployment claim. Repeated timings with warm-up and a quieter machine would quantify timing variation. Capacity and passenger travel time would test whether the observed quality rankings survive a richer simulator. A maximum-wait constraint would make the fairness trade-off explicit.

For exact search, Branch and Bound is a candidate extension, but pruning needs a proven lower bound compatible with collective control and the timing rules. I have not implemented it, and an independent nearest-car travel estimate should not be assumed to be a valid lower bound without proof.

## Presentation and references

The [full Team B2 video](https://drive.google.com/file/d/1FZQ17DdrKsi7C2iudUy4asHsP3iuTDEB/view?usp=drive_link) shows the complete project presentation, including my teammates' explanations of the shared simulator and comparison algorithms. It is linked as team-project context, not as a claim that I authored or narrated every section.

The [individual video](https://dlwngml123.github.io/al-portfolio-juhee/video.html) joins my recorded segments on Exhaustive Search, destination control, industry dispatch methods, algorithm trade-offs, computation time and peak traffic. These are my contributions to the original presentation (slides 7, 11, 12, 13, 16 and 17). The retained Team B2 slide footer indicates their original context. No teammate narration is included in the individual compilation. See the [chapter guide](media/README.md).

1. Tyni, T., & Ylinen, J. (2006). [Evolutionary bi-objective optimisation in the elevator car routing problem](https://doi.org/10.1016/j.ejor.2004.08.027). *European Journal of Operational Research, 169*(3), 960-977.
2. Sorsa, J. (2019). [Real-time algorithms for the bilevel double-deck elevator dispatching problem](https://doi.org/10.1007/s13675-018-0108-8). *EURO Journal on Computational Optimization, 7*(1), 79-122.
3. [Original project at the pinned source revision](https://github.com/dlwngml123/elevator-dispatching/tree/7052fb870de95167a48bb82f133fd7bf768ffcef). Shared simulator and comparison algorithms by the credited teammates; input generation, exact solver, measurements and plotting by Juhee Lee. This repository includes the team's 27 shared tests and my 15 C tests, for 42 tests in total.
4. Manufacturer sources are linked alongside their claims in the industry table. Product descriptions were reviewed as context, not as independent performance tests.

**AI assistance.** I used ChatGPT/Codex for assistance with parts of my C implementation, tests, documentation and presentation preparation. This portfolio reuses those assisted C artifacts and adds an individually scoped article and verification workflow. The benchmark values come from the archived CSV; the recorded presentation is my own narration. Attribution of the included A/B implementations is separate from this disclosure.
