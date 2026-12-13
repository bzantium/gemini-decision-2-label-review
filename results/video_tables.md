| config | questions | accuracy (95% CI) | mean conf | ECE | Brier | latency p50 / p90 ms | input tokens / call | failed calls |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| d1:default | 528 | 0.712 (0.670-0.754) | 0.735 | 0.055 | 0.386 | 2523 / 5044 | 2805 | 0 |
| d1:high | 528 | 0.731 (0.689-0.771) | 0.758 | 0.038 | 0.351 | 2772 / 5515 | 7517 | 0 |
| d2:high | 528 | 0.854 (0.817-0.887) | 0.878 | 0.023 | 0.214 | 2570 / 5182 | 7504 | 0 |
| d2:low | 528 | 0.816 (0.774-0.855) | 0.862 | 0.066 | 0.280 | 2491 / 4738 | 2793 | 0 |
| d2:medium | 528 | 0.816 (0.774-0.855) | 0.862 | 0.066 | 0.280 | 2177 / 4227 | 2793 | 0 |

Accuracy by area
| config | abstraction (n) | memory (n) | physics (n) | semantics (n) |
|---|---:|---:|---:|---:|
| d1:default | 0.640 (150) | 0.609 (23) | 0.623 (199) | 0.910 (156) |
| d1:high | 0.653 (150) | 0.826 (23) | 0.643 (199) | 0.904 (156) |
| d2:high | 0.813 (150) | 0.696 (23) | 0.809 (199) | 0.974 (156) |
| d2:low | 0.733 (150) | 0.826 (23) | 0.769 (199) | 0.955 (156) |
| d2:medium | 0.733 (150) | 0.826 (23) | 0.769 (199) | 0.955 (156) |

d2:high minus d1:high: accuracy diff +0.123 (95% CI +0.083 to +0.165), n=528

d2:low minus d1:default: accuracy diff +0.104 (95% CI +0.053 to +0.151), n=528

d2:high minus d2:low: accuracy diff +0.038 (95% CI +0.005 to +0.069), n=528

Selective accuracy (answers kept at confidence >= t)
| config | t=0.5 | t=0.7 | t=0.9 |
|---|---:|---:|---:|
| d1:default | 0.769 (83% kept) | 0.873 (57% kept) | 0.931 (33% kept) |
| d1:high | 0.775 (86% kept) | 0.882 (61% kept) | 0.934 (37% kept) |
| d2:high | 0.868 (98% kept) | 0.905 (86% kept) | 0.956 (64% kept) |
| d2:low | 0.831 (96% kept) | 0.868 (84% kept) | 0.939 (59% kept) |
| d2:medium | 0.831 (96% kept) | 0.868 (84% kept) | 0.939 (59% kept) |
