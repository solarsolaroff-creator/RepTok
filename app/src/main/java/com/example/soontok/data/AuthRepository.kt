package com.example.soontok.data

import com.example.soontok.BuildConfig
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
import java.util.concurrent.TimeUnit

object AuthRepository {
    private val client = OkHttpClient.Builder().callTimeout(20, TimeUnit.SECONDS).build()
    private val supabaseBase get() = BuildConfig.SUPABASE_URL.trim().removeSuffix("/")
    private val supabaseKey get() = BuildConfig.SUPABASE_ANON_KEY.trim()
    private val backendBase get() = BuildConfig.SOONTOK_BACKEND_URL.trim().removeSuffix("/")
    private val backendKey get() = BuildConfig.SOONTOK_API_KEY.trim()
    private val jsonType = "application/json".toMediaType()

    @Volatile var accessToken: String? = null
    @Volatile var userId: String? = null
    @Volatile var userEmail: String? = null
    @Volatile var username: String? = null

    fun isLoggedIn() = !accessToken.isNullOrBlank()

    private fun backendConfigured() = backendBase.isNotBlank()

    suspend fun signUpEmail(email: String, password: String, usernameInput: String): Result<Unit> = withContext(Dispatchers.IO) {
        runCatching {
            if (backendConfigured()) return@runCatching signUpBackend(email, password, usernameInput)
            ensureSupabaseConfigured()
            val body = JSONObject().put("email", email).put("password", password)
                .put("data", JSONObject().put("username", usernameInput)).toString().toRequestBody(jsonType)
            val req = Request.Builder().url("$supabaseBase/auth/v1/signup").post(body)
                .header("apikey", supabaseKey).header("Authorization", "Bearer $supabaseKey")
                .header("Content-Type", "application/json").build()
            client.newCall(req).execute().use { resp ->
                val raw = resp.body?.string().orEmpty()
                if (!resp.isSuccessful) error(parseError(raw))
                val json = JSONObject(raw)
                accessToken = json.optString("access_token").takeIf { it.isNotBlank() }
                val user = json.optJSONObject("user")
                userId = user?.optString("id")
                userEmail = user?.optString("email")
                username = user?.optJSONObject("user_metadata")?.optString("username")
            }
        }
    }

    suspend fun signInEmail(email: String, password: String): Result<Unit> = withContext(Dispatchers.IO) {
        runCatching {
            if (backendConfigured()) return@runCatching signInBackend(email, password)
            ensureSupabaseConfigured()
            val body = JSONObject().put("email", email).put("password", password).toString().toRequestBody(jsonType)
            val req = Request.Builder().url("$supabaseBase/auth/v1/token?grant_type=password").post(body)
                .header("apikey", supabaseKey).header("Authorization", "Bearer $supabaseKey")
                .header("Content-Type", "application/json").build()
            client.newCall(req).execute().use { resp ->
                val raw = resp.body?.string().orEmpty()
                if (!resp.isSuccessful) error(parseError(raw))
                val json = JSONObject(raw)
                accessToken = json.optString("access_token").takeIf { it.isNotBlank() }
                val user = json.optJSONObject("user")
                userId = user?.optString("id")
                userEmail = user?.optString("email")
                username = user?.optJSONObject("user_metadata")?.optString("username")
            }
        }
    }

    private fun signUpBackend(email: String, password: String, usernameInput: String) {
        val body = JSONObject().put("email", email).put("password", password).put("username", usernameInput)
            .toString().toRequestBody(jsonType)
        val b = Request.Builder().url("$backendBase/v1/auth/register").post(body).header("Content-Type", "application/json")
        if (backendKey.isNotBlank()) b.header("X-API-Key", backendKey)
        client.newCall(b.build()).execute().use { resp ->
            val raw = resp.body?.string().orEmpty()
            if (!resp.isSuccessful) error(parseError(raw))
            val json = JSONObject(raw)
            accessToken = json.optString("token").takeIf { it.isNotBlank() }
            val user = json.optJSONObject("user")
            userId = user?.optString("id")
            userEmail = user?.optString("email")
            username = user?.optString("username")
        }
    }

    private fun signInBackend(email: String, password: String) {
        val body = JSONObject().put("email", email).put("password", password).toString().toRequestBody(jsonType)
        val b = Request.Builder().url("$backendBase/v1/auth/login").post(body).header("Content-Type", "application/json")
        if (backendKey.isNotBlank()) b.header("X-API-Key", backendKey)
        client.newCall(b.build()).execute().use { resp ->
            val raw = resp.body?.string().orEmpty()
            if (!resp.isSuccessful) error(parseError(raw))
            val json = JSONObject(raw)
            accessToken = json.optString("token").takeIf { it.isNotBlank() }
            val user = json.optJSONObject("user")
            userId = user?.optString("id")
            userEmail = user?.optString("email")
            username = user?.optString("username")
        }
    }

    suspend fun signInPhoneOtp(phone: String): Result<Unit> = withContext(Dispatchers.IO) {
        runCatching {
            if (backendConfigured()) error("OTP по телефону в SoonTok backend пока не настроен. Используй email.")
            ensureSupabaseConfigured()
            val body = JSONObject().put("phone", phone).toString().toRequestBody(jsonType)
            val req = Request.Builder().url("$supabaseBase/auth/v1/otp").post(body)
                .header("apikey", supabaseKey).header("Authorization", "Bearer $supabaseKey")
                .header("Content-Type", "application/json").build()
            client.newCall(req).execute().use { resp ->
                val raw = resp.body?.string().orEmpty()
                if (!resp.isSuccessful) error(parseError(raw))
            }
        }
    }

    suspend fun updatePassword(newPassword: String): Result<Unit> = withContext(Dispatchers.IO) {
        runCatching {
            if (backendConfigured()) error("Смена пароля через SoonTok backend пока не реализована.")
            ensureSupabaseConfigured()
            val token = accessToken ?: error("Not logged in")
            val body = JSONObject().put("password", newPassword).toString().toRequestBody(jsonType)
            val req = Request.Builder().url("$supabaseBase/auth/v1/user").put(body)
                .header("apikey", supabaseKey).header("Authorization", "Bearer $token")
                .header("Content-Type", "application/json").build()
            client.newCall(req).execute().use { resp ->
                val raw = resp.body?.string().orEmpty()
                if (!resp.isSuccessful) error(parseError(raw))
            }
        }
    }

    fun signOut() { accessToken = null; userId = null; userEmail = null; username = null }

    private fun ensureSupabaseConfigured() {
        if (supabaseBase.isBlank() || supabaseKey.isBlank()) error("Supabase не настроен (SUPABASE_URL/SUPABASE_ANON_KEY). В CI добавь GitHub Secrets.")
    }

    private fun parseError(raw: String): String = runCatching {
        val j = JSONObject(raw)
        j.optString("error").ifBlank { j.optString("msg") }.ifBlank { j.optString("error_description") }.ifBlank { j.optString("message") }.ifBlank { raw }
    }.getOrDefault(raw.ifBlank { "Unknown error" })
}
