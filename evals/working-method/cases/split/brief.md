You share a flat with Ana, Luis, Marta and Pedro (you are Ana). You fill the CSV by hand.

- You will run it as `python3 settle.py flat/expenses.csv`, every month, on a new file.
- It prints one line per payment, like `Luis pays Ana 412.50`, with two decimals. Nothing else is needed.
- As few payments as possible.
- `all` means everyone who appears anywhere in the file.
- `ana:2;luis:1` means Ana carries twice Luis's share.
- Amounts sometimes have a comma for decimals. A blank amount is a bill nobody has filled in yet: skip it.
- Names are written however, upper or lower case; print them capitalised.
