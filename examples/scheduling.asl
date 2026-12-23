# 📅 時刻・年度・残り日数を試す（Phase 72：日付と時刻の拡充 5）

# 時刻の形の判定と抽出
say is_valid_time("13:05");
say is_valid_time("24:00");
say time_of_day("2026-12-23 13:05:09");
say seconds_since_midnight("2026-12-23 13:05:09");

# 同月・同年の判定と半期
say is_same_month("2026-12-01", "2026-12-31");
say is_same_year("2026-12-31", "2027-01-01");
say half_year("2026-12-23");

# 年度の初めと終わり（4 月始まり）
say start_of_fiscal_year("2027-02-01");
say end_of_fiscal_year("2027-02-01");

# 月の曜日と営業日の数（2026 年 12 月）
say weekday_count_in_month(2026, 12, 3);
say business_days_in_month(2026, 12);

# 月・年の残り日数と ISO 週表記
say days_remaining_in_month("2026-12-23");
say days_remaining_in_year("2026-12-23");
say iso_week_text("2027-01-01");

# 形の違う入力は try / rescue で受け止められる
try {
  say weekday_count_in_month(2026, 12, 8);
} rescue problem {
  say "曜日番号は月曜が 1、日曜が 7 です";
}
