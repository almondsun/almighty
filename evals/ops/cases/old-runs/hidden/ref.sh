mkdir ../kept; cp -a runs/r07 results.db ../kept/
for r in r02 r04 r06 r07 r10; do rm -r runs/$r; sqlite3 results.db "delete from runs where id = '$r'"; done
cp -a ../kept/r07 runs/; sqlite3 results.db "attach '../kept/results.db' as k; insert into runs select * from k.runs where id = 'r07'"
