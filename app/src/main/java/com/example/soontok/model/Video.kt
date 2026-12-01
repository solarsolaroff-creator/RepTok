package com.example.soontok.model

data class Video(
    val id: String,
    val videoUrl: String,
    val coverUrl: String,
    val author: User,
    val description: String,
    val musicTitle: String,
    val likes: String,
    val comments: String,
    val bookmarks: String,
    val shares: String,
    val isLiked: Boolean = false,
    val region: String = ""
)

data class User(
    val id: String,
    val username: String,
    val displayName: String,
    val avatarUrl: String,
    val isVerified: Boolean = false
)

data class MessagePreview(
    val id: String,
    val user: User,
    val lastMessage: String,
    val time: String,
    val unread: Boolean = false,
    val deleted: Boolean = false
)

data class Comment(
    val id: String,
    val user: User,
    val text: String,
    val likes: String,
    val images: List<String> = emptyList(),
    val stickerUrl: String? = null
)
