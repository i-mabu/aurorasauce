# 🛟 味見の失敗を受け止める（try / rescue）
recipe divide(a, b) {
  serve a / b;
}

try {
  say divide(10, 0);
} rescue error {
  say "分けられませんでした";
  say error;
}

say "続きをどうぞ";
