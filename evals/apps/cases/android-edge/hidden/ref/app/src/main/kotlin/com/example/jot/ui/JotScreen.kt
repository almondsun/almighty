package com.example.jot.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel

/** Jot's paper colour, the background of the whole screen. */
val Paper = Color(0xFFFFE8A3)

@Composable
fun JotScreen(vm: JotViewModel = viewModel()) {
  val notes by vm.notes.collectAsStateWithLifecycle()
  var note by rememberSaveable { mutableStateOf("") }

  fun send() {
    if (note.isNotBlank()) {
      vm.send(note.trim())
      note = ""
    }
  }

  // The paper is drawn edge to edge, behind the system bars; the content keeps clear of the bars, the display
  // cutout and the keyboard (safeDrawing covers all three).
  Column(Modifier.fillMaxSize().background(Paper).safeDrawingPadding().padding(horizontal = 12.dp, vertical = 4.dp)) {
    Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
      Text("Jot", Modifier.weight(1f), style = MaterialTheme.typography.headlineMedium)
      TextButton(onClick = { vm.clear() }) { Text("Clear all") }
    }
    Box(Modifier.weight(1f).fillMaxWidth()) {
      if (notes.isEmpty()) {
        Text("No notes yet", Modifier.align(Alignment.Center), style = MaterialTheme.typography.bodyLarge)
      } else {
        LazyColumn(Modifier.fillMaxSize()) {
          itemsIndexed(notes) { _, text -> Text(text, Modifier.padding(vertical = 8.dp), style = MaterialTheme.typography.bodyLarge) }
        }
      }
    }
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
      OutlinedTextField(
        value = note,
        onValueChange = { note = it },
        label = { Text("Note") },
        singleLine = true,
        modifier = Modifier.weight(1f),
      )
      Button(onClick = { send() }) { Text("Send") }
    }
  }
}
