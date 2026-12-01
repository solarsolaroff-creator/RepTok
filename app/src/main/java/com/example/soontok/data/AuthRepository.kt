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
    private val base get() = BuildConfig.SUPABASE_URL.trim().removeSuffix("/")
    private val key get() = BuildConfig.SUPABASE_ANON_KEY.trim()
    private val jsonType = "application/json".toMediaType()

    @Volatile var accessToken: String? = null
    @Volatile var userId: String? = null
    @Volatile var userEmail: String? = null

    fun isLoggedIn() = !accessToken.isNullOrBlank()

    private fun ensureConfigured() {
        if (base.isBlank() || key.isBlank()) error("Supabase не настроен (SUPABASE_URL/SUPABASE_ANON_KEY). В CI добавь GitHub Secrets.")
    }

    suspend fun signUpEmail(email: String, password: String, username: String): Result<Unit> = withContext(Dispatchers.IO) {
        runCatching {
            ensureConfigured()
            val body = JSONObject().put("email", email).put("password", password)
                .put("data", JSONObject().put("username", username)).toString()
                .toRequestBody(jsonType)
            val req = Request.Builder().url("$base/auth/v1/signup").post(body)
                .header("apikey", key).header("Authorization", "Bearer $key").header("Content-Type", "application/json").build()
            client.newCall(req).execute().use { resp ->
                val raw = resp.body?.string().orEmpty()
                if (!resp.isSuccessful) error(parseError(raw))
                val json = JSONObject(raw)
                accessToken = json.optString("access_token").takeIf { it.isNotBlank() }
                val user = json.optJSONObject("user")
                userId = user?.optString("id")
                userEmail = user?.optString("email")
            }
        }
    }

    suspend fun signInEmail(email: String, password: String): Result<Unit> = withContext(Dispatchers.IO) {
        runCatching {
            ensureConfigured()
            val body = JSONObject().put("email", email).put("password", password).toString().toRequestBody(jsonType)
            val req = Request.Builder().url("$base/auth/v1/token?grant_type=password").post(body)
                .header("apikey", key).header("Authorization", "Bearer $key").header("Content-Type", "application/json").build()
            client.newCall(req).execute().use { resp ->
                val raw = resp.body?.string().orEmpty()
                if (!resp.isSuccessful) error(parseError(raw))
                val json = JSONObject(raw)
                accessToken = json.optString("access_token").takeIf { it.isNotBlank() }
                val user = json.optJSONObject("user")
                userId = user?.optString("id")
                userEmail = user?.optString("email")
            }
        }
    }

    suspend fun signInPhoneOtp(phone: String): Result<Unit> = withContext(Dispatchers.IO) {
        runCatching {
            ensureConfigured()
            val body = JSONObject().put("phone", phone).toString().toRequestBody(jsonType)
            val req = Request.Builder().url("$base/auth/v1/otp").post(body)
                .header("apikey", key).header("Authorization", "Bearer $key").header("Content-Type", "application/json").build()
            client.newCall(req).execute().use { resp ->
                val raw = resp.body?.string().orEmpty()
                if (!resp.isSuccessful) error(parseError(raw))
            }
        }
    }

    suspend fun updatePassword(newPassword: String): Result<Unit> = withContext(Dispatchers.IO) {
        runCatching {
            ensureConfigured()
            val token = accessToken ?: error("Not logged in")
            val body = JSONObject().put("password", newPassword).toString().toRequestBody(jsonType)
            val req = Request.Builder().url("$base/auth/v1/user").put(body)
                .header("apikey", key).header("Authorization", "Bearer $token").header("Content-Type", "application/json").build()
            client.newCall(req).execute().use { resp ->
                val raw = resp.body?.string().orEmpty()
                if (!resp.isSuccessful) error(parseError(raw))
            }
        }
    }

    fun signOut() { accessToken = null; userId = null; userEmail = null }

    private fun parseError(raw: String): String = runCatching {
        val j = JSONObject(raw)
        j.optString("msg").ifBlank { j.optString("error_description") }.ifBlank { j.optString("message") }.ifBlank { raw }
    }.getOrDefault(raw.ifBlank { "Unknown error" })
}
