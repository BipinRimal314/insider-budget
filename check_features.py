"""Self-check for results/<dataset>/features.parquet; run after features.py."""
import argparse, glob, hashlib, re, duckdb
from common import DATASETS

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dataset", default="r4.2", choices=DATASETS)
    a = ap.parse_args(); cfg = DATASETS[a.dataset]; out = f"results/{a.dataset}"
    c = duckdb.connect()
    c.execute("SET memory_limit='8GB'; SET threads=8")
    c.execute(f"CREATE VIEW f AS SELECT * FROM '{out}/features.parquet'")
    one = lambda s: c.execute(s).fetchone()[0]
    assert open(f"{out}/features.sha256").read().split()[0] == hashlib.sha256(open(f"{out}/features.parquet", "rb").read()).hexdigest()

    # insiders by a different route than features.py: the user named in each answer FILE name, not the lines inside
    named = {re.search(r"-([A-Z]{3}\d{4})\.csv$", p).group(1) for p in glob.glob(cfg["answers"])}
    labelled = {r[0] for r in c.execute("SELECT DISTINCT user FROM f WHERE label = 1").fetchall()}
    print("insiders named by answer files:", len(named), "| labelled in parquet:", len(labelled))
    assert named == labelled and len(named) == cfg["insiders"]
    n_test = one(f"SELECT count(*) FROM (SELECT user FROM f WHERE label = 1 GROUP BY user HAVING min(day) >= DATE '{cfg['first_test']}-01')")
    print(f"insiders whose first label=1 day is on or after {cfg['first_test']}:", n_test); assert n_test == cfg["test_insiders"]

    # answers: (source, id, date, user, ...) -> distinct (user, day) and event ids
    c.execute("""CREATE TABLE ans AS SELECT split_part(l,',',1) src, split_part(l,',',2) id, split_part(l,',',4) usr,
      CAST(strptime(split_part(l,',',3), '%m/%d/%Y %H:%M:%S') AS DATE) AS dy, filename fn
      FROM read_csv('""" + cfg["answers"] + """', header=false, columns={'l':'VARCHAR'}, delim='\\x1f', quote='', filename=true)""")
    print("answer lines for a non-insider user (excluded, malformed):", one("SELECT count(*) FROM ans WHERE usr <> regexp_extract(fn, '-([A-Z]{3}\\d{4})\\.csv$', 1)"))
    c.execute("DELETE FROM ans WHERE usr <> regexp_extract(fn, '-([A-Z]{3}\\d{4})\\.csv$', 1)")
    n_ans = one("SELECT count(*) FROM ans")
    # event-id match: every answer id must exist in its source file with the same user and date
    ids = " UNION ALL ".join(f"SELECT id, user, CAST(strptime(date,'%m/%d/%Y %H:%M:%S') AS DATE) AS dy FROM read_csv('{cfg['raw']}{s}.csv', header=true, all_varchar=true)"
                             for s in ("logon", "device", "file", "email", "http"))
    bad = one(f"SELECT count(*) FROM ans a LEFT JOIN ({ids}) s ON s.id = a.id WHERE s.id IS NULL OR s.user <> a.usr OR s.dy <> a.dy")
    print("answer events:", n_ans, "| not matched by id to source (user, date):", bad); assert bad == 0

    pos, pairs = one("SELECT sum(label) FROM f"), one("SELECT count(*) FROM (SELECT DISTINCT usr, dy FROM ans)")
    print("label=1 user-days:", pos, "| distinct (user, day) in answers:", pairs); assert pos == pairs
    assert one("SELECT count(*) - count(DISTINCT (user, day)) FROM f") == 0
    cols = [r[0] for r in c.execute("DESCRIBE f").fetchall() if r[0] not in ("user", "day", "label", "scenario")]
    assert one("SELECT count(*) FROM f WHERE " + " OR ".join(f"{k} < 0" for k in cols)) == 0
    # conservation: totals equal raw source row counts
    r = cfg["raw"]
    for col, sql in [("logons", f"SELECT count(*) FROM '{r}logon.csv' WHERE activity='Logon'"),
                     ("usb_connects", f"SELECT count(*) FROM '{r}device.csv' WHERE activity='Connect'"),
                     ("emails_sent", f"SELECT count(*) FROM read_csv('{r}email.csv', header=true, all_varchar=true) WHERE {cfg['email_send']}"),
                     ("http_requests", f"SELECT count(*) FROM read_csv('{r}http.csv', header=true, all_varchar=true)")]:
        got, want = one(f"SELECT sum({col}) FROM f"), one(sql); print(f"sum({col}) = {got} vs source {want}"); assert got == want
    # file feature: each matched file id counts once (overlapping USB intervals), so total <= same-day-after-Connect ids <= file.csv rows
    got = one("SELECT sum(file_events_removable) FROM f")
    want = one(f"SELECT count(DISTINCT fl.id) FROM read_csv('{r}file.csv', header=true, all_varchar=true) fl JOIN read_csv('{r}device.csv', header=true, all_varchar=true) d "
               "ON fl.user = d.user AND fl.pc = d.pc AND d.activity = 'Connect' AND strptime(fl.date, '%m/%d/%Y %H:%M:%S') >= strptime(d.date, '%m/%d/%Y %H:%M:%S') "
               "AND CAST(strptime(fl.date, '%m/%d/%Y %H:%M:%S') AS DATE) = CAST(strptime(d.date, '%m/%d/%Y %H:%M:%S') AS DATE)")
    nfile = one(f"SELECT count(*) FROM read_csv('{r}file.csv', header=true, all_varchar=true)")
    print(f"sum(file_events_removable) = {got} | same-day-after-a-Connect upper bound {want} | file.csv rows {nfile}"); assert got <= want <= nfile
    print("rows:", one("SELECT count(*) FROM f"), "| users:", one("SELECT count(DISTINCT user) FROM f"),
          "| days:", c.execute("SELECT min(day), max(day) FROM f").fetchone())
    print("scenario | insiders | positive days"); print(c.execute("SELECT scenario, count(DISTINCT user), sum(label) FROM f WHERE scenario > 0 GROUP BY 1 ORDER BY 1").fetchall())
    print("OK")

if __name__ == "__main__":
    main()
