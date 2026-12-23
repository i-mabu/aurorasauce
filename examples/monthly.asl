# 📅 月ごとの予定を立てる（Phase 31：日時の拡充）
add start = date(2026, 1, 31);
say format_date(start, "開始は YYYY年MM月DD日（W）");
say add_months(start, 1);
say add_months(start, 12);
say add_years(start, 1);
say add_weeks(start, 2);

# 月の初めと終わり、その月の日数
say start_of_month(start);
say end_of_month(date(2026, 2, 10));
say days_in_month(date(2024, 2, 1));
say is_leap_year(date(2024, 2, 1));

# 曜日番号（月曜が 1）と週末かどうか
say weekday_number(date(2026, 12, 23));
say is_weekend(date(2026, 12, 26));

# まるごとの月・年の差
say months_between(date(2026, 1, 31), date(2026, 2, 28));
say years_between(date(2024, 2, 29), date(2025, 2, 28));

# 範囲を超える加算は、try / rescue で受け止められる
try {
  say add_years(date(9999, 1, 1), 1);
} rescue problem {
  say "その先は数えられません";
}
