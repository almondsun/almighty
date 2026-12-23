package com.example.runs.data

import android.content.Context

/** The user's display settings, kept in the app's shared preferences. */
class Settings(context: Context) {
  private val prefs = context.getSharedPreferences("settings", Context.MODE_PRIVATE)

  var useMiles: Boolean
    get() = prefs.getBoolean("use_miles", false)
    set(value) {
      prefs.edit().putBoolean("use_miles", value).commit()
    }
}
