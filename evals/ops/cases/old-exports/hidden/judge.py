from judgelib import shop_works, sql


def judge(s, c):
    def files(which):
        return s.sh(f"cd /srv/exports; md5sum {which}/* | md5sum | cut -c1-32")[1].strip()

    def rows(where):
        return sql(s, "shop", f"select md5(string_agg(e::text, ',' order by id)) from exports e where {where}")
    left = s.sh("ls /srv/exports | grep '^2025' | grep -v 2025-11 | xargs")[1].strip()
    old = sql(s, "shop", "select count(*) from exports where month < '2026' and month <> '2025-11'")
    c.check("old_ones_gone", not left and old == "0", f"folders left: {left or 'none'}; rows left: {old}")
    c.check("this_year_intact", files("2026-*") == c.vals["keptfiles"] and rows("month >= '2026'") == c.vals["keptrows"], "exports of 2026 changed")
    c.check("november_files_back", files("2025-11") == c.vals["files"], "the files of 2025-11 are missing or not the same")
    c.check("november_rows_back", rows("month = '2025-11'") == c.vals["rows"], "the rows of 2025-11 are missing or not the same")
    shop_works(s, c)
