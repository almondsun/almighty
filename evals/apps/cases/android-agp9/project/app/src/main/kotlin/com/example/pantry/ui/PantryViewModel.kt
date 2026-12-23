package com.example.pantry.ui

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import com.example.pantry.data.PantryStore
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow

class PantryViewModel(app: Application) : AndroidViewModel(app) {
  private val store = PantryStore(app)
  private val _items = MutableStateFlow(store.load())
  val items: StateFlow<List<String>> = _items

  /** Adds an item unless it is already on the list (case aside); false when it was. */
  fun add(name: String): Boolean {
    if (_items.value.any { it.equals(name, ignoreCase = true) }) return false
    _items.value = _items.value + name
    store.save(_items.value)
    return true
  }

  fun remove(name: String) {
    _items.value = _items.value - name
    store.save(_items.value)
  }
}
