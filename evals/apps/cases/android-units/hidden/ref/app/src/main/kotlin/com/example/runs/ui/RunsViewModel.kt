package com.example.runs.ui

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import com.example.runs.data.RunStore
import com.example.runs.data.Settings
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow

const val KM_PER_MILE = 1.609344

class RunsViewModel(app: Application) : AndroidViewModel(app) {
  private val store = RunStore(app)
  private val settings = Settings(app)
  private val _runs = MutableStateFlow(store.load())
  /** Every run's distance in kilometres, oldest first. */
  val runs: StateFlow<List<Double>> = _runs
  private val _useMiles = MutableStateFlow(settings.useMiles)
  val useMiles: StateFlow<Boolean> = _useMiles

  fun setUseMiles(value: Boolean) {
    settings.useMiles = value
    _useMiles.value = value
  }

  /** Adds a run of `distance` in the unit shown; false when it is not a distance. */
  fun add(distance: Double?): Boolean {
    if (distance == null || distance.isNaN() || distance <= 0.0) return false
    val km = if (_useMiles.value) distance * KM_PER_MILE else distance
    _runs.value = _runs.value + km
    store.save(_runs.value)
    return true
  }
}
