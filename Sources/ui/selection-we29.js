/* The 2.9 playlist strip passes the entry object. Find its actual row,
 * including duplicate wallpapers. Check again after permission prompts. */
function resumeEligible(p) {
    var s = p && p.settings;
    return s && s.rememberposition === true && s.beginfirst === true &&
           s.mode === "timer" && s.order === "sorted";
}
function applyResumePlaylistEntry(wp, selection) {
    var m = selection.monitor, p = m.playlist;
    if (D.selectedMonitor !== m || m.location !== selection.location ||
        p !== selection.playlist || !resumeEligible(p) ||
        p.items[selection.index] !== selection.entry || selection.entry.wallpaper !== wp ||
        wp.status !== "installed") return;
    var payload = lt(p);
    payload.resumeposition = selection.index + 1;
    var selected = D.wallpaperConfig.selectedwallpapers[m.location] || {};
    selected.file = wp.file;
    D.wallpaperConfig.selectedwallpapers[m.location] = selected;
    D.currentSelection = m.wallpaper = wp;
    return L.callDeferred("browseWallpaperObject", "selectPlaylist", payload, m.location);
}
D.callbackPlaylistEntrySelected = function(entry) {
    if (!entry || !entry.wallpaper) return;
    var m = D.selectedMonitor, p = m && m.playlist;
    if (resumeEligible(p) && p.items) {
        var index = p.items.indexOf(entry);
        if (index >= 0 && index < 32768)
            return D.callbackWallpaperSelected(entry.wallpaper, {
                monitor:m, location:m.location, playlist:p, entry:entry, index:index
            });
        return;
    }
    return D.callbackWallpaperSelected(entry.wallpaper);
};
