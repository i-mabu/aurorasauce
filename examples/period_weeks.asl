# 📅 年代・世紀・千年紀の月数と週数を試す
# （Phase 172：日付と時刻の拡充 16）

# 年代・世紀・千年紀の月数
say months_in_decade("2026-12-23");
say months_in_century("2026-12-23");
say months_in_millennium("2026-12-23");

# 年代・世紀・千年紀で過ぎた週数
say weeks_elapsed_in_decade("2026-12-23");
say weeks_elapsed_in_century("2026-12-23");
say weeks_elapsed_in_millennium("2026-12-23");

# 年代・世紀・千年紀の残り週数
say weeks_remaining_in_decade("2026-12-23");
say weeks_remaining_in_century("2026-12-23");
say weeks_remaining_in_millennium("2026-12-23");

# 年代・世紀・千年紀で過ぎた営業日
say business_days_elapsed_in_decade("2026-12-23");
say business_days_elapsed_in_century("2026-12-23");
say business_days_elapsed_in_millennium("2026-12-23");

# 年代・世紀・千年紀で過ぎた週末の日数
say weekend_days_elapsed_in_decade("2026-12-23");
say weekend_days_elapsed_in_century("2026-12-23");
say weekend_days_elapsed_in_millennium("2026-12-23");

# 形の違う入力は try / rescue で受け止められる
try {
  say months_in_decade("あした");
} rescue problem {
  say "日付の形で書いてください";
}
