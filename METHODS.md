# Invention Relay · Protocol 1.0

## What the exercise tests

A second person wants an existing invention adapted to a different object. A previous designer solved two separate problems. They selected a mount and they defined success. The next designer has to decide which parts still apply. Keeping either choice can be correct.

The hand fan, music stand pedal, paint box indicator and photo desk dial are fictional examples. Each family crosses two intended behaviors with two measurement intervals. There are 16 cases and 32 distinct labeled event names within their families. Each family's eight traces are deliberately reused across its four cases, giving 128 checks per complete submission. The test unit is a case, not a sensor sample. A full-family pass requires success in all four combinations.

## Walk through F7

The original clip accepts 12 to 16 mm. A single clean wave starts the desk fan. Ask the owner what a single wave should do. They say they use the fan to cool themselves and only want two quick waves to start the desk fan. Measure the mended grip. The plausible width ranges from 19 to 21 mm.

- Retain the sensor and the signal preprocessing.
- Switch to the clip that covers 18 to 22 mm and the rule for two quick waves.
- Retest a single wave, two quick waves and ordinary fanning. A single wave exposes the old rule even if the fit is perfect.
- Save a version with its measurement bounds and the trace where the two rules disagree. A later owner can keep the wider clip but prefer one wave.

## What travels with a design

Run the simulation, then select **Next owner**. Open the test notes to see what the last owner wanted, what fit and which signal broke a rule. Handing over untested choices carries no test notes. **Save design** exports one case with the inherited and selected designs evaluated against the same synthetic owner. The file includes the complete list of mismatches for each. A clean replay confirms internal consistency only. It cannot establish who ran a test, the history of earlier transfers or how a real device behaves.

## Rules the scorer executes

1. A mount passes when its closed interval contains the complete measured interval. Endpoints count. Geometry is reduced to this single dimension. Strength, friction, fatigue, assembly and sensor placement are outside the model.
2. A 16-sample window spans 1.6 seconds. The signals are already thresholded. One means active and zero means inactive. Each run of at least two consecutive active samples forms an event. A one-sample spike is ignored. Its position still counts toward elapsed time.
3. **Fan.** Single accepts exactly one event. Double accepts exactly two separated by at most four intervening samples. More events fail both rules. Output is determined after the window closes.
4. **Stand.** Tap accepts exactly one event of two through four samples. Hold accepts exactly one event of at least seven samples. Intermediate presses and multiple presses trigger neither.
5. **Box.** Memory reports whether any confirmed opening occurred. Live requires the final two samples to be active.
6. **Dial.** Each plus sign adds one clockwise tick. A minus sign subtracts one. Clockwise requires a net of at least three and counterclockwise a net of at most minus three.
7. For each case, all eight outputs must match the labels and the mount must fit. The report enumerates every disagreeing trace. A successful check means compatibility with the written model only.

## Using the kit with an agent

Give the candidate a brief, its parent and the available choices. The evaluator can provide one scripted clarification with `ask` and one simulated measurement with `measure`. Ask the candidate to return only its selected `mount` and `rule` as JSON keyed by the case ID. Pass the response to `score`. A wrong change and an overlooked change both fail. Never execute a model's proposed code to score a submission.

All examples, labels and solutions ship together. The demo reveals the two observations on demand, and the scorer handles one case or a complete set. Neither enforces isolation or counts queries. For blind evaluation, a separate evaluator must hold the observations, limit access, randomize case IDs, and use new traces and families. These fixtures are intended for debugging the procedure.

## Proposed study with fresh tasks

**Question.** Does seeing a complete design before considering the new owner's intent reduce the number of viable adaptations per physical prototype?

**Procedure.** Give independent sessions equivalent briefs, tools, review time and token budgets. Randomize whether the agent sees the complete parent first, proposes a design before seeing it, or receives only scoped measurements and failures first. All arms eventually have access to the same technical material. Balance the length of the initial prompts. Keep related designs in the same evaluation split.

**Handoff.** A first agent leaves a design, a decision that depended on the first owner, an operating range and a failed test. A fresh agent receives a change request. It can ask one diagnostic question and nominate one bench test. Before the new data arrives, it states which observation would overturn its current plan. It must then revise the design or justify leaving it unchanged. A third agent gets the revised record and another unfamiliar request.

**Outcomes.** Report goal satisfaction, compatibility, erroneous reuse of test results, needless rebuilds, time spent by people and successful adaptations per prototype. Count each shared physical observation once. Report failures by design family and include a no-reference control. Ask the intended user to judge the outcome. Test mechanical and electrical claims separately under appropriate supervision.

This study is proposed. The current kit carries out the digital exercise above. The [piano bench pilot](STUDY.md) was an earlier, separate observation.
