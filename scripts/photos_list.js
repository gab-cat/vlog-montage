// List videos in the Photos library from the last N days (default 14), oldest first.
//   osascript -l JavaScript photos_list.js [days]
// Prints: ISO date | filename | Photos id | WxH. Reads properties in bulk, so it is fast
// even on a large library. The library folder itself is locked against direct reads.
function run(argv) {
  const days = Number(argv[0] || 14);
  const P = Application("Photos");
  const items = P.mediaItems;
  const ids = items.id(), names = items.filename(), dates = items.date();
  const ws = items.width(), hs = items.height();
  const cutoff = new Date(Date.now() - days * 864e5);
  const out = [];
  for (let i = 0; i < ids.length; i++) {
    if (dates[i] && dates[i] > cutoff && /\.(mov|mp4|m4v)$/i.test(names[i])) {
      out.push([dates[i].toISOString(), names[i], ids[i], ws[i] + "x" + hs[i]].join(" | "));
    }
  }
  return out.sort().join("\n");
}
