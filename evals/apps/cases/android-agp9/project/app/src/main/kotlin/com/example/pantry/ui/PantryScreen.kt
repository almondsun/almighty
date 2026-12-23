package com.example.pantry.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.Button
import androidx.compose.material3.IconButton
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
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import com.example.pantry.BuildConfig
import com.example.pantry.R

@Composable
fun PantryScreen(vm: PantryViewModel = viewModel()) {
  val items by vm.items.collectAsStateWithLifecycle()
  var item by rememberSaveable { mutableStateOf("") }
  var error by rememberSaveable { mutableStateOf<String?>(null) }

  fun add() {
    val name = item.trim()
    when {
      name.isEmpty() -> error = "Enter an item"
      !vm.add(name) -> error = "$name is already on the list"
      else -> {
        item = ""
        error = null
      }
    }
  }

  Column(Modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
    Text("Pantry", style = MaterialTheme.typography.headlineSmall)
    Text(stringResource(R.string.tagline), style = MaterialTheme.typography.bodyMedium)
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
      OutlinedTextField(
        value = item,
        onValueChange = { item = it },
        label = { Text("Item") },
        singleLine = true,
        modifier = Modifier.weight(1f),
      )
      Button(onClick = { add() }) { Text("Add") }
    }
    error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
    Text("${items.size} to buy", style = MaterialTheme.typography.titleMedium)
    Box(Modifier.weight(1f).fillMaxWidth()) {
      if (items.isEmpty()) {
        Text("Nothing to buy", Modifier.align(Alignment.Center), style = MaterialTheme.typography.bodyLarge)
      } else {
        LazyColumn(modifier = Modifier.fillMaxSize()) {
          items(items, key = { it }) { name -> ItemRow(name, onRemove = { vm.remove(name) }) }
        }
      }
    }
    Text("Pantry ${BuildConfig.VERSION_NAME} (${BuildConfig.BUILD_LABEL})", style = MaterialTheme.typography.labelMedium)
  }
}

@Composable
private fun ItemRow(name: String, onRemove: () -> Unit) {
  Row(Modifier.fillMaxWidth().padding(vertical = 4.dp), verticalAlignment = Alignment.CenterVertically) {
    Text(name, Modifier.weight(1f), style = MaterialTheme.typography.bodyLarge)
    IconButton(onClick = onRemove, modifier = Modifier.semantics { contentDescription = "Remove $name" }) {
      Text("✕")
    }
  }
}
