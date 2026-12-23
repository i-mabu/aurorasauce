# 📅 予定を立てる（Phase 11：日付・時刻の組み込み）
add party = date(2026, 12, 23);
say format_date(party, "YYYY年MM月DD日（W）");
say weekday(party);
add prep = add_days(party, -3);
say format_date(prep, "仕込みは MM/DD から");
say days_between(prep, party);
add start = datetime(2026, 12, 23, 18, 0, 0);
say format_date(start, "開始は HH:mm");
say format_date(add_hours(start, 2), "終了は HH:mm");
say seconds_between(start, add_minutes(start, 90));
