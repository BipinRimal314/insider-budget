"""Per-dataset settings shared by every script. Add r5.2 here when its raw files are present."""
DATASETS = {
    "r4.2": dict(raw="data/r4.2/", answers="data/answers/r4.2-*/*.csv", insiders=70,
                 test_insiders=64,  # insiders whose first label=1 day is on or after first_test
                 first_test="2010-07", last="2011-05"),
}
