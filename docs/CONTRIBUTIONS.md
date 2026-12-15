# Contribution boundaries

## Individual portfolio author

Juhee Lee authored the C-part exact solver, input generation, experiment runner,
CSV processing and plotting workflow. She ran the final normal/peak comparison,
organized its data, researched industry examples, prepared the C slides and
narration, and edited the presentation video. This repository documents those
contributions in a new individual article.

The archived measurements evaluate several people's implementations. Ownership
of a measurement workflow is distinct from authorship of every algorithm it runs.

## Included team implementations

| Original responsibility | Contributor | Included files |
|---|---|---|
| Shared simulator and interface example (Part A) | Taehyung Kim | `simulator.py`, `algorithms/round_robin.py` |
| Comparison algorithms (Part B) | Jungbin Oh | `nearest_car.py`, `ewt_greedy.py`, `local_search.py` |
| Shared simulator and baseline tests (Part B) | Jungbin Oh | `tests/_path.py`, `tests/test_simulator.py`, `tests/test_algorithms.py` |

These eight files are included locally so readers can inspect the simulator,
all four methods used in the final experiment, and their shared tests without
downloading code separately. Round-robin is an interface example only and is not
part of the final comparison. The original bytes and comments are preserved.
The revision and SHA-256 hashes are recorded in
[`team_sources.lock.json`](../team_sources.lock.json).

This repository's new README and analysis are an individual portfolio. Including
the team code provides the executable project context; it does not transfer
authorship of the A/B implementations or tests to Juhee Lee. The 27 shared tests
and Juhee Lee's 15 C tests are reported separately.

## Origin and adaptation of my implementation

My C code was previously integrated into the team project. The source snapshot
is commit `7052fb870de95167a48bb82f133fd7bf768ffcef` of
[the original project](https://github.com/dlwngml123/elevator-dispatching/tree/7052fb870de95167a48bb82f133fd7bf768ffcef).
The exact source hashes are recorded in
[`implementation_provenance.json`](implementation_provenance.json).

For the individual repository I translated C comments and messages into English
and retained path setup for direct script execution. Plot colors match my presentation.
The exhaustive enumeration, scoring
order, random generation and timer boundaries were retained. New verification
and source-provenance tools support this repository's separate structure.

## Data and figures

`data/final_30seeds/` preserves my experiment records and generated inputs from
November 4. `source_environment.json` and `source_verification.json` are original
integrated-project records, not claims that I personally implemented all 42
tests. The 27 shared tests are now included with their own attribution.
`analysis/verification.json` records this portfolio's separate audit.
The figures in `assets/` are regenerated from that archived CSV. No final
benchmark is silently re-timed or replaced.

## Presentation

The [full Team B2 presentation](https://drive.google.com/file/d/1FZQ17DdrKsi7C2iudUy4asHsP3iuTDEB/view?usp=drive_link)
is linked for project context. It includes my teammates' narration and is not
submitted as a video authored entirely by me.

The individual compilation contains my six narrated sections only, in their original order:
slides 7, 11, 12, 13, 16 and 17. The shared slide template is retained as the
context of that earlier presentation. The compilation is not the full team video.
