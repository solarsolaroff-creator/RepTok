package com.example.soontok.ui.screens

import androidx.compose.foundation.ExperimentalFoundationApi
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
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
import com.example.soontok.data.MockData
import com.example.soontok.data.ModSettings
import com.example.soontok.data.TikwmRepository
import com.example.soontok.model.Video
import com.example.soontok.ui.components.VideoPage

@OptIn(ExperimentalFoundationApi::class)
@Composable
fun HomeScreen(modifier: Modifier = Modifier) {
    var videos by remember { mutableStateOf<List<Video>>(emptyList()) }
    var loading by remember { mutableStateOf(true) }

    LaunchedEffect(ModSettings.region) {
        videos = runCatching { TikwmRepository.fetchFeed(region = ModSettings.region, count = 10) }
            .getOrElse { MockData.videos }
            .ifEmpty { MockData.videos }
        loading = false
    }

    val pagerState = rememberPagerState(pageCount = { videos.size.coerceAtLeast(1) })

    Box(modifier = modifier.fillMaxSize()) {
        if (loading) {
            CircularProgressIndicator(modifier = Modifier.align(Alignment.Center))
        } else {
            VerticalPager(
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
        }

        Text(
            text = "Для вас",
            style = MaterialTheme.typography.titleMedium,
            fontWeight = FontWeight.SemiBold,
            color = Color.White,
            modifier = Modifier
                .align(Alignment.TopCenter)
                .padding(top = 16.dp)
        )
    }
}
