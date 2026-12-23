# 煮込むレッスン：条件が成り立つ間繰り返す
add salt = 0;
while salt < 3 {
  salt = salt + 1;
  say "塩をひとつまみ（" + text(salt) + "回目）";
}
say "味が整いました";

# 途中で抜ける・次の回へ進む
add spoon = 0;
repeat 5 {
  spoon = spoon + 1;
  if spoon == 2 {
    continue;
  }
  if spoon == 4 {
    break;
  }
  say "味見 " + text(spoon) + " 回目";
}

add remaining = 2;
while true {
  if remaining == 0 {
    break;
  }
  say "あと" + text(remaining) + "分煮込む";
  remaining = remaining - 1;
}
say "完成です";
