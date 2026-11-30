package com.example.reptok.data

import com.example.reptok.BuildConfig
import com.example.reptok.model.User
import com.example.reptok.model.Video
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.FormBody
import okhttp3.OkHttpClient
import okhttp3.Request
import org.json.JSONObject
import java.util.concurrent.TimeUnit

object TikwmRepository {
    private val client = OkHttpClient.Builder()
        .callTimeout(20, TimeUnit.SECONDS)
        .build()

    suspend fun fetchFeed(region: String = "US", count: Int = 10): List<Video> = withContext(Dispatchers.IO) {
        val bodyBuilder = FormBody.Builder()
            .add("region", region)
            .add("count", count.toString())
        val key = BuildConfig.TIKWM_API_KEY
        if (key.isNotBlank()) bodyBuilder.add("key", key)

        val request = Request.Builder()
            .url("https://www.tikwm.com/api/feed/list")
            .post(bodyBuilder.build())
            .header("Accept", "application/json")
            .build()

        client.newCall(request).execute().use { response ->
            val raw = response.body?.string().orEmpty()
            if (!response.isSuccessful) error("HTTP ${response.code}")
            val json = JSONObject(raw)
            if (json.optInt("code") != 0) error(json.optString("msg", "TikWM error"))
            val data = json.optJSONArray("data") ?: return@withContext emptyList()
            buildList {
                for (i in 0 until data.length()) {
                    val item = data.optJSONObject(i) ?: continue
                    val authorObj = item.optJSONObject("author")
                    val musicObj = item.optJSONObject("music_info")
                    val videoUrl = item.optString("play").ifBlank { item.optString("wmplay") }
                    if (videoUrl.isBlank()) continue
                    val author = User(
                        id = authorObj?.optString("id").orEmpty().ifBlank { "u$i" },
                        username = "@" + authorObj?.optString("unique_id").orEmpty().ifBlank { "unknown" },
                        displayName = authorObj?.optString("nickname").orEmpty().ifBlank { "Unknown" },
                        avatarUrl = authorObj?.optString("avatar").orEmpty(),
                        isVerified = false
                    )
                    add(
                        Video(
                            id = item.optString("video_id").ifBlank { "v$i" },
                            videoUrl = videoUrl,
                            coverUrl = item.optString("cover").ifBlank { item.optString("origin_cover") },
                            author = author,
                            description = item.optString("title").ifBlank { "Видео из TikTok" },
                            musicTitle = musicObj?.optString("title")?.takeIf { it.isNotBlank() } ?: "Оригинальный звук",
                            likes = formatCount(item.optLong("digg_count")),
                            comments = formatCount(item.optLong("comment_count")),
                            bookmarks = formatCount(item.optLong("collect_count")),
                            shares = formatCount(item.optLong("share_count"))
                        )
                    )
                }
            }
        }
    }

    private fun formatCount(value: Long): String {
        return when {
            value >= 1_000_000 -> String.format("%.1fM", value / 1_000_000.0).replace(".0", "")
            value >= 1_000 -> String.format("%.1fK", value / 1_000.0).replace(".0", "")
            else -> value.toString()
        }
    }
}
