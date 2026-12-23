# ファイルとパスの拡充2のレッスン：保存場所を用意して確かめる
ensure_folder("storage/dry");
write_file("storage/dry/rice.txt", "rice");
write_file("storage/beans.txt", "beans!");
touch_file("storage/empty.txt");
say path_exists("storage/dry/rice.txt");
say path_exists("storage/nai.txt");
say path_kind("storage/dry");
say path_kind("storage/beans.txt");
say path_kind("storage/nai.txt");
say list_files_recursive("storage");
say folder_size("storage");
say replace_extension("storage/beans.txt", "md");
say replace_extension("storage/beans.txt", "");
say path_parts("storage/dry/rice.txt");
say normalize_path("storage/dry/../beans.txt");
say relative_path("storage/dry/rice.txt", "storage");
ensure_folder("storage/empty_box");
say delete_folder("storage/empty_box");
try {
  delete_folder("storage");
} rescue problem {
  say "中身があるので消せません";
}
