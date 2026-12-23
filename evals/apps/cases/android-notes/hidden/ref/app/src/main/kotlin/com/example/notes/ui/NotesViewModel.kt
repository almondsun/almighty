package com.example.notes.ui

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import com.example.notes.data.NoteStore
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow

class NotesViewModel(app: Application) : AndroidViewModel(app) {
  private val store = NoteStore(app)
  private val _notes = MutableStateFlow(store.load())
  val notes: StateFlow<List<String>> = _notes

  /** The note to scroll to after a delete: the one just before the deleted note. */
  private val _scrollTo = MutableStateFlow<String?>(null)
  val scrollTo: StateFlow<String?> = _scrollTo

  fun add(text: String) {
    val note = text.trim()
    if (note.isEmpty()) return
    _notes.value = _notes.value + note
    store.save(_notes.value)
  }

  fun delete(note: String) {
    val index = _notes.value.indexOf(note)
    _notes.value = _notes.value - note
    store.save(_notes.value)
    _scrollTo.value = _notes.value.getOrNull(maxOf(index - 1, 0))
  }

  fun clearAll() {
    _notes.value = emptyList()
    store.save(emptyList())
  }
}
