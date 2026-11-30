package com.example.soontok.data

import com.example.soontok.BuildConfig
import com.example.soontok.model.Comment
import com.example.soontok.model.User
import com.example.soontok.model.Video
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.OkHttpClient
import okhttp3.Request
import org.json.JSONObject
import java.util.concurrent.TimeUnit

object PocketBaseRepository {
    private val client = OkHttpClient.Builder().callTimeout(15, TimeUnit.SECONDS).build()
    private val base get() = BuildConfig.POCKETBASE_URL.trim().removeSuffix("/")

    suspend fun fetchFeed(count: Int = 10): List<Video> = withContext(Dispatchers.IO) {
        val json = getJson("$base/api/collections/videos/records?perPage=$count&sort=-created")
        val items = json.optJSONArray("items") ?: return@withContext emptyList()
        buildList {
            for (i in 0 until items.length()) {
                val it = items.optJSONObject(i) ?: continue
                val videoUrl = it.optString("video_url")
                if (videoUrl.isBlank()) continue
                add(
                    Video(
                        id = it.optString("id"),
                        videoUrl = videoUrl,
                        coverUrl = it.optString("cover_url"),
                        author = User(
                            id = it.optString("author_name"),
                            username = "@" + it.optString("author_name").ifBlank { "user" },
                            displayName = it.optString("author_name").ifBlank { "User" },
                            avatarUrl = it.optString("author_avatar")
                        ),
                        description = it.optString("description").ifBlank { it.optString("title") },
                        musicTitle = "Оригинальный звук",
                        likes = it.optInt("likes_count").toString(),
                        comments = it.optInt("comments_count").toString(),
                        bookmarks = "0",
                        shares = "0"
                    )
                )
            }
        }
    }

    suspend fun fetchComments(videoId: String): List<Comment> = withContext(Dispatchers.IO) {
        val filter = java.net.URLEncoder.encode("video=\"$videoId\"", "UTF-8")
        val json = getJson("$base/api/collections/comments/records?perPage=30&sort=-created&filter=$filter")
        val items = json.optJSONArray("items") ?: return@withContext emptyList()
        buildList {
            for (i in 0 until items.length()) {
                val it = items.optJSONObject(i) ?: continue
                add(
                    Comment(
                        id = it.optString("id"),
                        user = User(it.optString("author_name"), "@" + it.optString("author_name").ifBlank { "user" }, it.optString("author_name").ifBlank { "User" }, ""),
                        text = it.optString("text"),
                        likes = it.optInt("likes_count").toString()
                    )
                )
            }
        }
    }

    private fun getJson(url: String): JSONObject {
        val req = Request.Builder().url(url).get().header("Accept", "application/json").build()
        client.newCall(req).execute().use { resp ->
            val raw = resp.body?.string().orEmpty()
            if (!resp.isSuccessful) error("HTTP ${resp.code}")
            return JSONObject(raw)
        }
    }
}
