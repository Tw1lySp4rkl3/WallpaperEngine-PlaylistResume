/* Standalone preview and the playlist settings dialog use this same model.
 * Only the mode and the optional skip-after-intro flag are saved. */
function resumeStartup(mode, skip, position, size) {
    var count = Number.isInteger(size) && size > 0 ? size : 0;
    var last = Number.isInteger(position) && position > 0 && position <= count ? position : 0;
    var value = Number.isInteger(mode) && mode >= -1 && mode <= 5 ? mode : 1;
    var next = value === -1 || (value > 0 && skip === true);
    var intro = Math.max(0, Math.min(value, count - 1));
    var requested = !count ? 0 : last ? (last - 1 + Number(next)) % count + 1 : intro + 1;
    var target = intro && requested === intro ? intro + 1 : requested;
    var list = [];
    for (var n = 1; n <= intro; n++) list.push(n);
    if (count) {
        var regular = count === 1 ? 1 : Math.max(2, 4 - intro);
        for (var j = 0; j < regular; j++) list.push((target - 1 + j) % count + 1);
    }
    return {mode:value, next:next, intro:intro, requested:requested, target:target, list:list};
}
