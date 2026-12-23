package com.example.runs.ui

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import com.example.runs.data.RunStore
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow

class RunsViewModel(app: Application) : AndroidViewModel(app) {
  private val store = RunStore(app)
  private val _runs = MutableStateFlow(store.load())
  /** Every run's distance in kilometres, oldest first. */
  val runs: StateFlow<List<Double>> = _runs

  /** Adds a run of `km` kilometres; false when it is not a distance. */
  fun add(km: Double?): Boolean {
    if (km == null || km.isNaN() || km <= 0.0) return false
    _runs.value = _runs.value + km
    store.save(_runs.value)
    return true
  }
}
