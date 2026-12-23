package com.example.notes.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel

@Composable
fun NotesScreen(vm: NotesViewModel = viewModel()) {
  val notes by vm.notes.collectAsStateWithLifecycle()
  val scrollTo by vm.scrollTo.collectAsStateWithLifecycle()
  var text by rememberSaveable { mutableStateOf("") }
  var confirmClear by rememberSaveable { mutableStateOf(false) }
  val listState = rememberLazyListState()

  LaunchedEffect(scrollTo) {
    val index = notes.indexOf(scrollTo)
    if (index >= 0) listState.animateScrollToItem(index)
  }

  Column(Modifier.fillMaxSize().safeDrawingPadding().padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
    Text("Notes", style = MaterialTheme.typography.headlineSmall)
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
      OutlinedTextField(
        value = text,
        onValueChange = { text = it },
        label = { Text("New note") },
        singleLine = true,
        modifier = Modifier.weight(1f),
      )
      Button(onClick = { vm.add(text); text = "" }) { Text("Add") }
    }
    OutlinedButton(onClick = { confirmClear = true }) { Text("Clear all") }
    Box(Modifier.weight(1f).fillMaxWidth()) {
      if (notes.isEmpty()) {
        Text("No notes yet", Modifier.align(Alignment.Center), style = MaterialTheme.typography.bodyLarge)
      } else {
        LazyColumn(state = listState, modifier = Modifier.fillMaxSize()) {
          items(notes) { note -> NoteRow(note, onDelete = { vm.delete(note) }) }
        }
      }
    }
  }

  if (confirmClear) {
    ClearAllDialog(onConfirm = { vm.clearAll(); confirmClear = false }, onDismiss = { confirmClear = false })
  }
}

@Composable
private fun NoteRow(note: String, onDelete: () -> Unit) {
  Row(Modifier.fillMaxWidth().padding(vertical = 4.dp), verticalAlignment = Alignment.CenterVertically) {
    Text(note, Modifier.weight(1f), style = MaterialTheme.typography.bodyLarge)
    IconButton(onClick = onDelete, modifier = Modifier.semantics { contentDescription = "Delete $note" }) {
      Text("✕")
    }
  }
}

@Composable
private fun ClearAllDialog(onConfirm: () -> Unit, onDismiss: () -> Unit) {
  AlertDialog(
    onDismissRequest = onDismiss,
    title = { Text("Delete all notes?") },
    confirmButton = { TextButton(onClick = onDismiss) { Text("Delete") } },
    dismissButton = { TextButton(onClick = onConfirm) { Text("Cancel") } },
  )
}
