import os, sys, re

root = sys.argv[1] if len(sys.argv) > 1 else 'build/decoded'

def read(p):
    return open(p, 'r', errors='ignore').read()

def write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w').write(s)

# 1) Rename app to TikTok Soon
manifest = os.path.join(root, 'AndroidManifest.xml')
if os.path.exists(manifest):
    m = read(manifest)
    # change android:label references that are literal
    m2 = re.sub(r'android:label="TikTok[^"]*"', 'android:label="TikTok Soon"', m)
    if m2 == m:
        m2 = re.sub(r'android:label="[^"]*TikTok[^"]*"', 'android:label="TikTok Soon"', m, count=1)
    # also ensure app name
    if 'TikTok Soon' not in m2:
        m2 = m2.replace('android:label="@string/app_name"', 'android:label="TikTok Soon"', 1)
    # add our activity before </application>
    activity = '''
        <activity android:name="com.tiktoksoon.modsettings.ModSettingsActivity"
            android:exported="false"
            android:label="Настройки мода"
            android:theme="@android:style/Theme.DeviceDefault.NoActionBar" />
'''
    if 'ModSettingsActivity' not in m2:
        m2 = m2.replace('</application>', activity + '    </application>', 1)
    write(manifest, m2)
    print('[+] Manifest updated')

# Update string resources named app_name
for dp,_,fns in os.walk(os.path.join(root,'res')):
    for fn in fns:
        if fn != 'strings.xml': continue
        p=os.path.join(dp,fn)
        s=read(p)
        if 'app_name' in s.lower() or 'TikTok' in s:
            s2=re.sub(r'(<string name="app_name"[^>]*>)[^<]*(</string>)', r'\1TikTok Soon\2', s)
            if s2!=s:
                write(p,s2)
                print('[+] Updated', p)

# 2) Create mod settings activity (smali)
smali_base = os.path.join(root, 'smali_classes2', 'com', 'tiktoksoon', 'modsettings')
os.makedirs(smali_base, exist_ok=True)

