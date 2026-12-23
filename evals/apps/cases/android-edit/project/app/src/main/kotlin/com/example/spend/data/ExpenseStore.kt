package com.example.spend.data

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject
import java.io.File

/** Keeps the expenses in the app's private storage, as a JSON array of {"description", "cents"}. */
class ExpenseStore(private val context: Context) {
  private val file: File
    get() = File(context.filesDir, FILE_NAME)

  fun load(): List<Expense> {
    if (!file.exists()) return emptyList()
    val array = JSONArray(file.readText())
    return List(array.length()) {
      val o = array.getJSONObject(it)
      Expense(o.getString("description"), o.getLong("cents"))
    }
  }

  fun save(expenses: List<Expense>) {
    val array = JSONArray(expenses.map { JSONObject().put("description", it.description).put("cents", it.cents) })
    context.openFileOutput(FILE_NAME, Context.MODE_PRIVATE).use { it.write(array.toString().toByteArray()) }
  }

  private companion object {
    const val FILE_NAME = "expenses.json"
  }
}
