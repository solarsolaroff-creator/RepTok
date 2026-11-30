package com.example.soontok.data

import com.example.soontok.model.MessagePreview
import com.example.soontok.model.User
import com.example.soontok.model.Video

object MockData {
    val users = listOf(
        User("u1", "@margy", "Margy", "https://i.pravatar.cc/150?img=12", true),
        User("u2", "@design.daily", "Design Daily", "https://i.pravatar.cc/150?img=32", true),
        User("u3", "@android.dev", "Android Dev", "https://i.pravatar.cc/150?img=56"),
        User("u4", "@travel.notes", "Travel Notes", "https://i.pravatar.cc/150?img=47"),
        User("u5", "@cook.fast", "Cook Fast", "https://i.pravatar.cc/150?img=68")
    )

    val videos = listOf(
        Video(
            id = "v1",
            videoUrl = "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4",
            coverUrl = "https://images.unsplash.com/photo-1492691527719-9d1e07e534b4?w=900",
            author = users[0],
            description = "Material You в действии: чистый интерфейс, динамические цвета и плавные анимации. #android #materialyou #compose",
            musicTitle = "Оригинальный звук — Margy",
            likes = "128.4K",
            comments = "2,340",
            bookmarks = "18.1K",
            shares = "5,602"
        ),
        Video(
            id = "v2",
            videoUrl = "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ElephantsDream.mp4",
            coverUrl = "https://images.unsplash.com/photo-1518770660439-4636190af475?w=900",
            author = users[1],
            description = "Когда дизайн-система реально помогает, а не мешает. Собрали ленту на Jetpack Compose. #ui #ux #kotlin",
            musicTitle = "Lo-fi beats — Design Daily",
            likes = "89.2K",
            comments = "1,204",
            bookmarks = "9,430",
            shares = "2,110"
        ),
        Video(
            id = "v3",
            videoUrl = "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerBlazes.mp4",
            coverUrl = "https://images.unsplash.com/photo-1461749280684-dccba630e2f6?w=900",
            author = users[2],
            description = "Короткий рецепт: VerticalPager + Media3 + Material 3 = лента, которую приятно листать. #androiddev",
            musicTitle = "Synth wave — Android Dev",
            likes = "54.7K",
            comments = "860",
            bookmarks = "7,220",
            shares = "1,540",
            isLiked = true
        ),
        Video(
            id = "v4",
            videoUrl = "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerEscapes.mp4",
            coverUrl = "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?w=900",
            author = users[3],
            description = "Сохрани на потом: места, где хочется выключить уведомления и просто смотреть. #travel #nature",
            musicTitle = "Ambient travel — Travel Notes",
            likes = "210.9K",
            comments = "4,012",
            bookmarks = "42.8K",
            shares = "11.3K"
        )
    )

    val messages = listOf(
        MessagePreview("m1", users[1], "Прислали новый макет, глянешь?", "2 мин", true),
        MessagePreview("m2", users[2], "Compose-версия выглядит отлично", "1 ч"),
        MessagePreview("m3", users[4], "Спасибо за лайк!", "вчера"),
        MessagePreview("m4", users[3], "Это сообщение было удалено", "2 д", deleted = true)
    )

    val currentUser = User(
        id = "me",
        username = "@you",
        displayName = "Вы",
        avatarUrl = "https://i.pravatar.cc/150?img=3",
        isVerified = false
    )
}
