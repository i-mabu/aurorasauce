# エラー処理のレッスン：失敗したら代わりを用意する
add eggs = 0;
try {
  eggs = number(ask "卵は何個？ ");
} rescue problem {
  say "数にできなかったので、2個にします";
  say problem;
  eggs = 2;
}
say "卵は" + text(eggs) + "個です";

recipe divide(total, people) {
  serve total / people;
}

try {
  say divide(10, 0);
} rescue {
  say "0人では分けられません";
}
say "最後まで作れました";
