# 📅 暦で確かめる（Phase 50：日付と時刻の拡充 3）
add party = date(2026, 12, 23);
say is_valid_date(party);
say is_valid_date("2026-02-30");
say is_valid_datetime(datetime(2026, 12, 23, 18, 0, 0));
say is_valid_datetime(party);

# 前後と同日
say is_before(date(2026, 12, 23), party);
say is_after(party, date(2026, 12, 23));
say is_same_day(party, datetime(2026, 12, 23, 18, 0, 0));

# 範囲の判定と寄せ
say is_between_dates(party, date(2026, 12, 1), date(2026, 12, 31));
say clamp_date(date(2027, 1, 5), date(2026, 12, 1), date(2026, 12, 31));
say date_range(date(2026, 12, 23), date(2026, 12, 25));

# 第何曜日と四半期
say nth_weekday_of_month(2026, 12, 3, 4);
say nth_weekday_of_month(2026, 12, 5, -1);
say start_of_quarter(party);
say end_of_quarter(party);

# 満年齢
say age_on(date(2000, 12, 23), party);
say age_on(date(2000, 12, 24), party);

# その月にない第 5 曜日は、try / rescue で受け止められる
try {
  say nth_weekday_of_month(2026, 2, 1, 5);
} rescue problem {
  say "その曜日はありません";
}
