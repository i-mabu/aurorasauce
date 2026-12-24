# 📅 年度と年度の半期の判定・世紀の計算・集計・変換を試す
# （Phase 127：日付と時刻の拡充 10）

# 年度と年度の半期の初め・終わりか
say is_first_day_of_fiscal_year("2026-04-01 13:05:09");
say is_last_day_of_fiscal_year("2027-03-31");
say is_first_day_of_fiscal_half_year("2026-10-01");
say is_last_day_of_fiscal_half_year("2026-09-30");
say is_last_day_of_fiscal_half_year("2026-12-31");

# 世紀を足す、世紀の差
say add_centuries("2026-12-23", 1);
say add_centuries("2028-02-29 13:05:09", 1);
say centuries_between("2026-12-23", "2326-12-23");

# 年度の半期の日数・残り日数・営業日と週末の日数
say days_in_fiscal_half_year("2026-12-23");
say days_remaining_in_fiscal_half_year("2026-12-23");
say business_days_in_fiscal_half_year("2026-12-23");
say weekend_days_in_fiscal_half_year("2026-12-23");

# 年度の四半期と半期の曜日の数、年度の半期の番号
say weekday_count_in_fiscal_quarter("2026-12-23", 4);
say weekday_count_in_fiscal_half_year("2026-05-15", 3);
say fiscal_half_year("2026-05-15");
say fiscal_half_year("2027-02-15");

# 形の違う入力は try / rescue で受け止められる
try {
  say weekday_count_in_fiscal_half_year("2026-12-23", 8);
} rescue problem {
  say "曜日番号は 1 から 7 です";
}
