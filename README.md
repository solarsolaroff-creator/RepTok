# SoonTok

Прототип TikTok-клиента (**Replit + TikTok**)  в стиле **Material You** (Material 3), написанный на **Kotlin** с использованием **Android SDK** и **Jetpack Compose**.

## Что внутри

- **Лента видео** — вертикальный `VerticalPager` с воспроизведением через Media3/ExoPlayer.
- **Material You** — динамические цвета (`dynamicColor`) на Android 12+, светлая/тёмная тема.
- **Навигация** — нижняя панель Material 3: Главная, Интересное, Создать, Входящие, Профиль.
- **Экраны** — лента, поиск/тренды, входящие сообщения, профиль пользователя.
- **Мок-данные** — демо-видео и изображения из открытых источников; официального TikTok API здесь нет.

## Стек

- Kotlin, Android SDK
- Jetpack Compose, Material 3
- Navigation Compose
- Media3 ExoPlayer
- Coil

## Структура проекта

```text
soontok/
├── app/
│   ├── build.gradle.kts
│   └── src/main/
│       ├── AndroidManifest.xml
│       ├── java/com/example/soontok/
│       │   ├── MainActivity.kt
│       │   ├── data/MockData.kt
│       │   ├── model/Video.kt
│       │   └── ui/
│       │       ├── components/VideoPage.kt
│       │       ├── navigation/AppDestination.kt
│       │       ├── screens/
│       │       │   ├── HomeScreen.kt
│       │       │   ├── DiscoverScreen.kt
│       │       │   ├── InboxScreen.kt
│       │       │   └── ProfileScreen.kt
│       │       └── theme/
│       │           ├── Color.kt
│       │           ├── Theme.kt
│       │           └── Type.kt
│       └── res/
├── build.gradle.kts
├── settings.gradle.kts
└── gradle.properties
```

## Сборка

1. Откройте папку `soontok` в Android Studio.
2. Убедитесь, что установлен Android SDK (compileSdk 34) и JDK 17.
3. Выполните синхронизацию Gradle и запустите конфигурацию `app`.

Если Gradle wrapper отсутствует, Android Studio может сгенерировать его при импорте проекта, либо используйте установленный в системе Gradle.

## Примечания

- Это UI/прототип, не официальный клиент TikTok.
- Для работы ленты нужен интернет (загрузка демо-видео и изображений).
- Для реального клиента потребуется собственный бэкенд/легальный источник данных и обработка авторизации, загрузки видео, комментариев и т.д.
