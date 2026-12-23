# ファイル操作の拡充2のレッスン：買い物日誌を行ごとに書く
make_folder("journal");
add path = join_path("journal", "shopping.txt");
say path;
write_lines(path, ["卵", "牛乳"]);
append_line(path, "小麦粉");
append_lines(path, ["砂糖", ""]);
say read_lines(path);
say count(read_lines(path));
say path_name(path);
say path_folder(path);
say path_extension(path);
say path_stem(path);
say is_absolute_path(path);
