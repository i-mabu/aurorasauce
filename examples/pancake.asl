# レシピのレッスン
add flour = 200;
add eggs = 2;

recipe pancake(flour, eggs) {
  add total = flour + eggs * 50;
  if total > 250 {
    say "生地たっぷり！";
  } else {
    say "生地少なめ";
  }
  repeat 3 {
    say "かき混ぜる";
  }
  serve total;
}

say pancake(flour, eggs);

recipe greet(name) {
  say "こんにちは、" + name;
}

greet("オーロラ");
