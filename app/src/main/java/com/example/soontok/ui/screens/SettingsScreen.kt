package com.example.soontok.ui.screens

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.ChevronRight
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
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.example.soontok.data.ModSettings

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun SettingsScreen(onBack: () -> Unit) {
    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Настройки") },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Назад")
                    }
                }
            )
        }
    ) { padding ->
        LazyColumn(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
        ) {
            item { SectionTitle("Настройки мода") }
            item { SwitchRow("Без рекламы", "Убрать рекламные блоки из ленты", ModSettings.noAds) { ModSettings.noAds = it } }
            item { SwitchRow("Скрывать водяной знак", "Показывать видео без watermark", ModSettings.hideWatermark) { ModSettings.hideWatermark = it } }
            item { SwitchRow("Автовоспроизведение", "Автоматически играть видео в ленте", ModSettings.autoPlay) { ModSettings.autoPlay = it } }
            item { SwitchRow("Скачивание видео", "Разрешить загрузку видео", ModSettings.downloadVideos) { ModSettings.downloadVideos = it } }
            item { SwitchRow("Скрывать Live", "Не показывать прямые эфиры", ModSettings.hideLive) { ModSettings.hideLive = it } }
            item { SwitchRow("Показывать регион", "Отображать регион видео/автора", ModSettings.showRegion) { ModSettings.showRegion = it } }
            item { SwitchRow("Обход гео-блоков", "Пытаться загружать недоступный контент", ModSettings.bypassGeoBlock) { ModSettings.bypassGeoBlock = it } }
            item { SwitchRow("Использовать бэкенд", "Подключаться к SoonTok backend", ModSettings.useBackend) { ModSettings.useBackend = it } }
            item { SwitchRow("Использовать PocketBase", "Подключаться к PocketBase", ModSettings.usePocketBase) { ModSettings.usePocketBase = it } }
            item { SwitchRow("Режим разработчика", "Показать отладочную информацию", ModSettings.developerMode) { ModSettings.developerMode = it } }

            item { SectionTitle("Аккаунт") }
            item { NavRow("Управление аккаунтом", "Телефон, email, пароль") }
            item { NavRow("Конфиденциальность", "Приватность аккаунта и контента") }
            item { NavRow("Безопасность и вход", "Устройства и активность") }
            item { NavRow("Баланс", "Монеты и подарки") }

            item { SectionTitle("Контент и отображение") }
            item { NavRow("Уведомления", "Push-уведомления и inbox") }
            item { NavRow("Язык", "Язык приложения") }
            item { NavRow("Экранное время", "Ограничения и перерывы") }
            item { NavRow("Контент", "Фильтры и предпочтения") }

            item { SectionTitle("Кэш и данные") }
            item { NavRow("Освободить место", "Очистка кэша и загрузок") }
            item { NavRow("Экономия трафика", "Меньше данных при просмотре") }

            item { SectionTitle("О приложении") }
            item { NavRow("SoonTok", "Material You TikTok-клиент") }
            item { NavRow("Лицензия", "MIT") }
            item { Spacer(Modifier.padding(bottom = 24.dp)) }
        }
    }
}

@Composable
private fun SectionTitle(title: String) {
    Text(
        text = title,
        style = MaterialTheme.typography.titleSmall,
        fontWeight = FontWeight.SemiBold,
        color = MaterialTheme.colorScheme.primary,
        modifier = Modifier.padding(horizontal = 16.dp, vertical = 12.dp)
    )
}

@Composable
private fun SwitchRow(title: String, subtitle: String, checked: Boolean, onCheckedChange: (Boolean) -> Unit) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .clickable { onCheckedChange(!checked) }
            .padding(horizontal = 16.dp, vertical = 12.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Column(modifier = Modifier.weight(1f)) {
            Text(title, style = MaterialTheme.typography.bodyLarge)
            Text(subtitle, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        Spacer(Modifier.width(12.dp))
        Switch(checked = checked, onCheckedChange = onCheckedChange)
    }
    HorizontalDivider()
}

@Composable
private fun NavRow(title: String, subtitle: String) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .clickable { }
            .padding(horizontal = 16.dp, vertical = 14.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Column(modifier = Modifier.weight(1f)) {
            Text(title, style = MaterialTheme.typography.bodyLarge)
            Text(subtitle, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        Icon(Icons.Default.ChevronRight, contentDescription = null, tint = MaterialTheme.colorScheme.onSurfaceVariant)
    }
    HorizontalDivider()
}
