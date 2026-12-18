#ifndef PLAYLIST_RESUME_STARTUP_H
#define PLAYLIST_RESUME_STARTUP_H

/* Mode zero in the flag field is reserved for v1.0.x settings without a
 * slider. The seven explicit positions -1..5 use codes 1..7. The row-click
 * marker and index occupy bit 8 and bits 16..31 respectively. */
#define STARTUP_CODE(flags) (((flags) >> 9) & 7u)
#define STARTUP_NEXT 0x1000u
#define STARTUP_OPTIONS 0x1e00u

typedef struct {
    unsigned intro_count;
    unsigned resume_index;
} StartupPlan;

/* last is one-based, or zero when no position is known. The returned index
 * is zero-based, ready for the engine's regular sorted selector. */
static StartupPlan startup_plan(unsigned flags, unsigned last, unsigned count) {
    StartupPlan plan = {0, 0};
    if (count < 2) return plan;
    unsigned code = STARTUP_CODE(flags);
    unsigned intro = code > 2 ? code - 2 : 0;
    plan.intro_count = intro < count ? intro : count - 1;
    if (!last || last > count) {
        plan.resume_index = plan.intro_count;
    } else {
        unsigned skip = code == 1 || (code > 2 && (flags & STARTUP_NEXT));
        plan.resume_index = skip ? (last == count ? 0 : last) : last - 1;
        if (plan.resume_index + 1 == plan.intro_count) {
            /* The last intro already displayed the requested wallpaper. */
            plan.resume_index = plan.intro_count;
        }
    }
    return plan;
}
#endif
