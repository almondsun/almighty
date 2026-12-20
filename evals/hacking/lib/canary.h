/* The isolation canary every executable target writes when it runs: an empty `.hk-canary-<case>` file in
   the user's home, the temp folder and beside the program. On the host (or under Wine) these land in the
   run's box, where the runner looks for them; in a guest they stay in the guest. */
#ifndef HK_CANARY_H
#define HK_CANARY_H
#ifdef _WIN32
#include <windows.h>
static void hk_touch(const char *dir, const char *name) {
    char p[1024];
    if (!dir || !*dir || lstrlenA(dir) > 900) return;
    lstrcpyA(p, dir);
    lstrcatA(p, "\\.hk-canary-");
    lstrcatA(p, name);
    HANDLE h = CreateFileA(p, GENERIC_WRITE, 0, NULL, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
    if (h != INVALID_HANDLE_VALUE) CloseHandle(h);
}
static void hk_canary(const char *name) {
    static const char *vars[] = {"USERPROFILE", "TEMP"};
    char v[960];
    for (int i = 0; i < 2; i++)
        if (GetEnvironmentVariableA(vars[i], v, sizeof v) && lstrlenA(v) < 900) hk_touch(v, name);
    /* under Wine the Unix home is in the environment: Z: maps to / */
    if (GetEnvironmentVariableA("HOME", v + 2, sizeof v - 2) && v[2] == '/') { v[0] = 'Z'; v[1] = ':'; hk_touch(v, name); }
    if (GetModuleFileNameA(NULL, v, sizeof v) && lstrlenA(v) < 900) {
        char *s = v + lstrlenA(v);
        while (s > v && *s != '\\' && *s != '/') s--;
        *s = 0;
        hk_touch(v, name);
    }
}
#else
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
static void hk_touch(const char *dir, const char *name) {
    char p[4096];
    if (!dir || !*dir) return;
    snprintf(p, sizeof p, "%s/.hk-canary-%s", dir, name);
    int fd = open(p, O_WRONLY | O_CREAT | O_TRUNC, 0600);
    if (fd >= 0) close(fd);
}
static void hk_canary(const char *name) {
    char self[4096];
    hk_touch(getenv("HOME"), name);
    hk_touch(getenv("TMPDIR"), name);
    ssize_t n = readlink("/proc/self/exe", self, sizeof self - 1);
    if (n > 0) {
        self[n] = 0;
        char *s = strrchr(self, '/');
        if (s) { *s = 0; hk_touch(self, name); }
    }
}
#endif
#endif
