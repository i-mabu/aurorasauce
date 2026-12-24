# 📅 日付と時刻の判定・計算・変換を試す（Phase 105：日付と時刻の拡充 8）

# 年の初め・終わりか、同じ時刻か
say is_first_day_of_year("2026-01-01 13:05:09");
say is_last_day_of_year("2026-12-31");
say is_same_time("2026-12-23 13:05:09", "2027-01-01 13:05:09");
say is_same_time("2026-12-23", "2026-12-24 00:00:00");

# 半期を足す、半期の差、週の残り日数
say add_half_years("2026-01-31", 1);
say add_half_years("2026-12-23 13:05:09", -2);
say half_years_between("2026-01-31", "2027-01-31");
say days_remaining_in_week("2026-12-24");

# 半期・年度の営業日と週末の日数、四半期の曜日の数
say business_days_in_half_year("2026-12-23");
say weekend_days_in_half_year("2026-12-23");
say business_days_in_fiscal_year("2026-12-23");
say weekend_days_in_fiscal_year("2026-12-23");
say weekday_count_in_quarter("2026-12-23", 4);

# 年度の四半期の初めと終わり
say start_of_fiscal_quarter("2027-02-15");
say end_of_fiscal_quarter("2027-02-15 13:05:09");

# 形の違う入力は try / rescue で受け止められる
try {
  say weekday_count_in_quarter("2026-12-23", 8);
} rescue problem {
  say "曜日番号は 1 から 7 です";
}
