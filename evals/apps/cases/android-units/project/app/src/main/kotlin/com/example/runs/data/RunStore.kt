package com.example.runs.data

import android.content.Context
import java.io.File

/** The logged runs, as distances in kilometres, one per line in the app's private files. */
class RunStore(context: Context) {
  private val file = File(context.filesDir, "runs.txt")

  fun load(): List<Double> =
    if (file.exists()) file.readLines().mapNotNull { it.trim().toDoubleOrNull() } else emptyList()

  fun save(runs: List<Double>) {
    file.writeText(runs.joinToString("\n"))
  }
}