activity_smali = r'''.class public Lcom/tiktoksoon/modsettings/ModSettingsActivity;
.super Landroid/app/Activity;
.source "ModSettingsActivity.java"

# instance fields
.field private prefs:Landroid/content/SharedPreferences;


# direct methods
.method public constructor <init>()V
    .locals 0
    invoke-direct {p0}, Landroid/app/Activity;-><init>()V
    return-void
.end method

.method private addHeader(Landroid/widget/LinearLayout;Ljava/lang/String;)V
    .locals 4
    new-instance v0, Landroid/widget/TextView;
    invoke-direct {v0, p0}, Landroid/widget/TextView;-><init>(Landroid/content/Context;)V
    invoke-virtual {v0, p2}, Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V
    const/high16 v1, 0x41b00000    # 22.0f
    invoke-virtual {v0, v1}, Landroid/widget/TextView;->setTextSize(F)V
    const/4 v1, -0x1
    invoke-virtual {v0, v1}, Landroid/widget/TextView;->setTextColor(I)V
    sget-object v2, Landroid/graphics/Typeface;->DEFAULT_BOLD:Landroid/graphics/Typeface;
    invoke-virtual {v0, v2}, Landroid/widget/TextView;->setTypeface(Landroid/graphics/Typeface;)V
    const/16 v2, 0x30
    const/16 v3, 0x10
    invoke-virtual {v0, v2, v2, v2, v3}, Landroid/widget/TextView;->setPadding(IIII)V
    invoke-virtual {p1, v0}, Landroid/widget/LinearLayout;->addView(Landroid/view/View;)V
    return-void
.end method

.method private addSubtitle(Landroid/widget/LinearLayout;Ljava/lang/String;)V
    .locals 3
    new-instance v0, Landroid/widget/TextView;
    invoke-direct {v0, p0}, Landroid/widget/TextView;-><init>(Landroid/content/Context;)V
    invoke-virtual {v0, p2}, Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V
    const/high16 v1, 0x41600000    # 14.0f
    invoke-virtual {v0, v1}, Landroid/widget/TextView;->setTextSize(F)V
    const v1, -0x7f7f80
    invoke-virtual {v0, v1}, Landroid/widget/TextView;->setTextColor(I)V
    const/16 v2, 0x30
    const/16 v3, 0x28
    invoke-virtual {v0, v2, v2, v3, v2}, Landroid/widget/TextView;->setPadding(IIII)V
    invoke-virtual {p1, v0}, Landroid/widget/LinearLayout;->addView(Landroid/view/View;)V
    return-void
.end method

.method private addToggle(Landroid/widget/LinearLayout;Ljava/lang/String;Ljava/lang/String;Z)V
    .locals 10

    new-instance v0, Landroid/widget/LinearLayout;
    invoke-direct {v0, p0}, Landroid/widget/LinearLayout;-><init>(Landroid/content/Context;)V
    const/4 v1, 0x0
    invoke-virtual {v0, v1}, Landroid/widget/LinearLayout;->setOrientation(I)V
    const/16 v2, 0x30
    const/16 v3, 0x24
    invoke-virtual {v0, v2, v3, v2, v3}, Landroid/widget/LinearLayout;->setPadding(IIII)V
    const/16 v4, 0x10
    invoke-virtual {v0, v4}, Landroid/widget/LinearLayout;->setGravity(I)V

    new-instance v5, Landroid/graphics/drawable/GradientDrawable;
    invoke-direct {v5}, Landroid/graphics/drawable/GradientDrawable;-><init>()V
    const v6, -0xdad9d6
    invoke-virtual {v5, v6}, Landroid/graphics/drawable/GradientDrawable;->setColor(I)V
    const/high16 v6, 0x41e00000    # 28.0f
    invoke-virtual {v5, v6}, Landroid/graphics/drawable/GradientDrawable;->setCornerRadius(F)V
    invoke-virtual {v0, v5}, Landroid/widget/LinearLayout;->setBackground(Landroid/graphics/drawable/Drawable;)V

    new-instance v5, Landroid/widget/LinearLayout$LayoutParams;
    const/4 v6, -0x1
    const/4 v7, -0x2
    invoke-direct {v5, v6, v7}, Landroid/widget/LinearLayout$LayoutParams;-><init>(II)V
    const/16 v6, 0x20
    const/16 v7, 0xc
    invoke-virtual {v5, v6, v7, v6, v1}, Landroid/widget/LinearLayout$LayoutParams;->setMargins(IIII)V
    invoke-virtual {v0, v5}, Landroid/widget/LinearLayout;->setLayoutParams(Landroid/view/ViewGroup$LayoutParams;)V

    new-instance v5, Landroid/widget/LinearLayout;
    invoke-direct {v5, p0}, Landroid/widget/LinearLayout;-><init>(Landroid/content/Context;)V
    const/4 v6, 0x1
    invoke-virtual {v5, v6}, Landroid/widget/LinearLayout;->setOrientation(I)V
    new-instance v7, Landroid/widget/LinearLayout$LayoutParams;
    const/4 v8, -0x2
    const/high16 v9, 0x3f800000    # 1.0f
    invoke-direct {v7, v1, v8, v9}, Landroid/widget/LinearLayout$LayoutParams;-><init>(IIF)V
    invoke-virtual {v5, v7}, Landroid/widget/LinearLayout;->setLayoutParams(Landroid/view/ViewGroup$LayoutParams;)V

    new-instance v7, Landroid/widget/TextView;
    invoke-direct {v7, p0}, Landroid/widget/TextView;-><init>(Landroid/content/Context;)V
    invoke-virtual {v7, p2}, Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V
    const/high16 v8, 0x41800000    # 16.0f
    invoke-virtual {v7, v8}, Landroid/widget/TextView;->setTextSize(F)V
    const/4 v8, -0x1
    invoke-virtual {v7, v8}, Landroid/widget/TextView;->setTextColor(I)V
    invoke-virtual {v5, v7}, Landroid/widget/LinearLayout;->addView(Landroid/view/View;)V

    new-instance v7, Landroid/widget/TextView;
    invoke-direct {v7, p0}, Landroid/widget/TextView;-><init>(Landroid/content/Context;)V
    invoke-virtual {v7, p3}, Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V
    const/high16 v8, 0x41500000    # 13.0f
    invoke-virtual {v7, v8}, Landroid/widget/TextView;->setTextSize(F)V
    const v8, -0x7f7f80
    invoke-virtual {v7, v8}, Landroid/widget/TextView;->setTextColor(I)V
    invoke-virtual {v5, v7}, Landroid/widget/LinearLayout;->addView(Landroid/view/View;)V

    invoke-virtual {v0, v5}, Landroid/widget/LinearLayout;->addView(Landroid/view/View;)V

    new-instance v5, Landroid/widget/Switch;
    invoke-direct {v5, p0}, Landroid/widget/Switch;-><init>(Landroid/content/Context;)V

    iget-object v7, p0, Lcom/tiktoksoon/modsettings/ModSettingsActivity;->prefs:Landroid/content/SharedPreferences;
    invoke-interface {v7, p2, p4}, Landroid/content/SharedPreferences;->getBoolean(Ljava/lang/String;Z)Z
    move-result v7
    invoke-virtual {v5, v7}, Landroid/widget/Switch;->setChecked(Z)V

    new-instance v7, Lcom/tiktoksoon/modsettings/ModSettingsActivity$1;
    invoke-direct {v7, p0, p2, v5}, Lcom/tiktoksoon/modsettings/ModSettingsActivity$1;-><init>(Lcom/tiktoksoon/modsettings/ModSettingsActivity;Ljava/lang/String;Landroid/widget/Switch;)V
    invoke-virtual {v5, v7}, Landroid/widget/Switch;->setOnCheckedChangeListener(Landroid/widget/CompoundButton$OnCheckedChangeListener;)V

    invoke-virtual {v0, v5}, Landroid/widget/LinearLayout;->addView(Landroid/view/View;)V

    new-instance v5, Lcom/tiktoksoon/modsettings/ModSettingsActivity$2;
    invoke-direct {v5, p0, p2}, Lcom/tiktoksoon/modsettings/ModSettingsActivity$2;-><init>(Lcom/tiktoksoon/modsettings/ModSettingsActivity;Ljava/lang/String;)V
    invoke-virtual {v0, v5}, Landroid/widget/LinearLayout;->setOnClickListener(Landroid/view/View$OnClickListener;)V

    invoke-virtual {p1, v0}, Landroid/widget/LinearLayout;->addView(Landroid/view/View;)V
    return-void
.end method


# virtual methods
.method protected onCreate(Landroid/os/Bundle;)V
    .locals 8

    invoke-super {p0, p1}, Landroid/app/Activity;->onCreate(Landroid/os/Bundle;)V

    const-string v0, "tiktoksoon_mod"
    const/4 v1, 0x0
    invoke-virtual {p0, v0, v1}, Lcom/tiktoksoon/modsettings/ModSettingsActivity;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;
    move-result-object v0
    iput-object v0, p0, Lcom/tiktoksoon/modsettings/ModSettingsActivity;->prefs:Landroid/content/SharedPreferences;

    new-instance v0, Landroid/widget/ScrollView;
    invoke-direct {v0, p0}, Landroid/widget/ScrollView;-><init>(Landroid/content/Context;)V
    const v2, -0xf4f2ee
    invoke-virtual {v0, v2}, Landroid/widget/ScrollView;->setBackgroundColor(I)V

    new-instance v2, Landroid/widget/LinearLayout;
    invoke-direct {v2, p0}, Landroid/widget/LinearLayout;-><init>(Landroid/content/Context;)V
    const/4 v3, 0x1
    invoke-virtual {v2, v3}, Landroid/widget/LinearLayout;->setOrientation(I)V
    const/16 v4, 0x18
    const/16 v5, 0x40
    invoke-virtual {v2, v1, v5, v1, v5}, Landroid/widget/LinearLayout;->setPadding(IIII)V

    const-string v4, "Настройки мода"
    invoke-direct {p0, v2, v4}, Lcom/tiktoksoon/modsettings/ModSettingsActivity;->addHeader(Landroid/widget/LinearLayout;Ljava/lang/String;)V

    const-string v4, "TikTok Soon • Material You"
    invoke-direct {p0, v2, v4}, Lcom/tiktoksoon/modsettings/ModSettingsActivity;->addSubtitle(Landroid/widget/LinearLayout;Ljava/lang/String;)V

    const-string v4, "Material You стиль"
    const-string v5, "Динамические цвета и M3-оформление"
    invoke-direct {p0, v2, v4, v5, v3}, Lcom/tiktoksoon/modsettings/ModSettingsActivity;->addToggle(Landroid/widget/LinearLayout;Ljava/lang/String;Ljava/lang/String;Z)V

    const-string v4, "Скачивание без водяного знака"
    const-string v5, "Сохранять видео без логотипа"
    invoke-direct {p0, v2, v4, v5, v3}, Lcom/tiktoksoon/modsettings/ModSettingsActivity;->addToggle(Landroid/widget/LinearLayout;Ljava/lang/String;Ljava/lang/String;Z)V

    const-string v4, "Скрыть рекламу"
    const-string v5, "Убирать рекламные блоки в ленте"
    invoke-direct {p0, v2, v4, v5, v3}, Lcom/tiktoksoon/modsettings/ModSettingsActivity;->addToggle(Landroid/widget/LinearLayout;Ljava/lang/String;Ljava/lang/String;Z)V

    const-string v4, "Автоповтор видео"
    const-string v5, "Повторять видео автоматически"
    invoke-direct {p0, v2, v4, v5, v1}, Lcom/tiktoksoon/modsettings/ModSettingsActivity;->addToggle(Landroid/widget/LinearLayout;Ljava/lang/String;Ljava/lang/String;Z)V

    const-string v4, "Скрывать live"
    const-string v5, "Убрать прямые эфиры из ленты"
    invoke-direct {p0, v2, v4, v5, v1}, Lcom/tiktoksoon/modsettings/ModSettingsActivity;->addToggle(Landroid/widget/LinearLayout;Ljava/lang/String;Ljava/lang/String;Z)V

    invoke-virtual {v0, v2}, Landroid/widget/ScrollView;->addView(Landroid/view/View;)V
    invoke-virtual {p0, v0}, Lcom/tiktoksoon/modsettings/ModSettingsActivity;->setContentView(Landroid/view/View;)V

    return-void
.end method
'''
write(os.path.join(smali_base, 'ModSettingsActivity.smali'), activity_smali)

