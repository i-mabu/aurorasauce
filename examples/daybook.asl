# 📅 日付と時刻の判定・変換・計算を試す（Phase 83：日付と時刻の拡充 6）

# 同じ週・四半期・年度か
say is_same_week("2026-12-21", "2026-12-27");
say is_same_quarter("2026-10-01", "2026-12-23");
say is_same_fiscal_year("2026-04-01", "2027-03-31");

# 半期の初めと終わり
say start_of_half_year("2026-12-23");
say end_of_half_year("2026-12-23");

# 四半期と年度の日数・残り日数
say days_in_quarter("2026-12-23");
say days_remaining_in_quarter("2026-12-23");
say days_remaining_in_fiscal_year("2026-12-23");

# 営業日と週末の日数
say business_days_in_year(2026);
say weekend_days_in_month(2026, 12);
say weekend_days_in_year(2026);

# 通日から日付、秒数から時刻
say date_from_day_of_year(2024, 60);
say time_from_seconds(47109);

# 形の違う入力は try / rescue で受け止められる
try {
  say time_from_seconds(86400);
} rescue problem {
  say "その秒数は時刻にできません";
}
