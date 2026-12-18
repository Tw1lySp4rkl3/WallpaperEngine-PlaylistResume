/* The host's modal edits a private settings copy. Keep the example position
 * outside that copy, including when the user confirms the preview. */
function resumeDialog(scope, items, language, defer, doc) {
    var de = /^de(?:[-_]|$)/i.test(language || '');
    var count = items ? items.length : 0;
    var settings = scope.settings;
    var dialog = scope.resume = {
        visible:false, count:count, last:Math.min(count, 8), ticks:[-1, 0, 1, 2, 3, 4, 5],
        label:de ? {
            open:'Startverhalten konfigurieren …', title:'Nach dem Neustart', example:'Beispiel · Zuletzt lief',
            next:'Nächstes Bild', last:'Letztes Bild', off:'Deaktivieren', cancel:'Abbrechen', save:'Übernehmen',
            intro:'Startverhalten', single:'Ein Bild in der Playlist', empty:'Die Playlist ist leer.',
            hint:'−1 überspringt das letzte Bild. 0 zeigt es erneut. Mit 1 bis 5 legst du fest, wie viele Startbilder zuerst laufen.',
            on:'Aktiv', inactive:'Aus', preview:'Vorschau', prev:'Vorheriges Beispielbild', more:'Nächstes Beispielbild'
        } : {
            open:'Configure startup …', title:'After restarting', example:'Example · Last shown',
            next:'Next wallpaper',last:'Last wallpaper',off:'Disable',cancel:'Cancel',save:'Apply',
            intro:'Startup mode', single:'One wallpaper in this playlist', empty:'This playlist is empty.',
            hint:'−1 skips the last wallpaper. 0 replays it. Choose 1 to 5 to play that many startup wallpapers first.',
            on:'On', inactive:'Off', preview:'Preview', prev:'Previous example', more:'Next example'
        }
    };
    dialog.update = function(value, skip) {
        var plan = resumeStartup(value, skip, dialog.last, count);
        dialog.mode = plan.mode;
        dialog.next = plan.next;
        dialog.frames = plan.list.map(function(number, index) {
            var entry = items[number - 1], wp = entry && entry.wallpaper;
            return {number:number, resume:index === plan.intro, thumb:wp && (wp.previewsmall || wp.preview)};
        });
        dialog.caption = count < 2 ? (count ? dialog.label.single : dialog.label.empty)
                                  : plan.list.join(' → ');
    };
    dialog.pick = function(value) {
        dialog.update(Number(value), value > 0 && dialog.explicitNext);
    };
    dialog.follow = function(next) {
        dialog.explicitNext = next;
        dialog.update(dialog.mode > 0 ? dialog.mode : (next ? -1 : 0), next);
    };
    dialog.move = function(step) {
        if (!count) return;
        dialog.last = (dialog.last - 1 + step + count) % count + 1;
        dialog.update(dialog.mode, dialog.next);
    };
    function focus(id) {
        if (defer && doc) defer(function() {
            var control = doc.getElementById(id);
            if (control) control.focus();
        });
    }
    dialog.open = function() {
        dialog.explicitNext = settings.resumenext === true;
        dialog.update(settings.resumestart, dialog.explicitNext);
        dialog.visible = true;
        focus('resumeStart');
    };
    dialog.cancel = function() {
        dialog.visible = false;
        focus('resumeConfigure');
    };
    dialog.apply = function(enabled) {
        if (enabled && (settings.mode !== 'timer' || settings.order !== 'sorted' || !count)) return;
        settings.rememberposition = enabled;
        if (enabled) {
            settings.beginfirst = true;
            settings.playintro = false;
            settings.resumestart = dialog.mode;
            settings.resumenext = dialog.mode > 0 && dialog.next;
        }
        dialog.cancel();
    };
}
