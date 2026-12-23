package com.example.jot.ui

import androidx.lifecycle.SavedStateHandle
import androidx.lifecycle.ViewModel
import kotlinx.coroutines.flow.StateFlow

/** The notes sent so far, oldest first; kept across a rotation and while the app is in the background. */
class JotViewModel(private val state: SavedStateHandle) : ViewModel() {
  val notes: StateFlow<List<String>> = state.getStateFlow(KEY, emptyList())

  fun send(note: String) {
    state[KEY] = notes.value + note
  }

  fun clear() {
    state[KEY] = emptyList<String>()
  }

  private companion object {
    const val KEY = "notes"
  }
}
