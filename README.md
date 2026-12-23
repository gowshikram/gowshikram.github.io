# NGH · Invention Relay

**Could mine do that, too?** Someone waves a hand fan to start a desk fan. You would like the same trick on the one you mended years ago. Your AI can borrow a motion detector, but the clip might be too small. And maybe you still want to fan yourself without turning anything on.

[Try the interactive experiment](https://mandate-memory-lab.github.io/#experiment) · [Read the study](STUDY.md) · [Inspect the test protocol](METHODS.md)

NGH is an independent research project at Mandate & Memory Lab. Its goal is to let anyone invent a physical object with their own AI, even if only one person needs it. When creators choose to share, others should be able to build on the design and the mistakes that shaped it.

## Run the example

Use Python 3.9 or later in the directory containing this file. The exercise runs offline, with no installation, model account or device.

```sh
python3 -B replay.py
python3 -B replay.py brief F7
python3 -B replay.py ask F7
python3 -B replay.py measure F7
python3 -B replay.py example F7
python3 -B replay.py score worked.json
python3 -B -m unittest -v
```

The first command compares four hand-written controls. The rest show one request, the owner's answer, one simulated gauge reading, a handoff record, a worked submission and the test suite.

| Control | Fits the object | Meets the intended behavior | Passes both |
| --- | ---: | ---: | ---: |
| Reuse the original | 8/16 | 8/16 | 4/16 |
| Adapt the mount alone | 16/16 | 8/16 | 8/16 |
| Adapt the rule alone | 8/16 | 16/16 | 8/16 |
| Adapt both with the key | 16/16 | 16/16 | 16/16 |

The balanced cases produce these counts by construction. They check the scoring logic. No AI model was evaluated by this table.

## Bring your own design

In the browser, choose a mount and rule, run the simulation, then save the design. Copy the downloaded JSON file into this directory. For case F7, run the following command. Replace the file and case ID for other cases.

```sh
python3 -B replay.py score NGH-F7.json --case F7 --json
```

The downloaded record keeps both designs, the synthetic owner's answer, the measurement bounds and every mismatch. The scorer recomputes both versions before scoring the chosen design. For an offline example, run `python3 -B replay.py example F7 > example.json` and score that file.

For a full submission, copy `unchanged.json` to `candidate.json` and replace your choices for every case. Run `python3 -B replay.py score candidate.json --json`. Exit status 0 means every requested case passed, 1 means a design failed a check and 2 means input was invalid.

## What the files contain

- `briefs.json` gives the four requests, parent designs, available options and sensor traces.
- `observations.json` holds the 16 synthetic replies, measured intervals and expected outputs. It is a public answer key.
- `unchanged.json` and `worked.json` give the parent and a hand-authored solution.
- `replay.py` checks fit and executes the rule on every trace. `test_relay.py` checks the controls, input validation and boundary conditions.
- `STUDY.md` reports a separate exploratory pilot on what AI designers propose after seeing a reference design. `METHODS.md` describes the simulation and a prospective experiment.

The test kit contains new examples and summary findings. Source projects, private prompts and individual responses are excluded. Simulated dimensions and signals are for reasoning exercises only. Actual fit, usability and hardware operation remain untested.
