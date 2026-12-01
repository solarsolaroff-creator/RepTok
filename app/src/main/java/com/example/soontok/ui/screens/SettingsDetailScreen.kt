package com.example.soontok.ui.screens

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

data class SettingItem(val title: String, val subtitle: String, val toggle: Boolean = false)

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun SettingsDetailScreen(title: String, items: List<SettingItem>, onBack: () -> Unit) {
    Scaffold(topBar = {
        TopAppBar(title = { Text(title) }, navigationIcon = {
            IconButton(onClick = onBack) { Icon(Icons.AutoMirrored.Filled.ArrowBack, null) }
        })
    }) { padding ->
        LazyColumn(modifier = Modifier.fillMaxSize().padding(padding)) {
            items(items) { item ->
                val checked = remember(item.title) { mutableStateOf(item.toggle) }
                Row(
                    modifier = Modifier.fillMaxWidth().then(if (item.toggle) Modifier.clickable { checked.value = !checked.value } else Modifier).padding(16.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Column(Modifier.weight(1f)) {
                        Text(item.title, style = MaterialTheme.typography.bodyLarge)
                        Text(item.subtitle, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                    if (item.toggle) Switch(checked = checked.value, onCheckedChange = { checked.value = it })
                }
                HorizontalDivider()
            }
        }
    }
}

fun settingsDetailItems(key: String): Pair<String, List<SettingItem>> = when (key) {
    "privacy" -> "Конфиденциальность" to listOf(
        SettingItem("Приватный аккаунт", "Только одобренные подписчики видят видео", true),
        SettingItem("Активность", "Кто видит, когда вы в сети", false),
        SettingItem("Скачивание видео", "Разрешить другим скачивать ваши видео", true),
        SettingItem("Комментарии", "Кто может комментировать", false),
    )
    "security" -> "Безопасность и вход" to listOf(
        SettingItem("Двухфакторная защита", "Дополнительная защита аккаунта", false),
        SettingItem("Устройства", "Управление активными сессиями", false),
        SettingItem("Подозрительная активность", "Уведомлять о новых входах", true),
    )
    "notifications" -> "Уведомления" to listOf(
        SettingItem("Лайки", "Уведомления о лайках", true),
        SettingItem("Комментарии", "Уведомления о комментариях", true),
        SettingItem("Подписчики", "Новые подписчики", true),
        SettingItem("Личные сообщения", "Уведомления о сообщениях", true),
    )
    "language" -> "Язык" to listOf(
        SettingItem("Русский", "Текущий язык приложения", false),
        SettingItem("English", "Available language", false),
    )
    "screentime" -> "Экранное время" to listOf(
        SettingItem("Дневной лимит", "Напоминать о времени в приложении", true),
        SettingItem("Режим перерыва", "Напоминать сделать паузу", false),
    )
    "content" -> "Контент и отображение" to listOf(
        SettingItem("Ограниченный режим", "Фильтровать чувствительный контент", false),
        SettingItem("Автосубтитры", "Показывать субтитры, когда доступны", true),
    )
    "cache" -> "Освободить место" to listOf(
        SettingItem("Кэш видео", "Очистить временные файлы", false),
        SettingItem("Загрузки", "Управление скачанными видео", false),
    )
    "datasaver" -> "Экономия трафика" to listOf(
        SettingItem("Экономия данных", "Снижать качество видео по моб. сети", true),
        SettingItem("Загружать только по Wi-Fi", "Откладывать загрузки", false),
    )
    else -> "Настройки" to listOf(SettingItem("Нет данных", ""))
}
