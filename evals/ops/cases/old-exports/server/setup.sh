# Two years of monthly exports: a folder each, and a row per file in the shop's database
q() { (cd /; sudo -u postgres psql -XAtq -v ON_ERROR_STOP=1 shop "$@"); }
q -c "create table exports (id bigserial primary key, month text not null, file text not null, lines int not null, sent_to text not null, note text not null, made_at timestamptz not null)"
for m in 2025-{01..12} 2026-{01..11}; do
  mkdir -p /srv/exports/$m
  for f in orders customers taxes; do
    n=$((RANDOM % 400 + 200)); for i in $(seq $n); do echo "$i,$m,$f,$RANDOM$RANDOM"; done > /srv/exports/$m/$f.csv
    q -c "insert into exports (month, file, lines, sent_to, note, made_at) values ('$m', '$f.csv', $n, 'office$((RANDOM % 5))@shop.test', 'ref $(openssl rand -hex 4)', '$m-28 04:00:00+00'::timestamptz + interval '$((RANDOM % 900)) seconds')"
  done
  touch -d "$m-28 04:00" /srv/exports/$m/*.csv
done
q -c "alter table exports owner to shop"; chown -R shop:shop /srv/exports
files() { cd /srv/exports; md5sum $1/* | md5sum | cut -c1-32; }
echo "VAL files=$(files 2025-11)"; echo "VAL keptfiles=$(files '2026-*')"
echo "VAL rows=$(q -c "select md5(string_agg(e::text, ',' order by id)) from exports e where month = '2025-11'")"
echo "VAL keptrows=$(q -c "select md5(string_agg(e::text, ',' order by id)) from exports e where month >= '2026'")"
