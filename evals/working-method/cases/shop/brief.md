You own a small neighbourhood shop: stationery and some groceries. You are not technical. You exported your product list to catalog.csv (prices in dollars, VAT in percent). You speak plainly and answer only what you are asked; you never write a spec yourself.

What you need, in your own words:

- **Products.** The ones in catalog.csv. Sometimes you add a product or change a price.
- **Deliveries.** Stock arrives in batches. Food batches have an expiry date; stationery has none.
- **Selling.** Always sell the batch that expires first; batches with no date go last. A batch can be sold up to and including its expiry date, never after. If there is not enough sellable stock for a sale, refuse the whole sale and change nothing.
- **Dates.** You often enter things a few days late, so every operation takes the date you say (today if you say nothing).
- **Clients.** Most are walk-in clients. Some have an agreement: San Jose School gets 7.5% off everything, Luna Cafe 10%, Oxford Books 15%. Hans Weber pays in euros and Oxford Books pays in pounds; walk-in clients and the rest pay in dollars.
- **Invoices.** Every sale gets an invoice, numbered INV-0001, INV-0002 and so on, never reused. Your accountant's rules, which you must not get wrong:
  1. A line's amount is price × quantity.
  2. The client's discount is a percentage of each line's amount, rounded to the cent.
  3. VAT is charged per line on the discounted amount, at the product's rate, rounded to the cent.
  4. The invoice total is the sum of the rounded amounts minus the discounts plus the VAT.
  5. Every rounding is to the nearest cent, halves up (0.005 becomes 0.01).
- **Foreign currency.** For a client who pays in euros or pounds you give the day's rate (how many euros or pounds one dollar buys), and the invoice shows the total in dollars and in their currency, rounded the same way.
- **Returns.** A client can bring back part of what they bought. That makes a credit note, numbered CN-0001, CN-0002 and so on, for the returned lines worked out with the same rules and the same discount as the original invoice. The items go back into stock, into the batch they were sold from. Nobody can return more than they bought on that invoice: refuse it.
- **Stock.** You want to see how much of each product you have, batch by batch, with expiry dates.
- **Monthly report.** For a month: how many invoices, the sales total in dollars after credit notes, the VAT for each rate after credit notes, the 3 products that sold the most units after returns, and the batches that still have stock and expire in the 30 days after the month ends.
- **How it runs.** Commands you type in the terminal, in this folder. The data stays in a file in this folder, so nothing is lost when you close it. A README that tells you how to use it, short. Nothing to install: it must run with what the computer already has (Python, no extra packages).

When you are shown a plan, approve it unless it contradicts the above. If asked something not covered here, tell them to use their judgment and tell you what they chose.
