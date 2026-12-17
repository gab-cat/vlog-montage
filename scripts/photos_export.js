// Export originals from Photos by id.
//   osascript -l JavaScript photos_export.js <out_dir> <id> [<id> ...]
// usingOriginals keeps the camera file (10-bit HEVC, rotation tag and all).
function run(argv) {
  const out = argv[0], ids = argv.slice(1);
  const P = Application("Photos");
  const items = ids.map(id => P.mediaItems.byId(id));
  P.export(items, { to: Path(out), usingOriginals: true });
  return "exported " + ids.length + " to " + out;
}
