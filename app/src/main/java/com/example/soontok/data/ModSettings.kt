package com.example.soontok.data

import android.content.Context
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue

object ModSettings {
    private const val PREFS = "soontok_mod_settings"
    private const val KEY_TIKTOK_SESSION = "tiktok_session_id"
    private const val KEY_TIKTOK_USERNAME = "tiktok_username"

    fun init(context: Context) {
        val prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        tiktokSessionId = prefs.getString(KEY_TIKTOK_SESSION, "") ?: ""
        tiktokUsername = prefs.getString(KEY_TIKTOK_USERNAME, "") ?: ""
        useTikTokSession = tiktokSessionId.isNotBlank()
    }

    fun saveTikTokSession(context: Context, value: String, username: String = "") {
        tiktokSessionId = value.trim()
        tiktokUsername = if (tiktokSessionId.isBlank()) "" else username.trim().ifBlank { tiktokUsername }
        if (tiktokSessionId.isBlank()) tiktokUsername = ""
        useTikTokSession = tiktokSessionId.isNotBlank()
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit()
            .putString(KEY_TIKTOK_SESSION, tiktokSessionId)
            .putString(KEY_TIKTOK_USERNAME, tiktokUsername)
            .apply()
    }
    var noAds by mutableStateOf(true)
    var hideWatermark by mutableStateOf(true)
    var autoPlay by mutableStateOf(true)
    var downloadVideos by mutableStateOf(true)
    var hideLive by mutableStateOf(false)
    var showRegion by mutableStateOf(true)
    var bypassGeoBlock by mutableStateOf(true)
    var useBackend by mutableStateOf(true)
    var usePocketBase by mutableStateOf(true)
    var developerMode by mutableStateOf(false)
    var showDeletedMessages by mutableStateOf(true)
    var region by mutableStateOf("US")
    var logoMode by mutableStateOf("default") // default, tiktok, custom
    var customLogoUrl by mutableStateOf("")
    var tiktokSessionId by mutableStateOf("")
    var useTikTokSession by mutableStateOf(false)
    var tiktokUsername by mutableStateOf("")
}
