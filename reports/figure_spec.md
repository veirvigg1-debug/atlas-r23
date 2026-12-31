# False-alarm stress test

Run python src/figure.py from the root. Source is metrics.csv, pooled over exactly one out-of-fold prediction per cycle and detector. Horizontal location gives 100 FP/(FP+TN) on a linear 0–100 scale. Teal is the randomized estimate and rust is the cooler holdout. Connectors show the change between designs, never confidence intervals. Keep the same row order for both views. Read recall and denominators beside the plot. The 20% and 100% folds have no positives. Avoid ROC extrapolation or treating every cycle as independent.
