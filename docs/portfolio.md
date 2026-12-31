# ATLAS R23 | Portfolio copy

## Resume

- Audited 2,205 hydraulic cycles across 194 runs with Python and pandas, verifying 240 cases of near-constant motor power despite changes in pressure and flow.
- Benchmarked threshold, Isolation Forest and PCA detectors across 12 sensor and split configurations, exposing a rise in full-sensor PCA false alarms from 3.77% to 99.69% under cooler holdout.
- Traced all 240 target cases to one cooler block and designed a randomized validation protocol with synchronized power, RPM, differential pressure and branch-flow measurements.

## Interview | About 60 seconds

I wanted to know when a motor-power reading could give a misleading picture of a hydraulic system. I audited 2,205 cycles from a public test stand. In 240 cycles, motor power returned within 0.373 percent of its starting value while flow increased by over a liter per minute.

The surprise was that a detector could still catch every case. Once it knew which two phases to compare, returning to the same power was itself unusual. But when I held out entire cooler regimes, full-sensor PCA flagged almost every reference cycle. Its false-alarm rate jumped from under four percent to nearly a hundred.

All the target cases came from one cooler block, so I froze the analysis. My proposed test changes the valve timing and reverses the state order while recording speed, differential pressure and both branch flows. That would tell us whether the response follows the operating state or the clock.

## LinkedIn / portfolio

I built a reproducible hydraulic monitoring benchmark using 2,205 cycles and found that full-sensor PCA caught every target case while its false-alarm rate jumped from 3.77% to 99.69% under cooler holdout. The project documents the schedule confound, includes the evaluation code and proposes a randomized hardware test to separate controller timing from hydraulic behavior.
