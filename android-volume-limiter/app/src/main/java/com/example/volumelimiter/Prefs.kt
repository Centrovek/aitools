package com.example.volumelimiter

import android.content.Context

object Prefs {
    private fun sp(c: Context) = c.getSharedPreferences("limiter", Context.MODE_PRIVATE)
    fun maxPercent(c: Context) = sp(c).getInt("max", 50)
    fun setMaxPercent(c: Context, v: Int) = sp(c).edit().putInt("max", v).apply()
    fun enabled(c: Context) = sp(c).getBoolean("on", false)
    fun setEnabled(c: Context, v: Boolean) = sp(c).edit().putBoolean("on", v).apply()
}
