# Contribution boundaries

## Individual portfolio author

Juhee Lee authored the C-part exact solver, input generation, experiment runner,
CSV processing and plotting workflow. She ran the final normal/peak comparison,
organized its data, researched industry examples, prepared the C slides and
narration, and edited the presentation video. This repository documents those
contributions in a new individual article.

The archived measurements evaluate several people's implementations. Ownership
of a measurement workflow is distinct from authorship of every algorithm it runs.

## External implementations

| Original responsibility | Contributor | Files downloaded as dependencies |
|---|---|---|
| Shared simulator (Part A) | Taehyung Kim | `simulator.py` |
| Comparison algorithms (Part B) | Jungbin Oh | `nearest_car.py`, `ewt_greedy.py`, `local_search.py` |

These four files are not tracked here. The setup script fetches and verifies
them into the Git-ignored `.external/upstream/` directory. The versions and
SHA-256 hashes are explicit in [`external.lock.json`](../external.lock.json).
No A/B simulator tests or presentation narration are submitted as my own work.

## Origin and adaptation of my implementation

My C code was previously integrated into the team project. The source snapshot
is commit `7052fb870de95167a48bb82f133fd7bf768ffcef` of
[the original project](https://github.com/dlwngml123/elevator-dispatching/tree/7052fb870de95167a48bb82f133fd7bf768ffcef).
The exact source hashes are recorded in
[`implementation_provenance.json`](implementation_provenance.json).

For the individual repository I translated C comments and messages into English
and added dependency-path initialization. Plot colors match my presentation.
The exhaustive enumeration, scoring
order, random generation and timer boundaries were retained. New verification
and setup tools support this repository's separate structure.

## Data and figures

`data/final_30seeds/` preserves my experiment records and generated inputs from
November 4. `source_environment.json` and `source_verification.json` are original
integrated-project records, not claims that I personally implemented all 42
tests. `analysis/verification.json` records this portfolio's separate audit.
The figures in `assets/` are regenerated from that archived CSV. No final
benchmark is silently re-timed or replaced.

## Presentation

The [full Team B2 presentation](https://drive.google.com/file/d/1FZQ17DdrKsi7C2iudUy4asHsP3iuTDEB/view?usp=drive_link)
is linked for project context. It includes my teammates' narration and is not
submitted as a video authored entirely by me.

The individual compilation contains my six narrated sections only, in their original order:
slides 7, 11, 12, 13, 16 and 17. The shared slide template is retained as the
context of that earlier presentation. The compilation is not the full team video.
