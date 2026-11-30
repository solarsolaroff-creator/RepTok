package com.example.soontok.ui.navigation

import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.AddBox
import androidx.compose.material.icons.filled.ChatBubble
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.filled.Person
import androidx.compose.material.icons.filled.Search
import androidx.compose.material.icons.outlined.AddBox
import androidx.compose.material.icons.outlined.ChatBubbleOutline
import androidx.compose.material.icons.outlined.Home
import androidx.compose.material.icons.outlined.Person
import androidx.compose.material.icons.outlined.Search
import androidx.compose.ui.graphics.vector.ImageVector

enum class AppDestination(
    val route: String,
    val label: String,
    val selectedIcon: ImageVector,
    val unselectedIcon: ImageVector
) {
    Home("home", "Главная", Icons.Filled.Home, Icons.Outlined.Home),
    Discover("discover", "Интересное", Icons.Filled.Search, Icons.Outlined.Search),
    Create("create", "Создать", Icons.Filled.AddBox, Icons.Outlined.AddBox),
    Inbox("inbox", "Входящие", Icons.Filled.ChatBubble, Icons.Outlined.ChatBubbleOutline),
    Profile("profile", "Профиль", Icons.Filled.Person, Icons.Outlined.Person)
}
