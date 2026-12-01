package com.example.soontok.ui.screens

import androidx.compose.foundation.ExperimentalFoundationApi
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.pager.VerticalPager
import androidx.compose.foundation.pager.rememberPagerState
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import coil.compose.AsyncImage
import com.example.soontok.data.ModSettings
import com.example.soontok.data.TikwmRepository
import com.example.soontok.model.Video
import com.example.soontok.ui.components.VideoPage

@OptIn(ExperimentalFoundationApi::class)
@Composable
fun HomeScreen(modifier: Modifier = Modifier) {
    var videos by remember { mutableStateOf<List<Video>>(emptyList()) }
    var loading by remember { mutableStateOf(true) }

    var error by remember { mutableStateOf<String?>(null) }
    LaunchedEffect(ModSettings.region) {
        loading = true
        error = null
        runCatching { TikwmRepository.fetchFeed(region = ModSettings.region, count = 10) }
            .onSuccess { videos = it; if (it.isEmpty()) error = "Нет видео" }
            .onFailure { videos = emptyList(); error = it.message ?: "Ошибка загрузки" }
        loading = false
    }

    val pagerState = rememberPagerState(pageCount = { videos.size.coerceAtLeast(1) })

    Box(modifier = modifier.fillMaxSize()) {
        when {
            loading -> CircularProgressIndicator(modifier = Modifier.align(Alignment.Center))
            videos.isNotEmpty() -> VerticalPager(
                state = pagerState,
                modifier = Modifier.fillMaxSize(),
                beyondBoundsPageCount = 0
            ) { page ->
                val video = videos.getOrNull(page) ?: return@VerticalPager
                VideoPage(
                    video = video,
                    isActive = pagerState.settledPage == page
                )
            }
            else -> Text(
                text = error ?: "Нет видео",
                color = Color.White,
                modifier = Modifier.align(Alignment.Center)
            )
        }

        if (ModSettings.logoMode == "custom" && ModSettings.customLogoUrl.isNotBlank()) {
            AsyncImage(
                model = ModSettings.customLogoUrl,
                contentDescription = "Logo",
                modifier = Modifier.align(Alignment.TopCenter).padding(top = 12.dp).height(32.dp)
            )
        } else {
            Text(
                text = "SoonTok",
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.Bold,
                color = Color.White,
                modifier = Modifier.align(Alignment.TopCenter).padding(top = 16.dp)
            )
        }
    }
}
