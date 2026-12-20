#ifndef PLAYLIST_RESUME_INSTALLER_LANGUAGE_H
#define PLAYLIST_RESUME_INSTALLER_LANGUAGE_H
#include <stddef.h>

/* Stable IDs shared with tools/patch_catalog.py. */
typedef enum { PR_GERMAN, PR_ENGLISH, PR_JAPANESE, PR_CHINESE, PR_POLISH, PR_RUSSIAN,
               PR_LANGUAGE_COUNT } PrLanguage;
/* Match the Windows UI language when supported. Fall back to English. */
PrLanguage pr_default_language(unsigned windows_language_id);
/* Messages remain canonical German inside the unchanged installation core.
 * Translates exact text or documented message prefixes, preserving path tails.
 * Unknown text (e.g. filenames) passes through. No allocation or global state. */
int pr_localize(PrLanguage,const char *source,char *out,size_t capacity);
#endif
