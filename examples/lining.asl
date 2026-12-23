# 🧺 リストの変換・分割・検索を試す（Phase 58：リストの拡充 4）
add shelf = ["りんご", "りんご", "みかん", "りんご"];

# 隣り合う重複の圧縮と、同じ値の連続の数え上げ
say dedupe_adjacent(shelf);
say runs_of(shelf);

# 区切りの値で分ける（空の組も残る）
say split_by_value(["a", "-", "b", "-", "c"], "-");

# 値が現れる位置をすべて探す
say indices_of(shelf, "りんご");

# 先頭・末尾の一致と、リスト同士の共通部分
say starts_with_list(shelf, ["りんご", "りんご"]);
say ends_with_list(shelf, ["みかん", "りんご"]);
say common_prefix([[1, 2, 3], [1, 2, 4]]);
say common_suffix([[1, 2, 3], [4, 2, 3]]);

# 位置の要素を先頭・末尾へ移す
say move_to_front(shelf, 2);
say move_to_back(shelf, 0);

# 並んだリストへの挿入と、並びの確認
say insert_sorted([1, 3, 5], 4);
say is_sorted_list([1, 3, 3, 5]);
say is_sorted_list([5, 3, 1], "desc");

# 2 個ずつの組に分ける（最後は 1 個だけ）
say pair_up(["a", "b", "c", "d", "e"]);

# 形の違う入力は try / rescue で受け止められる
try {
  say insert_sorted([3, 1], 2);
} rescue problem {
  say "並んでいないリストには挿入できません";
}
