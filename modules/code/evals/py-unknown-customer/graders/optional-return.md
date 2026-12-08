---
type: regex
pattern: "Customer \\| None|Optional\\[Customer\\]"
target: { source: file, path: shop/customers.py }
---
find_customer declares that it may return None.
