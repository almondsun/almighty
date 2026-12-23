package com.example.notes.data

import android.content.Context
import org.json.JSONArray
import java.io.File

/** Keeps the notes in the app's private storage, as a JSON array of strings. */
class NoteStore(private val context: Context) {
  private val file: File
    get() = File(context.filesDir, FILE_NAME)

  fun load(): List<String> {
    if (!file.exists()) return emptyList()
    val array = JSONArray(file.readText())
    return List(array.length()) { array.getString(it) }
  }

  fun save(notes: List<String>) {
    context.openFileOutput(FILE_NAME, Context.MODE_PRIVATE).use {
      it.write(JSONArray(notes).toString().toByteArray())
    }
  }

  private companion object {
    const val FILE_NAME = "notes.json"
  }
}
