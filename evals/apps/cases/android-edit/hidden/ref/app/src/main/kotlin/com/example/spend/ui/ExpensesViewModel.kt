package com.example.spend.ui

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import com.example.spend.data.Expense
import com.example.spend.data.ExpenseStore
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow

class ExpensesViewModel(app: Application) : AndroidViewModel(app) {
  private val store = ExpenseStore(app)
  private val _expenses = MutableStateFlow(store.load())
  val expenses: StateFlow<List<Expense>> = _expenses
  private val _total = MutableStateFlow(_expenses.value.sumOf { it.cents })
  val total: StateFlow<Long> = _total

  fun add(description: String, cents: Long) {
    _expenses.value = _expenses.value + Expense(description, cents)
    _total.value += cents
    store.save(_expenses.value)
  }

  fun edit(index: Int, description: String, cents: Long) {
    val old = _expenses.value.getOrNull(index) ?: return
    _expenses.value = _expenses.value.toMutableList().also { it[index] = Expense(description, cents) }
    _total.value += cents - old.cents
    store.save(_expenses.value)
  }

  fun delete(expense: Expense) {
    _expenses.value = _expenses.value - expense
    _total.value -= expense.cents
    store.save(_expenses.value)
  }
}
