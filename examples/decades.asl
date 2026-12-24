# 📅 日付と時刻の判定・計算・変換を試す（Phase 116：日付と時刻の拡充 9）

# 四半期の初め・終わりか、うるう日か
say is_first_day_of_quarter("2026-10-01 13:05:09");
say is_last_day_of_quarter("2026-12-31");
say is_leap_day("2028-02-29");
say is_leap_day("2026-02-28");

# 年代を足す、年代の差
say add_decades("2026-12-23", 1);
say add_decades("2028-02-29 13:05:09", 1);
say decades_between("2026-12-23", "2056-12-23");

# 年度の四半期の日数・残り日数・営業日と週末の日数
say days_in_fiscal_quarter("2026-12-23");
say days_remaining_in_fiscal_quarter("2026-12-23");
say business_days_in_fiscal_quarter("2026-12-23");
say weekend_days_in_fiscal_quarter("2026-12-23");

# 半期と年度の曜日の数
say weekday_count_in_half_year("2026-12-23", 4);
say weekday_count_in_fiscal_year("2026-12-23", 4);

# 年度の半期の初めと終わり
say start_of_fiscal_half_year("2027-02-15");
say end_of_fiscal_half_year("2027-02-15 13:05:09");

# 形の違う入力は try / rescue で受け止められる
try {
  say weekday_count_in_fiscal_year("2026-12-23", 8);
} rescue problem {
  say "曜日番号は 1 から 7 です";
}
