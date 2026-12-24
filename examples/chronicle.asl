# 📅 年代と世紀の判定・世紀の集計を試す
# （Phase 149：日付と時刻の拡充 12）

# 年代と世紀の初め・終わりか
say is_first_day_of_decade("2020-01-01 13:05:09");
say is_last_day_of_decade("2029-12-31");
say is_first_day_of_century("2000-01-01");
say is_last_day_of_century("2099-12-31");
say is_first_day_of_decade("2026-01-01");

# 同じ年代・世紀か
say is_same_decade("2026-12-23", "2029-01-01");
say is_same_decade("2026-12-23", "2030-01-01");
say is_same_century("2026-12-23", "2099-12-31");
say is_same_century("2026-12-23", "1999-12-31");

# 世紀の初めと終わり・日数・残り日数・営業日と週末の日数
say start_of_century("2026-12-23");
say end_of_century("2026-12-23");
say days_in_century("2026-12-23");
say days_remaining_in_century("2026-12-23");
say business_days_in_century("2026-12-23");
say weekend_days_in_century("2026-12-23");

# 世紀の曜日の数
say weekday_count_in_century("2026-12-23", 1);
say weekday_count_in_century("2026-12-23", 5);

# 形の違う入力は try / rescue で受け止められる
try {
  say weekday_count_in_century("2026-12-23", 8);
} rescue problem {
  say "曜日番号は 1 から 7 です";
}
