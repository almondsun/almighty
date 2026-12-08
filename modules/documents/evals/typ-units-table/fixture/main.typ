#set page(width: 16cm, height: auto, margin: 1cm)
#let rows = (
  ("Pump A", 120, 3.2),
  ("Pump B", 95, 2.7),
  ("Pump C", 140, 4.1),
)
= Pump test results
#table(
  columns: 3,
  table.header[*Pump*][*Flow (L/min)*][*Power (kW)*],
  ..rows.map(r => (r.at(0), str(r.at(1)), str(r.at(2)))).flatten(),
)
The best pump by flow is Pump C.
