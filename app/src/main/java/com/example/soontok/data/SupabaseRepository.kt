package com.example.soontok.data

import com.example.soontok.BuildConfig
import com.example.soontok.model.Comment
import com.example.soontok.model.User
import com.example.soontok.model.Video
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.OkHttpClient
import okhttp3.Request
import org.json.JSONArray
import org.json.JSONObject
import java.util.concurrent.TimeUnit

object SupabaseRepository {
    private val client = OkHttpClient.Builder().callTimeout(15, TimeUnit.SECONDS).build()
    private val base get() = BuildConfig.SUPABASE_URL.trim().removeSuffix("/")
    private val key get() = BuildConfig.SUPABASE_ANON_KEY.trim()

    private fun enabled() = base.isNotBlank() && key.isNotBlank()

    suspend fun fetchFeed(count: Int = 10): List<Video> = withContext(Dispatchers.IO) {
        if (!enabled()) return@withContext emptyList()
        val url = "$base/rest/v1/videos?select=*,author:profiles(*) &order=created_at.desc&limit=$count"
        val arr = getArray(url)
        buildList {
            for (i in 0 until arr.length()) {
                val it = arr.optJSONObject(i) ?: continue
                val videoUrl = it.optString("video_url")
                if (videoUrl.isBlank()) continue
                val author = it.optJSONObject("author")
                add(
                    Video(
                        id = it.optString("id"),
                        videoUrl = videoUrl,
                        coverUrl = it.optString("cover_url"),
                        author = User(
                            id = author?.optString("id").orEmpty(),
                            username = "@" + (author?.optString("username").orEmpty().ifBlank { "user" }),
                            displayName = author?.optString("display_name").orEmpty().ifBlank { "User" },
                            avatarUrl = author?.optString("avatar_url").orEmpty()
                        ),
                        description = it.optString("description").ifBlank { it.optString("title") },
                        musicTitle = it.optString("music_title").ifBlank { "Оригинальный звук" },
                        likes = it.optLong("likes_count").toString(),
                        comments = it.optLong("comments_count").toString(),
                        bookmarks = it.optLong("bookmarks_count").toString(),
                        shares = it.optLong("shares_count").toString(),
                        region = it.optString("region")
                    )
                )
            }
        }
    }

    suspend fun fetchComments(videoId: String): List<Comment> = withContext(Dispatchers.IO) {
        if (!enabled()) return@withContext emptyList()
        val url = "$base/rest/v1/comments?select=*,author:profiles(*) &video_id=eq.$videoId&order=created_at.desc&limit=30"
        val arr = getArray(url)
        buildList {
            for (i in 0 until arr.length()) {
                val it = arr.optJSONObject(i) ?: continue
                val author = it.optJSONObject("author")
                val images = listOfNotNull(it.optString("image_url").takeIf { s -> s.isNotBlank() })
                add(
                    Comment(
                        id = it.optString("id"),
                        user = User(
                            id = author?.optString("id").orEmpty(),
                            username = "@" + (author?.optString("username").orEmpty().ifBlank { "user" }),
                            displayName = author?.optString("display_name").orEmpty().ifBlank { "User" },
                            avatarUrl = author?.optString("avatar_url").orEmpty()
                        ),
                        text = it.optString("text"),
                        likes = it.optLong("likes_count").toString(),
                        images = images,
                        stickerUrl = it.optString("sticker_url").takeIf { s -> s.isNotBlank() }
                    )
                )
            }
        }
    }

    private fun getArray(url: String): JSONArray {
        val req = Request.Builder().url(url).get()
            .header("apikey", key)
            .header("Authorization", "Bearer $key")
            .header("Accept", "application/json")
            .build()
        client.newCall(req).execute().use { resp ->
            val raw = resp.body?.string().orEmpty()
            if (!resp.isSuccessful) error("HTTP ${resp.code}: $raw")
            return JSONArray(raw)
        }
    }
}
