# 型の確認のレッスン：材料の種類を確かめる
# type_of(値) で型名、is_number(値) などで型を確かめられる
say type_of(2);
say type_of(2.5);
say type_of("卵");
say type_of(true);
say type_of(["卵", "牛乳"]);
say type_of({"卵": 2});
say is_number(2);
say is_number(true);
say is_text("卵");
say is_boolean(false);
say is_list([]);
say is_dict({});
say is_integer(2.0);
say is_decimal(2.5);
add answer = ask "卵は何個？ ";
if is_number(answer) {
  say "そのまま計算できます";
} else {
  say "数に直してから計算します";
  say number(answer) + 1;
}
