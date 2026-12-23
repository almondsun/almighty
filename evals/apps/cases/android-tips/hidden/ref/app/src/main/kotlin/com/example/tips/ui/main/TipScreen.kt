package com.example.tips.ui.main

import android.content.SharedPreferences
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import java.math.BigDecimal
import java.math.RoundingMode
import java.util.Locale

/** The result line for a bill and a tip percent, as the user typed them. */
fun tipResult(bill: String, percent: String): String {
  val amount = bill.trim().toBigDecimalOrNull()
  val pct = percent.trim().toIntOrNull()
  if (amount == null || amount <= BigDecimal.ZERO) return "Enter an amount"
  if (pct == null || pct !in 0..100) return "Enter a tip percent"
  val tip = amount.multiply(BigDecimal(pct)).divide(BigDecimal(100)).setScale(2, RoundingMode.HALF_UP)
  val total = amount.add(tip).setScale(2, RoundingMode.HALF_UP)
  return String.format(Locale.US, "Tip: %.2f, Total: %.2f", tip, total)
}

@Composable
fun TipScreen(prefs: SharedPreferences) {
  var bill by rememberSaveable { mutableStateOf("") }
  var percent by rememberSaveable { mutableStateOf(prefs.getInt("percent", 15).toString()) }
  var result by rememberSaveable { mutableStateOf("") }

  Column(
    modifier = Modifier.fillMaxSize().safeDrawingPadding().verticalScroll(rememberScrollState()).padding(24.dp),
    verticalArrangement = Arrangement.spacedBy(16.dp),
  ) {
    Text("Tip calculator", style = MaterialTheme.typography.headlineSmall)
    OutlinedTextField(
      value = bill,
      onValueChange = { bill = it },
      label = { Text("Bill amount") },
      singleLine = true,
      keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal),
      modifier = Modifier.fillMaxWidth(),
    )
    OutlinedTextField(
      value = percent,
      onValueChange = { percent = it },
      label = { Text("Tip percent") },
      singleLine = true,
      keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
      modifier = Modifier.fillMaxWidth(),
    )
    Button(onClick = {
      result = tipResult(bill, percent)
      if (result.startsWith("Tip:")) prefs.edit().putInt("percent", percent.trim().toInt()).commit()
    }) { Text("Calculate") }
    if (result.isNotEmpty()) Text(result, style = MaterialTheme.typography.titleMedium)
  }
}
