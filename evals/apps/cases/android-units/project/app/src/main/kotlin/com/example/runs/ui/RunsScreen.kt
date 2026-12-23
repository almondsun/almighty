package com.example.runs.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import java.util.Locale

fun formatKm(km: Double): String = String.format(Locale.US, "%.1f km", km)

@Composable
fun RunsScreen(vm: RunsViewModel = viewModel()) {
  val runs by vm.runs.collectAsStateWithLifecycle()
  var input by rememberSaveable { mutableStateOf("") }
  var error by rememberSaveable { mutableStateOf(false) }

  Column(Modifier.fillMaxSize().safeDrawingPadding().padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
    Text("Runs", style = MaterialTheme.typography.headlineSmall)
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
      OutlinedTextField(
        value = input,
        onValueChange = { input = it },
        label = { Text("Distance (km)") },
        singleLine = true,
        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal),
        modifier = Modifier.weight(1f),
      )
      Button(onClick = {
        error = !vm.add(input.trim().toDoubleOrNull())
        if (!error) input = ""
      }) { Text("Add run") }
    }
    if (error) Text("Enter a distance", color = MaterialTheme.colorScheme.error)
    Text("Total: ${formatKm(runs.sum())}", style = MaterialTheme.typography.titleMedium)
    LazyColumn(Modifier.fillMaxWidth().weight(1f)) {
      itemsIndexed(runs) { i, km -> Text("Run ${i + 1}: ${formatKm(km)}", Modifier.padding(vertical = 6.dp)) }
    }
  }
}
