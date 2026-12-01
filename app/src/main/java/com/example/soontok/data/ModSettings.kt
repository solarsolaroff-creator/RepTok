package com.example.soontok.data

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue

object ModSettings {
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
}
