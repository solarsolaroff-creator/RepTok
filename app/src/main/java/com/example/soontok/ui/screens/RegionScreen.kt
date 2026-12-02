package com.example.soontok.ui.screens

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Check
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.unit.dp
import coil.compose.AsyncImage
import com.example.soontok.data.ModSettings

data class RegionOption(val code: String, val name: String, val flagCode: String)

private val regions = listOf(
    RegionOption("KZ", "Казахстан", "kz"),
    RegionOption("US", "США", "us"),
    RegionOption("GB", "Великобритания", "gb"),
    RegionOption("DE", "Германия", "de"),
    RegionOption("FR", "Франция", "fr"),
    RegionOption("IT", "Италия", "it"),
    RegionOption("ES", "Испания", "es"),
    RegionOption("PL", "Польша", "pl"),
    RegionOption("UA", "Украина", "ua"),
    RegionOption("TR", "Турция", "tr"),
    RegionOption("NL", "Нидерланды", "nl"),
    RegionOption("SE", "Швеция", "se"),
    RegionOption("NO", "Норвегия", "no"),
    RegionOption("FI", "Финляндия", "fi"),
    RegionOption("CZ", "Чехия", "cz"),
    RegionOption("RO", "Румыния", "ro"),
    RegionOption("PT", "Португалия", "pt"),
    RegionOption("GR", "Греция", "gr"),
    RegionOption("HU", "Венгрия", "hu"),
    RegionOption("AT", "Австрия", "at"),
    RegionOption("CH", "Швейцария", "ch"),
    RegionOption("BE", "Бельгия", "be"),
    RegionOption("DK", "Дания", "dk"),
    RegionOption("IE", "Ирландия", "ie"),
    RegionOption("BR", "Бразилия", "br"),
    RegionOption("CA", "Канада", "ca"),
    RegionOption("AU", "Австралия", "au"),
    RegionOption("JP", "Япония", "jp"),
    RegionOption("KR", "Южная Корея", "kr"),
    RegionOption("AE", "ОАЭ", "ae"),
)

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun RegionScreen(onBack: () -> Unit) {
    Scaffold(topBar = {
        TopAppBar(title = { Text("Регион контента") }, navigationIcon = {
            IconButton(onClick = onBack) { Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Назад") }
        })
    }) { padding ->
        LazyColumn(modifier = Modifier.fillMaxSize().padding(padding)) {
            items(regions, key = { it.code }) { r ->
                Row(
                    modifier = Modifier.fillMaxWidth().clickable { ModSettings.region = r.code; onBack() }.padding(horizontal = 16.dp, vertical = 12.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    AsyncImage(
                        model = "https://flagcdn.com/w80/${r.flagCode}.png",
                        contentDescription = r.name,
                        modifier = Modifier.size(width = 36.dp, height = 24.dp),
                        contentScale = ContentScale.Crop
                    )
                    Spacer(Modifier.width(12.dp))
                    Text(r.name, modifier = Modifier.weight(1f), style = MaterialTheme.typography.bodyLarge)
                    if (ModSettings.region == r.code) {
                        Icon(Icons.Filled.Check, contentDescription = null, tint = MaterialTheme.colorScheme.primary)
                    }
                }
                HorizontalDivider()
            }
        }
    }
}
