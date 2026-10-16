"""CERT user-day features + labels -> results/<dataset>/features.parquet (+ .sha256). CPU only, DuckDB streams http.csv."""
import argparse, hashlib, os, duckdb
from common import DATASETS

AH = "(isodow(ts) >= 6 OR hour(ts) < 8 OR hour(ts) >= 18)"  # after hours: weekend, <08:00, >=18:00
T = "strptime(date, '%m/%d/%Y %H:%M:%S')"
FEATS = ["logons", "logons_after_hours", "distinct_pcs", "usb_connects", "usb_connects_after_hours", "file_events_removable",
         "emails_sent", "email_external_recipients", "email_attachments", "http_requests", "http_distinct_domains", "http_new_domains"]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dataset", default="r4.2", choices=DATASETS)
    a = ap.parse_args(); cfg = DATASETS[a.dataset]; D = cfg["raw"]
    out = f"results/{a.dataset}"; os.makedirs(out, exist_ok=True)
    c = duckdb.connect()
    c.execute("SET memory_limit='8GB'; SET threads=8; SET temp_directory='/tmp/duck_spill'")
    def src(name, cols="*"):
        return f"SELECT {cols}, {T} AS ts, CAST({T} AS DATE) AS day FROM read_csv('{D}{name}.csv', header=true, all_varchar=true)"

    # http streamed once: per (user, day, domain) counts; everything http derives from this small table
    c.execute(f"""CREATE TABLE h AS SELECT user, day, regexp_extract(url, '://([^/]+)', 1) dom, count(*) n
      FROM ({src('http', 'user, url')}) GROUP BY ALL""")

    # file.csv has only a bare filename (no drive/path) in r4.2, so no removable-media indicator exists.
    # Rule used: a file event counts when its user has a USB device connected on that pc at that time
    # (Connect until the next Disconnect on that pc, capped at the end of the connect day; an event in two overlapping intervals counts once).
    c.execute(f"""CREATE TABLE usb AS SELECT user, pc, ts s,
      least(CASE WHEN lead(activity) OVER w = 'Disconnect' THEN lead(ts) OVER w ELSE date_trunc('day', ts) + INTERVAL 1 DAY END,
            date_trunc('day', ts) + INTERVAL 1 DAY) e
      FROM ({src('device')}) WINDOW w AS (PARTITION BY user, pc ORDER BY ts, id) QUALIFY activity = 'Connect'""")

    c.execute(f"""
    CREATE TABLE agg AS
    WITH lg AS (SELECT user, day, count(*) logons, sum({AH}::int) logons_after_hours, count(DISTINCT pc) distinct_pcs
                FROM ({src('logon','user, pc, activity')}) WHERE activity = 'Logon' GROUP BY 1, 2),
    dv AS (SELECT user, day, count(*) usb_connects, sum({AH}::int) usb_connects_after_hours
           FROM ({src('device','user, activity')}) WHERE activity = 'Connect' GROUP BY 1, 2),
    fl AS (SELECT f.user, f.day, count(DISTINCT f.id) file_events_removable
           FROM ({src('file','id, user, pc')}) f JOIN usb u ON f.user = u.user AND f.pc = u.pc AND f.ts >= u.s AND f.ts < u.e
           GROUP BY 1, 2),
    em AS (SELECT user, day, count(*) emails_sent, sum({cfg['attach']}) email_attachments,
             sum(len(list_filter(string_split(concat_ws(';', "to", cc, bcc), ';'), x -> x <> '' AND NOT lower(x) LIKE '%@dtaa.com'))) email_external_recipients
           FROM ({src('email')}) WHERE {cfg['email_send']} GROUP BY 1, 2),
    first AS (SELECT user, dom, min(day) fd FROM h GROUP BY 1, 2),
    ht AS (SELECT h.user, h.day, sum(n) http_requests, count(*) http_distinct_domains, sum((h.day = first.fd)::int) http_new_domains
           FROM h JOIN first USING (user, dom) GROUP BY 1, 2)
    SELECT * FROM lg FULL JOIN dv USING (user, day) FULL JOIN fl USING (user, day) FULL JOIN em USING (user, day) FULL JOIN ht USING (user, day)""")

    # Labels: answer files give (user, date) per malicious event; matched by (user, date-of-event). check_features.py verifies ids against the sources.
    c.execute("""CREATE TABLE lab AS
     SELECT split_part(l, ',', 4) AS user, CAST(strptime(split_part(l, ',', 3), '%m/%d/%Y %H:%M:%S') AS DATE) AS day,
            CAST(regexp_extract(filename, '-(\\d)-[A-Z]{3}\\d{4}\\.csv$', 1) AS INT) scenario
     FROM read_csv('""" + cfg["answers"] + """', header=false, columns={'l':'VARCHAR'}, delim='\\x1f', quote='', filename=true)
     -- scenario-3 files hold 'src,otheruser,<row>' lines for a second user (not an insider); only the file's own insider is labelled
     WHERE split_part(l, ',', 4) = regexp_extract(filename, '-([A-Z]{3}\\d{4})\\.csv$', 1) GROUP BY ALL""")

    c.execute("SET threads=1")  # single writer thread so the parquet bytes (and sha256) are reproducible
    # Range: each user's first to last day with any event (logon/device/file/email/http); zeros fill the gaps.
    cols = ", ".join(f"coalesce(a.{f},0)::BIGINT {f}" for f in FEATS)
    c.execute(f"""COPY (
     SELECT g.user, g.day::DATE AS day, {cols}, (lab.user IS NOT NULL)::INT AS label, coalesce(sc.scenario, 0) AS scenario
     FROM (SELECT user, unnest(generate_series(min(day), max(day), INTERVAL 1 DAY)) AS day FROM agg GROUP BY user) g
     LEFT JOIN agg a ON a.user = g.user AND a.day = g.day::DATE
     LEFT JOIN lab ON lab.user = g.user AND lab.day = g.day::DATE
     LEFT JOIN (SELECT DISTINCT user, scenario FROM lab) sc ON sc.user = g.user
     ORDER BY g.user, g.day) TO '{out}/features.parquet' (FORMAT parquet)""")
    open(f"{out}/features.sha256", "w").write(hashlib.sha256(open(f"{out}/features.parquet", "rb").read()).hexdigest() + "  features.parquet\n")

if __name__ == "__main__":
    main()
