# What motor power can identify

## Boundary and counterexample

Use a lumped pump and motor boundary with a common pressure rise across parallel branches. At steady speed let electrical input satisfy

$$
P_e=\Delta p(Q_d+Q_b+Q_\ell)+P_{loss}+\dot E_{stored}.
$$

Use Pa and m³/s for watts. Bar times L/min divided by 0.6 also gives watts. Here delivery, bypass and equivalent leakage share the same idealized head. Loss excludes the represented branch powers. For unequal heads use a sum of individual pressure-flow products. Include inertia and compressibility in storage. A recirculating flow represented as hydraulic transfer cannot simultaneously be counted as the same dissipative loss.

At fixed head, storage, leakage and losses, the perturbation

$$
(Q_d,Q_b)\mapsto(Q_d+\epsilon,Q_b-\epsilon)
$$

preserves input exactly for feasible positive branch flows. The branch-flow measurement Jacobian of electrical power is $[\Delta p,\Delta p]$, with null direction $(1,-1)$. Appending measured delivery gives determinant $-\Delta p$, restoring two-flow rank under the stated conditions. Another pressure reading alone need not restore this rank. Unknown leakage, variable speed or losses reintroduce ambiguity. Adding a flow measurement distinguishes this pair of states but cannot by itself prove bypass or diagnose pump wear.

For the measured phase means use $|P_B-P_A|/P_A < 0.00373$ and $Q_B-Q_A>1.04$ L/min. This is an empirical tolerance. It is neither a metrological equivalence test nor evidence of identical dissipation. Compare each cycle first, then summarize. Differences of medians need not equal medians of differences. PS1 minus PS2 is an archived channel contrast. A schematic and verified pump taps are required before treating it as pump head.

## Instrumentation return by decision

| Frozen issue | Minimum useful addition to the stated measurement set | Decision enabled and remaining failure mode |
|---|---|---|
| Around 2,834 W, two delivery states | From power alone add synchronized downstream delivery flow. PS2 also separates these two archived plateaus. | Distinguish delivery. To attribute redistribution add a calibrated bypass meter, actual pump differential pressure, speed and a total-flow consistency check. Internal leakage can still confound the balance. |
| 19.1 s flow minimum and 0 to 1,027 false alarms at the 19 to 20 s cutoff | From averaged signals retain native flow plus timestamps tied to valve command or position. Record pressure at 100 Hz or faster. | Phase-tag switching instead of pooling transition and dwell. Original 10 Hz flow locates a 0.1 s cell only. Validate sensor delay before interpreting lag. |
| 224 of 228 missed cases were blocked detections | First log pre-gate decision, reason, abstention and final disposition. Add independent valve-position feedback to distinguish commanded switching. | Count suppressed positives separately. Confirm leakage with separately metered case drain or validated total-minus-branch flow at matched head and RPM. State flags alone cannot establish leakage. |
| 3% cooler block and common 49 s release | Record actual controller mode, commands, valve position, speed and temperature on the sensor clock. Repeat cooler conditions in randomized order. | Separate intended phase from actuator response and chronology. Logging alone cannot create missing counterfactual operating blocks. |

## Field QA and decision boundary

Check units, sign, phase-clock synchronization, dropouts, saturation and total-flow closure against combined calibrated uncertainty. Instrumentation is useful only if uncertainty is below the target contrast. Treat failed checks as indeterminate. Preserve unmodified samples and alarm disposition. Report occupied-state detection and confirmed component fault diagnosis separately. This benchmark has neither a plant intervention policy nor enough independent evidence for one.
