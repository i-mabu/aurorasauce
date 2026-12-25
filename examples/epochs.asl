# 📅 千年紀の判定・千年紀の集計・始まる年を試す
# （Phase 160：日付と時刻の拡充 13）

# 千年紀の初め・終わりか
say is_first_day_of_millennium("2000-01-01 13:05:09");
say is_last_day_of_millennium("2999-12-31");
say is_first_day_of_millennium("2026-01-01");

# 同じ千年紀か
say is_same_millennium("2026-12-23", "2999-12-31");
say is_same_millennium("2026-12-23", "1999-12-31");

# 千年紀の初めと終わり・日数・残り日数・営業日と週末の日数
say start_of_millennium("2026-12-23");
say end_of_millennium("2026-12-23");
say days_in_millennium("2026-12-23");
say days_remaining_in_millennium("2026-12-23");
say business_days_in_millennium("2026-12-23");
say weekend_days_in_millennium("2026-12-23");

# 千年紀の曜日の数
say weekday_count_in_millennium("2026-12-23", 1);
say weekday_count_in_millennium("2026-12-23", 5);

# 年代・世紀・千年紀の始まる年
say decade_start_year("2026-12-23");
say century_start_year("2026-12-23");
say millennium_start_year("2026-12-23");

# 形の違う入力は try / rescue で受け止められる
try {
  say weekday_count_in_millennium("2026-12-23", 8);
} rescue problem {
  say "曜日番号は 1 から 7 です";
}