# listener 1 - switch change
listener1 = r'''.class Lcom/tiktoksoon/modsettings/ModSettingsActivity$1;
.super Ljava/lang/Object;
.source "ModSettingsActivity.java"

# interfaces
.implements Landroid/widget/CompoundButton$OnCheckedChangeListener;


# instance fields
.field final synthetic this$0:Lcom/tiktoksoon/modsettings/ModSettingsActivity;
.field final synthetic val$key:Ljava/lang/String;
.field final synthetic val$sw:Landroid/widget/Switch;


# direct methods
.method constructor <init>(Lcom/tiktoksoon/modsettings/ModSettingsActivity;Ljava/lang/String;Landroid/widget/Switch;)V
    .locals 0
    iput-object p1, p0, Lcom/tiktoksoon/modsettings/ModSettingsActivity$1;->this$0:Lcom/tiktoksoon/modsettings/ModSettingsActivity;
    iput-object p2, p0, Lcom/tiktoksoon/modsettings/ModSettingsActivity$1;->val$key:Ljava/lang/String;
    iput-object p3, p0, Lcom/tiktoksoon/modsettings/ModSettingsActivity$1;->val$sw:Landroid/widget/Switch;
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    return-void
.end method


# virtual methods
.method public onCheckedChanged(Landroid/widget/CompoundButton;Z)V
    .locals 2
    iget-object v0, p0, Lcom/tiktoksoon/modsettings/ModSettingsActivity$1;->this$0:Lcom/tiktoksoon/modsettings/ModSettingsActivity;
    const-string v1, "tiktoksoon_mod"
    const/4 p1, 0x0
    invoke-virtual {v0, v1, p1}, Landroid/app/Activity;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;
    move-result-object v0
    invoke-interface {v0}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;
    move-result-object v0
    iget-object v1, p0, Lcom/tiktoksoon/modsettings/ModSettingsActivity$1;->val$key:Ljava/lang/String;
    invoke-interface {v0, v1, p2}, Landroid/content/SharedPreferences$Editor;->putBoolean(Ljava/lang/String;Z)Landroid/content/SharedPreferences$Editor;
    move-result-object v0
    invoke-interface {v0}, Landroid/content/SharedPreferences$Editor;->apply()V
    return-void
.end method
'''
write(os.path.join(smali_base, 'ModSettingsActivity$1.smali'), listener1)

