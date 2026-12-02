package com.example.soontok.ui.screens

import android.net.Uri
import android.util.Base64
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.example.soontok.BuildConfig
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
import java.util.concurrent.TimeUnit

@Composable
fun CreateScreen() {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var videoUri by remember { mutableStateOf<Uri?>(null) }
    var title by remember { mutableStateOf("") }
    var description by remember { mutableStateOf("") }
    var status by remember { mutableStateOf<String?>(null) }
    var loading by remember { mutableStateOf(false) }

    val picker = rememberLauncherForActivityResult(ActivityResultContracts.GetContent()) { uri ->
        videoUri = uri
        status = if (uri != null) "Видео выбрано" else null
    }

    Column(
        modifier = Modifier.fillMaxSize().padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        Text("Создать видео", style = MaterialTheme.typography.headlineSmall)
        OutlinedButton(onClick = { picker.launch("video/*") }, modifier = Modifier.fillMaxWidth()) {
            Text(if (videoUri == null) "Выбрать видео" else "Видео выбрано: изменить")
        }
        videoUri?.let { Text(it.toString(), style = MaterialTheme.typography.bodySmall) }
        OutlinedTextField(title, { title = it }, label = { Text("Название") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
        OutlinedTextField(description, { description = it }, label = { Text("Описание") }, modifier = Modifier.fillMaxWidth(), minLines = 3)
        Button(onClick = {
            if (videoUri == null) { status = "Сначала выбери видео"; return@Button }
            loading = true; status = null
            scope.launch {
                status = publishVideo(context, videoUri!!, title, description)
                loading = false
            }
        }, enabled = !loading, modifier = Modifier.fillMaxWidth()) {
            Text(if (loading) "Публикация..." else "Опубликовать")
        }
        status?.let { Text(it, color = MaterialTheme.colorScheme.onSurfaceVariant) }
        Spacer(Modifier.height(8.dp))
        Text("Видео выбирается с устройства. Публикация отправляется на настроенный бэкенд.", style = MaterialTheme.typography.bodySmall)
    }
}

private suspend fun publishVideo(context: android.content.Context, uri: Uri, title: String, description: String): String = withContext(Dispatchers.IO) {
    runCatching {
        val base = BuildConfig.SOONTOK_BACKEND_URL.trim().removeSuffix("/")
        val key = BuildConfig.SOONTOK_API_KEY.trim()
        if (base.isBlank()) error("SOONTOK_BACKEND_URL не настроен")
        val client = OkHttpClient.Builder().callTimeout(60, TimeUnit.SECONDS).build()

        // upload file
        val bytes = context.contentResolver.openInputStream(uri)?.use { it.readBytes() } ?: error("Не удалось прочитать видео")
        val b64 = Base64.encodeToString(bytes, Base64.NO_WRAP)
        val uploadBody = JSONObject().put("video_base64", b64).put("filename", "upload.mp4").toString().toRequestBody("application/json".toMediaType())
        val uploadReq = Request.Builder().url("$base/v1/upload").post(uploadBody).header("Content-Type", "application/json")
            .apply { if (key.isNotBlank()) header("X-API-Key", key) }.build()
        val videoUrl = client.newCall(uploadReq).execute().use { resp ->
            val raw = resp.body?.string().orEmpty()
            if (!resp.isSuccessful) error("Ошибка загрузки: ${resp.code}")
            val json = JSONObject(raw)
            json.optString("full_url").ifBlank { base + json.optString("url") }
        }

        val body = JSONObject()
            .put("title", title)
            .put("description", description)
            .put("video_url", videoUrl)
            .toString()
            .toRequestBody("application/json".toMediaType())
        val req = Request.Builder().url("$base/v1/publish").post(body)
            .header("Content-Type", "application/json")
            .apply { if (key.isNotBlank()) header("X-API-Key", key) }
            .build()
        client.newCall(req).execute().use { resp ->
            val raw = resp.body?.string().orEmpty()
            if (!resp.isSuccessful) return@withContext "Ошибка: ${resp.code} $raw"
            val json = JSONObject(raw)
            json.optString("message").ifBlank { "Опубликовано: ${json.optString("job_id")}" }
        }
    }.getOrElse { "Ошибка: ${it.message}" }
}
