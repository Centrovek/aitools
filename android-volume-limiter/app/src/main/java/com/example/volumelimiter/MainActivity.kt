package com.example.volumelimiter

import android.Manifest
import android.app.Activity
import android.content.Intent
import android.os.Build
import android.os.Bundle
import android.widget.Button
import android.widget.SeekBar
import android.widget.TextView

class MainActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        if (Build.VERSION.SDK_INT >= 33)
            requestPermissions(arrayOf(Manifest.permission.POST_NOTIFICATIONS), 0)

        val label = findViewById<TextView>(R.id.label)
        val seek = findViewById<SeekBar>(R.id.seek)
        val toggle = findViewById<Button>(R.id.toggle)

        fun refresh() {
            label.text = "Max volume: ${Prefs.maxPercent(this)}%"
            toggle.text = if (Prefs.enabled(this)) "Stop limiting" else "Start limiting"
        }

        seek.progress = Prefs.maxPercent(this)
        seek.setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
            override fun onProgressChanged(s: SeekBar, p: Int, fromUser: Boolean) {
                Prefs.setMaxPercent(this@MainActivity, p)
                if (Prefs.enabled(this@MainActivity)) LimiterService.start(this@MainActivity)
                refresh()
            }
            override fun onStartTrackingTouch(s: SeekBar) {}
            override fun onStopTrackingTouch(s: SeekBar) {}
        })
        toggle.setOnClickListener {
            val on = !Prefs.enabled(this)
            Prefs.setEnabled(this, on)
            if (on) LimiterService.start(this) else stopService(Intent(this, LimiterService::class.java))
            refresh()
        }
        refresh()
    }
}