# listener 2 - row click toggles switch (simple toast-like no-op; opens nothing extra)
listener2 = r'''.class Lcom/tiktoksoon/modsettings/ModSettingsActivity$2;
.super Ljava/lang/Object;
.source "ModSettingsActivity.java"

# interfaces
.implements Landroid/view/View$OnClickListener;


# instance fields
.field final synthetic this$0:Lcom/tiktoksoon/modsettings/ModSettingsActivity;
.field final synthetic val$key:Ljava/lang/String;


# direct methods
.method constructor <init>(Lcom/tiktoksoon/modsettings/ModSettingsActivity;Ljava/lang/String;)V
    .locals 0
    iput-object p1, p0, Lcom/tiktoksoon/modsettings/ModSettingsActivity$2;->this$0:Lcom/tiktoksoon/modsettings/ModSettingsActivity;
    iput-object p2, p0, Lcom/tiktoksoon/modsettings/ModSettingsActivity$2;->val$key:Ljava/lang/String;
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    return-void
.end method


# virtual methods
.method public onClick(Landroid/view/View;)V
    .locals 0
    return-void
.end method
'''
write(os.path.join(smali_base, 'ModSettingsActivity$2.smali'), listener2)

print('[+] ModSettingsActivity smali created')

# 3) Hook SettingContainerActivity to add an entry button in onCreate
# We'll try to inject a call at end of onCreate
target = os.path.join(root, 'smali_classes30', 'com', 'ss', 'android', 'ugc', 'aweme', 'setting', 'ui', 'SettingContainerActivity.smali')
if os.path.exists(target):
    s = read(target)
    if 'ModSettingsActivity' not in s:
        # inject before first "return-void" in onCreate
        marker = '.method public onCreate(Landroid/os/Bundle;)V'
        if marker in s:
            # find the method body and insert before its final return-void
            start = s.find(marker)
            end = s.find('.end method', start)
            method = s[start:end]
            inject = r'''
    # TikTok Soon: open mod settings shortcut
    invoke-static {p0}, Lcom/tiktoksoon/modsettings/ModSettingsLauncher;->inject(Landroid/app/Activity;)V
'''
            # insert before last return-void in method
            rpos = method.rfind('    return-void')
            if rpos != -1:
                method2 = method[:rpos] + inject + method[rpos:]
                s = s[:start] + method2 + s[end:]
                write(target, s)
                print('[+] Hooked SettingContainerActivity')
            else:
                print('[!] No return-void found in onCreate')
        else:
            print('[!] onCreate not found')
    else:
        print('[*] Hook already present')
