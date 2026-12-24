# 🎲 分布と勝ち抜きを試す（Phase 155：乱数の拡充 12）

seed(42);

# 円周上の角度と、確率そのものを引く分布
say random_circular_uniform();
say random_beta_geometric(2, 5);
say random_exponential_logarithmic(0.5, 2);

# 世代を重ねる個体数と、件数ぶんの金額の合計
say random_galton_watson(2, 3);
say random_compound_poisson(3, 10);

# 整数へ丸めた正規分布と、0 が多い個数
say random_rounded_normal(10, 2);
say random_delaporte(2, 3, 0.5);
say random_zero_inflated_negative_binomial(0.3, 3, 0.5);

# 塊の中だけの並び替え
add cards = [1, 2, 3, 4, 5, 6];
say random_shuffle_blocks(cards, 3);
say random_reverse_blocks(cards, 2);
say random_rotate_blocks(cards, 3);
say random_shuffle_triples(cards);

# 勝ち抜きの優勝
say random_knockout(["あ", "い", "う", "え", "お"]);

# 空のリストからは優勝を選べない
try {
  say random_knockout([]);
} rescue {
  say "空のリストからは選べません";
}
