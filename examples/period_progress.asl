# 📅 年代・世紀・千年紀の進み具合を試す
# （Phase 168：日付と時刻の拡充 15）

# 年代・世紀・千年紀で過ぎた日数
say days_elapsed_in_decade("2026-12-23");
say days_elapsed_in_century("2026-12-23");
say days_elapsed_in_millennium("2026-12-23");

# 年代・世紀・千年紀で過ぎた月数
say months_elapsed_in_decade("2026-12-23");
say months_elapsed_in_century("2026-12-23");
say months_elapsed_in_millennium("2026-12-23");

# 年代・世紀・千年紀の残り月数
say months_remaining_in_decade("2026-12-23");
say months_remaining_in_century("2026-12-23");
say months_remaining_in_millennium("2026-12-23");

# 年代・世紀・千年紀の平年の数
say common_years_in_decade("2026-12-23");
say common_years_in_century("2026-12-23");
say common_years_in_millennium("2026-12-23");

# 年代・世紀・千年紀の最初のうるう年
say first_leap_year_in_decade("2026-12-23");
say first_leap_year_in_century("2026-12-23");
say first_leap_year_in_millennium("2026-12-23");

# 形の違う入力は try / rescue で受け止められる
try {
  say days_elapsed_in_decade("あした");
} rescue problem {
  say "日付の形で書いてください";
}
