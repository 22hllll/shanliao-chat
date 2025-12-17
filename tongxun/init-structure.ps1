# 一键生成项目结构（PowerShell）
$dirs = @(
  'public',
  'src\assets',
  'src\components',
  'src\views',
  'src\router',
  'src\store',
  'src\services',
  'src\utils',
  'src\styles'
)

$files = @(
  'src\components\LoginRegister.vue',
  'src\components\ChatWindow.vue',
  'src\components\MessageItem.vue',
  'src\components\AudioRecorder.vue',
  'src\views\HomeView.vue',
  'src\views\LoginView.vue',
  'src\views\RegisterView.vue',
  'src\router\index.js',
  'src\store\user.js',
  'src\services\auth.js',
  'src\services\chat.js',
  'src\utils\format.js',
  'src\styles\variables.css',
  'src\App.vue',
  'src\main.js',
  '.env',
  'vite.config.js',
  'package.json'
)

Write-Host 'Creating dir...'
foreach ($d in $dirs) {
  New-Item -ItemType Directory -Force -Path $d | Out-Null
}

Write-Host 'Creating file...'
foreach ($f in $files) {
  if (-not (Test-Path $f)) {
    New-Item -ItemType File -Path $f | Out-Null
  }
}

Write-Host 'Finished!'
