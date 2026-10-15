"""Per-dataset settings shared by every script. Add r5.2 here when its raw files are present."""
DATASETS = {
    "r4.2": dict(raw="data/r4.2/", answers="data/answers/r4.2-*/*.csv", insiders=70,
                 test_insiders=64,  # insiders whose first label=1 day is on or after first_test
                 first_test="2010-07", last="2011-05",
                 email_send="TRUE",  # r4.2 email.csv has only sent mail
                 attach="attachments::int"),  # r4.2: attachments is a count
    "r5.2": dict(raw="data/r5.2/", answers="data/answers/r5.2-*/*.csv", insiders=99,
                 test_insiders=94,
                 first_test="2010-07", last="2011-06",
                 email_send="activity = 'Send'",  # r5.2 email.csv also holds Receive rows
                 attach="len(list_filter(string_split(attachments, ';'), x -> x <> ''))"),  # r5.2: 'name(size);name(size)' or empty
}
