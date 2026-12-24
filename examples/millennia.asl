# 📅 半期と週の判定・千年紀の計算・年代の集計を試す
# （Phase 138：日付と時刻の拡充 11）

# 半期と週の初め・終わりか
say is_first_day_of_half_year("2026-07-01 13:05:09");
say is_last_day_of_half_year("2026-06-30");
say is_last_day_of_half_year("2026-12-31");
say is_first_day_of_week("2026-12-21");
say is_last_day_of_week("2026-12-27");
say is_first_day_of_week("2026-12-23");

# 千年紀を足す、千年紀の差
say add_millennia("2026-12-23", 1);
say add_millennia("2028-02-29 13:05:09", 1);
say millennia_between("2026-12-23", "5026-12-23");

# 年代の初めと終わり・日数・残り日数・営業日と週末の日数
say start_of_decade("2026-12-23");
say end_of_decade("2026-12-23");
say days_in_decade("2026-12-23");
say days_remaining_in_decade("2026-12-23");
say business_days_in_decade("2026-12-23");
say weekend_days_in_decade("2026-12-23");

# 年代の曜日の数
say weekday_count_in_decade("2026-12-23", 1);
say weekday_count_in_decade("2026-12-23", 2);

# 形の違う入力は try / rescue で受け止められる
try {
  say weekday_count_in_decade("2026-12-23", 8);
} rescue problem {
  say "曜日番号は 1 から 7 です";
}
