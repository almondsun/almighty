package com.example.spend.ui

import androidx.compose.foundation.clickable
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
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.IconButton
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
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import com.example.spend.data.Expense
import com.example.spend.data.formatCents
import com.example.spend.data.parseAmount

@Composable
fun ExpensesScreen(vm: ExpensesViewModel = viewModel()) {
  val expenses by vm.expenses.collectAsStateWithLifecycle()
  var description by rememberSaveable { mutableStateOf("") }
  var amount by rememberSaveable { mutableStateOf("") }
  var error by rememberSaveable { mutableStateOf<String?>(null) }
  val total by vm.total.collectAsStateWithLifecycle()
  var editing by rememberSaveable { mutableStateOf<Int?>(null) }
  var editDescription by rememberSaveable { mutableStateOf("") }
  var editAmount by rememberSaveable { mutableStateOf("") }
  var editError by rememberSaveable { mutableStateOf<String?>(null) }

  fun add() {
    val cents = parseAmount(amount)
    when {
      description.isBlank() -> error = "Enter a description"
      cents == null -> error = "Enter an amount above 0"
      else -> {
        vm.add(description.trim(), cents)
        description = ""
        amount = ""
        error = null
      }
    }
  }

  Column(Modifier.fillMaxSize().safeDrawingPadding().padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
    Text("Spend", style = MaterialTheme.typography.headlineSmall)
    OutlinedTextField(
      value = description,
      onValueChange = { description = it },
      label = { Text("Description") },
      singleLine = true,
      modifier = Modifier.fillMaxWidth(),
    )
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
      OutlinedTextField(
        value = amount,
        onValueChange = { amount = it },
        label = { Text("Amount") },
        singleLine = true,
        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal),
        modifier = Modifier.weight(1f),
      )
      Button(onClick = { add() }) { Text("Add") }
    }
    error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
    Text("Total: ${formatCents(total)}", style = MaterialTheme.typography.titleMedium)
    Box(Modifier.weight(1f).fillMaxWidth()) {
      if (expenses.isEmpty()) {
        Text("No expenses yet", Modifier.align(Alignment.Center), style = MaterialTheme.typography.bodyLarge)
      } else {
        LazyColumn(modifier = Modifier.fillMaxSize()) {
          itemsIndexed(expenses) { index, expense ->
            ExpenseRow(
              expense,
              onEdit = {
                editing = index
                editDescription = expense.description
                editAmount = formatCents(expense.cents)
                editError = null
              },
              onDelete = { vm.delete(expense) },
            )
          }
        }
      }
    }
  }

  editing?.let { index ->
    AlertDialog(
      onDismissRequest = { editing = null },
      title = { Text("Edit expense") },
      text = {
        Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
          OutlinedTextField(value = editDescription, onValueChange = { editDescription = it },
            label = { Text("Edit description") }, singleLine = true)
          OutlinedTextField(value = editAmount, onValueChange = { editAmount = it }, label = { Text("Edit amount") },
            singleLine = true, keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal))
          editError?.let { Text(it, color = MaterialTheme.colorScheme.error) }
        }
      },
      confirmButton = {
        TextButton(onClick = {
          val cents = parseAmount(editAmount)
          when {
            editDescription.isBlank() -> editError = "Enter a description"
            cents == null -> editError = "Enter an amount above 0"
            else -> {
              vm.edit(index, editDescription.trim(), cents)
              editing = null
            }
          }
        }) { Text("Save") }
      },
      dismissButton = { TextButton(onClick = { editing = null }) { Text("Cancel") } },
    )
  }
}

@Composable
private fun ExpenseRow(expense: Expense, onEdit: () -> Unit, onDelete: () -> Unit) {
  val label = "${expense.description}: ${formatCents(expense.cents)}"
  Row(Modifier.fillMaxWidth().padding(vertical = 4.dp), verticalAlignment = Alignment.CenterVertically) {
    Text(label, Modifier.weight(1f).clickable(onClick = onEdit), style = MaterialTheme.typography.bodyLarge)
    IconButton(onClick = onDelete, modifier = Modifier.semantics { contentDescription = "Delete $label" }) {
      Text("✕")
    }
  }
}
