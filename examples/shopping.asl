# コマンドライン引数のレッスン：買い物メモ
# asl run examples/shopping.asl 卵 牛乳 のように実行する
add items = args();

if count(items) == 0 {
  say "買い物メモは空です";
  say "例: asl run examples/shopping.asl 卵 牛乳";
} else {
  say "買うものは" + text(count(items)) + "つです";
  add index = 0;
  while index < count(items) {
    say items[index];
    index = index + 1;
  }
  say join(items, "と");
}
