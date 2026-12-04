# TikTokModCloud M3

Патч для **TikTokModCloud 46.4.3** (`com.zhiliaoapp.musically`).

Цели:
- Material You (M3 / динамические цвета) стиль в интерфейсе мода.
- Настройки мода внутри настроек самого TikTok.

## Что есть в репозитории

- `scripts/` — скрипты для распаковки/патчинга/сборки (требуют Java + apktool).
- `.github/workflows/build.yml` — сборка патча в GitHub Actions.
- `patches/` — патчи/ресурсы мода.

## Локальная сборка (на ПК/сервере с Java)

```bash
# Требования: Java 17+, apktool, zipalign, apksigner
./scripts/decode.sh path/to/tiktokmodcloud-46.4.3.apk
./scripts/apply_m3_patch.sh
./scripts/build.sh
```

## Статус

База проекта подготовлена. Сам патч (smali/ресурсы) нужно дописывать под конкретные классы настроек мода после декомпиляции APK.
