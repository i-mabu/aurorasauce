# 📅 年代・世紀・千年紀の終わる年・何年目か・年数を試す
# （Phase 164：日付と時刻の拡充 14）

# 年代・世紀・千年紀の終わる年
say decade_end_year("2026-12-23");
say century_end_year("2026-12-23");
say millennium_end_year("2026-12-23");

# 年代・世紀・千年紀の何年目か
say year_in_decade("2026-12-23");
say year_in_century("2026-12-23");
say year_in_millennium("2026-12-23");

# 年代・世紀・千年紀で過ぎた年数
say years_elapsed_in_decade("2026-12-23");
say years_elapsed_in_century("2026-12-23");
say years_elapsed_in_millennium("2026-12-23");

# 年代・世紀・千年紀の残り年数
say years_remaining_in_decade("2026-12-23");
say years_remaining_in_century("2026-12-23");
say years_remaining_in_millennium("2026-12-23");

# 年代・世紀・千年紀のうるう年の数
say leap_years_in_decade("2026-12-23");
say leap_years_in_century("2026-12-23");
say leap_years_in_millennium("2026-12-23");

# 形の違う入力は try / rescue で受け止められる
try {
  say decade_end_year("あした");
} rescue problem {
  say "日付の形で書いてください";
}