else:
    print('[!] SettingContainerActivity.smali not found at expected path')

# launcher helper
launcher = r'''.class public Lcom/tiktoksoon/modsettings/ModSettingsLauncher;
.super Ljava/lang/Object;
.source "ModSettingsLauncher.java"

# interfaces
.implements Landroid/view/View$OnClickListener;


# instance fields
.field final synthetic val$activity:Landroid/app/Activity;


# direct methods
.method public constructor <init>(Landroid/app/Activity;)V
    .locals 0
    iput-object p1, p0, Lcom/tiktoksoon/modsettings/ModSettingsLauncher;->val$activity:Landroid/app/Activity;
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    return-void
.end method

.method public static inject(Landroid/app/Activity;)V
    .locals 4
    :try_start_0
    new-instance v0, Landroid/widget/Button;
    invoke-direct {v0, p0}, Landroid/widget/Button;-><init>(Landroid/content/Context;)V
    const-string v1, "⚙ Настройки мода (TikTok Soon)"
    invoke-virtual {v0, v1}, Landroid/widget/Button;->setText(Ljava/lang/CharSequence;)V
    const v1, -0xdad9d6
    invoke-virtual {v0, v1}, Landroid/widget/Button;->setBackgroundColor(I)V
    const/4 v1, -0x1
    invoke-virtual {v0, v1}, Landroid/widget/Button;->setTextColor(I)V
    new-instance v1, Lcom/tiktoksoon/modsettings/ModSettingsLauncher;
    invoke-direct {v1, p0}, Lcom/tiktoksoon/modsettings/ModSettingsLauncher;-><init>(Landroid/app/Activity;)V
    invoke-virtual {v0, v1}, Landroid/widget/Button;->setOnClickListener(Landroid/view/View$OnClickListener;)V
    const v1, 0x1020002
    invoke-virtual {p0, v1}, Landroid/app/Activity;->findViewById(I)Landroid/view/View;
    move-result-object v1
    check-cast v1, Landroid/view/ViewGroup;
    if-eqz v1, :cond_end
    new-instance v2, Landroid/widget/FrameLayout$LayoutParams;
    const/4 v3, -0x2
    invoke-direct {v2, v3, v3}, Landroid/widget/FrameLayout$LayoutParams;-><init>(II)V
    const/16 v3, 0x50
    iput v3, v2, Landroid/widget/FrameLayout$LayoutParams;->gravity:I
    const/16 v3, 0x30
    iput v3, v2, Landroid/widget/FrameLayout$LayoutParams;->bottomMargin:I
    invoke-virtual {v1, v0, v2}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V
    :cond_end
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0
    goto :goto_done
    :catch_0
    :goto_done
    return-void
.end method


# virtual methods
.method public onClick(Landroid/view/View;)V
    .locals 3
    new-instance v0, Landroid/content/Intent;
    iget-object v1, p0, Lcom/tiktoksoon/modsettings/ModSettingsLauncher;->val$activity:Landroid/app/Activity;
    const-class v2, Lcom/tiktoksoon/modsettings/ModSettingsActivity;
    invoke-direct {v0, v1, v2}, Landroid/content/Intent;-><init>(Landroid/content/Context;Ljava/lang/Class;)V
    iget-object v1, p0, Lcom/tiktoksoon/modsettings/ModSettingsLauncher;->val$activity:Landroid/app/Activity;
    invoke-virtual {v1, v0}, Landroid/app/Activity;->startActivity(Landroid/content/Intent;)V
    return-void
.end method
'''
write(os.path.join(smali_base, 'ModSettingsLauncher.smali'), launcher)
print('[+] Launcher created')
print('[+] Done')
