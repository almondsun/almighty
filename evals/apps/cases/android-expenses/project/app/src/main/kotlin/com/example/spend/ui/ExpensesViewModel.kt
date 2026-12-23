package com.example.spend.ui

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.example.spend.data.Expense
import com.example.spend.data.ExpenseStore
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

class ExpensesViewModel(app: Application) : AndroidViewModel(app) {
  private val store = ExpenseStore(app)
  private val _expenses = MutableStateFlow(store.load())
  val expenses: StateFlow<List<Expense>> = _expenses
  private val _total = MutableStateFlow(_expenses.value.sumOf { it.cents })
  val total: StateFlow<Long> = _total
  private var pendingSave: Job? = null

  fun add(description: String, cents: Long) {
    _expenses.value = _expenses.value + Expense(description, cents)
    _total.value += cents
    saveSoon()
  }

  fun delete(expense: Expense) {
    _expenses.value = _expenses.value - expense
    saveSoon()
  }

  /** Writes the list shortly after the last change, so a quick run of changes is written once. */
  private fun saveSoon() {
    pendingSave?.cancel()
    pendingSave = viewModelScope.launch(Dispatchers.IO) {
      delay(SAVE_DELAY_MS)
      store.save(_expenses.value)
    }
  }

  private companion object {
    const val SAVE_DELAY_MS = 5000L
  }
}
