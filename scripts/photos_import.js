// Import a finished video into the Photos library.
//   osascript -l JavaScript photos_import.js <absolute_path_to_mp4>
// Prints the new item's id, filename and size so the import can be confirmed.
function run(argv) {
  const P = Application("Photos");
  const items = P.import([Path(argv[0])], { skipCheckDuplicates: true });
  return items.map(i => [i.id(), i.filename(), i.width() + "x" + i.height()].join(" | ")).join("\n");
}
