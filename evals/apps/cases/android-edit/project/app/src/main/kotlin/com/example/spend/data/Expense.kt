package com.example.spend.data

/** One expense: what it was for, and its amount in cents. */
data class Expense(val description: String, val cents: Long)

/** `1234` → `12.34`. */
fun formatCents(cents: Long): String = "%d.%02d".format(cents / 100, cents % 100)

/** An amount as typed (`12`, `12.5`, `12.50`) in cents, or null when it is not an amount above 0. */
fun parseAmount(text: String): Long? {
  val match = Regex("""(\d{1,7})(?:\.(\d{1,2}))?""").matchEntire(text.trim()) ?: return null
  val whole = match.groupValues[1].toLong()
  val fraction = match.groupValues[2].padEnd(2, '0').ifEmpty { "00" }.toLong()
  val cents = whole * 100 + fraction
  return if (cents > 0) cents else null
}
