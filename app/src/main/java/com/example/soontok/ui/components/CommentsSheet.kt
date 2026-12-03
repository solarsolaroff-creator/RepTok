package com.example.soontok.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Repeat
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.filled.Send
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.rememberModalBottomSheetState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import coil.compose.AsyncImage
import com.example.soontok.data.AuthRepository
import com.example.soontok.data.ModSettings
import com.example.soontok.data.TikwmRepository
import com.example.soontok.model.Comment
import com.example.soontok.model.User
import com.example.soontok.model.Video
import kotlinx.coroutines.launch

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun CommentsSheet(video: Video, onDismiss: () -> Unit) {
    val sheetState = rememberModalBottomSheetState(skipPartiallyExpanded = true)
    var loading by remember { mutableStateOf(true) }
    var comments by remember { mutableStateOf<List<Comment>>(emptyList()) }
    var input by remember { mutableStateOf("") }
    var sending by remember { mutableStateOf(false) }
    val scope = rememberCoroutineScope()
    val videoUrl = "https://www.tiktok.com/${video.author.username}/video/${video.id}"

    LaunchedEffect(video.id) {
        comments = runCatching { TikwmRepository.fetchComments(videoUrl) }
            .getOrDefault(emptyList())
            .ifEmpty { demoComments() }
        loading = false
    }

    ModalBottomSheet(onDismissRequest = onDismiss, sheetState = sheetState) {
        Column(modifier = Modifier.fillMaxHeight(0.75f).fillMaxWidth()) {
            Text(
                "Комментарии",
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.SemiBold,
                modifier = Modifier.align(Alignment.CenterHorizontally).padding(bottom = 8.dp)
            )
            if (loading) {
                Box(Modifier.fillMaxWidth().padding(32.dp), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator()
                }
            } else {
                LazyColumn(modifier = Modifier.weight(1f).fillMaxWidth().padding(horizontal = 16.dp)) {
                    items(comments, key = { it.id + it.text }) { comment ->
                        CommentRow(comment)
                        Spacer(Modifier.height(14.dp))
                    }
                    item { Spacer(Modifier.height(8.dp)) }
                }
            }
            Row(modifier = Modifier.fillMaxWidth().padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
                OutlinedTextField(input, { input = it }, modifier = Modifier.weight(1f), placeholder = { Text("Написать комментарий...") }, singleLine = true)
                Spacer(Modifier.width(8.dp))
                IconButton(onClick = {
                    val text = input.trim()
                    if (text.isBlank() || sending) return@IconButton
                    sending = true
                    scope.launch {
                        val res = TikwmRepository.postComment(videoUrl, video.id, text)
                        if (res.isSuccess) {
                            val uname = AuthRepository.username ?: AuthRepository.userEmail?.substringBefore("@") ?: "user"
                            comments = listOf(Comment("local_${System.currentTimeMillis()}", User("me","@$uname",uname,"https://i.pravatar.cc/150?img=3"), text, "0")) + comments
                            input = ""
                        }
                        sending = false
                    }
                }, enabled = !sending) { Icon(Icons.Filled.Send, contentDescription = "Отправить") }
            }
        }
    }
}

@Composable
private fun CommentRow(comment: Comment) {
    var reposted by remember(comment.id) { mutableStateOf(false) }
    Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
        AsyncImage(
            model = comment.user.avatarUrl,
            contentDescription = null,
            contentScale = ContentScale.Crop,
            modifier = Modifier.size(36.dp).clip(CircleShape).background(MaterialTheme.colorScheme.surfaceVariant)
        )
        Column(modifier = Modifier.weight(1f)) {
            val verified = comment.user.isVerified || ModSettings.isVisuallyVerified(comment.user.id, comment.user.username)
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(comment.user.displayName, style = MaterialTheme.typography.labelLarge, fontWeight = FontWeight.SemiBold)
                if (verified) { Spacer(Modifier.width(4.dp)); Icon(Icons.Filled.CheckCircle, contentDescription = null, tint = Color(0xFF1DA1F2), modifier = Modifier.size(14.dp)) }
            }
            if (comment.text.isNotBlank()) {
                Text(comment.text, style = MaterialTheme.typography.bodyMedium)
            }
            if (comment.images.isNotEmpty()) {
                Spacer(Modifier.height(6.dp))
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    comment.images.take(2).forEach { img ->
                        AsyncImage(
                            model = img,
                            contentDescription = null,
                            contentScale = ContentScale.Crop,
                            modifier = Modifier.size(120.dp).clip(RoundedCornerShape(12.dp))
                        )
                    }
                }
            }
            comment.stickerUrl?.let { sticker ->
                Spacer(Modifier.height(6.dp))
                AsyncImage(model = sticker, contentDescription = "sticker", modifier = Modifier.size(88.dp))
            }
            Spacer(Modifier.height(4.dp))
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text("${comment.likes} лайков", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                Spacer(Modifier.width(12.dp))
                IconButton(onClick = { reposted = !reposted }, modifier = Modifier.size(28.dp)) {
                    Icon(Icons.Filled.Repeat, contentDescription = "Репост", tint = if (reposted) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurfaceVariant, modifier = Modifier.size(16.dp))
                }
                Text(if (reposted) "1" else "0", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
    }
}

private fun demoComments(): List<Comment> = listOf(
    Comment("d1", User("u1","@anna","Анна","https://i.pravatar.cc/150?img=5"), "Очень круто сделано! 🔥", "124"),
    Comment("d2", User("u2","@max","Макс","https://i.pravatar.cc/150?img=11"), "Где взять исходник?", "58", stickerUrl = "https://media.tenor.com/2roX3uxz_68AAAAC/cat-space.gif"),
    Comment("d3", User("u3","@lena","Лена","https://i.pravatar.cc/150?img=16"), "Фото из поездки:", "33", images = listOf("https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?w=400")),
)
