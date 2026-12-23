# 📅 週の予定を立てる（Phase 39：日付と時刻の拡充 2）
add party = date(2026, 12, 23);
say date_text(party);
say weekday_short(party);
say is_weekday(party);
say is_weekday(date(2026, 12, 26));

# 年の中の位置
say day_of_year(party);
say week_of_year(party);
say quarter(party);

# 週（月曜始まり）と年の初め・終わり
say start_of_week(party);
say end_of_week(party);
say start_of_year(party);
say end_of_year(party);

# 期間の長さ
add start = datetime(2026, 12, 23, 18, 0, 0);
say minutes_between(start, add_minutes(start, 90));
say hours_between(start, add_hours(start, 26));
say weeks_between(date(2026, 12, 1), party);
say duration_text(seconds_between(start, add_minutes(start, 90)));

# 土日を除く営業日
say add_business_days(date(2026, 12, 25), 1);
say business_days_between(date(2026, 12, 25), date(2026, 12, 28));

# 範囲を超える計算は、try / rescue で受け止められる
try {
  say end_of_week(date(9999, 12, 31));
} rescue problem {
  say "その先は数えられません";
}
