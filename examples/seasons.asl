# 📅 暦・期間・表示を試す（Phase 61：日付と時刻の拡充 4）

# 月カレンダーと年の日数
say month_calendar(2026, 12);
say days_in_year("2024-06-01");
say days_in_year("2026-06-01");

# 前後の曜日（2026-12-23 は水曜日）
say next_weekday("2026-12-23", 1);
say prev_weekday("2026-12-23", 5);

# 年度（4 月始まり）
say fiscal_year("2026-12-23");
say fiscal_year("2027-02-01");
say fiscal_quarter("2027-02-01");

# 元号・干支・星座・季節
say japanese_era("2026-12-23");
say japanese_era("2019-05-01");
say eto("2026-12-23");
say zodiac_sign("2026-12-23");
say season("2026-12-23");

# 相対的な日の言い方
say relative_day_text("2026-12-24", "2026-12-23");
say relative_day_text("2026-12-20", "2026-12-23");

# 期間の重なりと月の並び
say overlap_days("2026-12-20", "2026-12-25", "2026-12-23", "2026-12-31");
say month_range("2026-11-15", "2027-02-01");

# 形の違う入力は try / rescue で受け止められる
try {
  say japanese_era("1868-09-07");
} rescue problem {
  say "明治より前は元号で書けません";
}
