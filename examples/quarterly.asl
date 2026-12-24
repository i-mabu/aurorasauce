# 📅 日付と時刻の判定・計算・変換を試す（Phase 94：日付と時刻の拡充 7）

# 同じ半期・年度の四半期か、月初め・月終わりか
say is_same_half_year("2026-07-01", "2026-12-23");
say is_same_fiscal_quarter("2026-04-01", "2026-06-30");
say is_first_day_of_month("2026-12-01");
say is_last_day_of_month("2024-02-29");

# 四半期を足す、四半期の差
say add_quarters("2026-01-31", 1);
say add_quarters("2026-12-23 13:05:09", -2);
say quarters_between("2026-01-31", "2026-10-31");

# 半期・年度の日数と半期の残り日数
say days_in_half_year("2024-02-29");
say days_remaining_in_half_year("2026-12-23");
say days_in_fiscal_year("2023-04-01");

# 四半期の営業日と週末の日数、年の曜日の数
say business_days_in_quarter("2026-12-23");
say weekend_days_in_quarter("2026-12-23");
say weekday_count_in_year(2026, 4);

# ISO 週から日付
say date_from_iso_week(2026, 1, 1);
say iso_week_text(date_from_iso_week(2020, 53, 7));

# 形の違う入力は try / rescue で受け止められる
try {
  say date_from_iso_week(2026, 54, 1);
} rescue problem {
  say "その ISO 週はありません";
}
