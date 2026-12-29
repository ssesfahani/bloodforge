#include <stdint.h>

#ifdef _WIN32

#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif
#ifndef UNICODE
#define UNICODE
#endif
#ifndef _UNICODE
#define _UNICODE
#endif

#include <windows.h>
#include <shellapi.h>
#include <stdbool.h>

#define BF_WM_TRAYICON (WM_APP + 42u)
#define BF_TRAY_UID    1u
#define BF_CMD_OPEN    1001u
#define BF_CMD_QUIT    1002u

static HWND            g_hwnd = NULL;
static WNDPROC         g_orig_wndproc = NULL;
static NOTIFYICONDATAW g_nid;
static bool            g_tray_enabled = false;
static bool            g_tray_icon_added = false;
static bool            g_hidden_in_tray = false;
static UINT            g_wm_taskbar_created = 0u;
static UINT            g_wm_activate = 0u;
static HICON           g_tray_icon = NULL;
static bool            g_tray_icon_owned = false;
static HANDLE          g_instance_mutex = NULL;

static UINT bf_activate_msg(void) {
    if (g_wm_activate == 0u) {
        g_wm_activate = RegisterWindowMessageW(L"BloodForge_ActivateInstance");
    }
    return g_wm_activate;
}

static BOOL CALLBACK bf_enum_icon_cb(HMODULE mod, LPCWSTR type, LPWSTR name, LONG_PTR lparam) {
    (void)type;
    (void)lparam;
    int cx = GetSystemMetrics(SM_CXSMICON);
    int cy = GetSystemMetrics(SM_CYSMICON);
    HICON ico = (HICON)LoadImageW(mod, name, IMAGE_ICON, cx, cy, LR_DEFAULTCOLOR);
    if (ico != NULL) {
        g_tray_icon = ico;
        g_tray_icon_owned = true;
        return FALSE;
    }
    return TRUE;
}

static BOOL CALLBACK bf_enum_thread_win_cb(HWND hwnd, LPARAM lparam) {
    if (GetParent(hwnd) != NULL) return TRUE;
    LONG_PTR style = GetWindowLongPtrW(hwnd, GWL_STYLE);
    if ((style & WS_OVERLAPPEDWINDOW) == 0) return TRUE;
    HWND *out = (HWND *)lparam;
    *out = hwnd;
    return FALSE;
}

static void bf_tray_add_icon(void) {
    if (g_hwnd == NULL || g_tray_icon_added) return;
    ZeroMemory(&g_nid, sizeof(g_nid));
    g_nid.cbSize = sizeof(NOTIFYICONDATAW);
    g_nid.hWnd = g_hwnd;
    g_nid.uID = BF_TRAY_UID;
    g_nid.uFlags = NIF_MESSAGE | NIF_ICON | NIF_TIP;
    g_nid.uCallbackMessage = BF_WM_TRAYICON;
    g_nid.hIcon = g_tray_icon;
    lstrcpynW(g_nid.szTip, L"BloodForge", (int)(sizeof(g_nid.szTip) / sizeof(g_nid.szTip[0])));
    if (Shell_NotifyIconW(NIM_ADD, &g_nid)) {
        g_tray_icon_added = true;
    }
}

static void bf_tray_remove_icon(void) {
    if (!g_tray_icon_added) return;
    Shell_NotifyIconW(NIM_DELETE, &g_nid);
    g_tray_icon_added = false;
}

static void bf_tray_restore(void) {
    g_hidden_in_tray = false;
    bf_tray_remove_icon();
    if (g_hwnd != NULL && IsWindow(g_hwnd)) {
        ShowWindow(g_hwnd, SW_SHOW);
        if (IsIconic(g_hwnd)) {
            ShowWindow(g_hwnd, SW_RESTORE);
        }
        BringWindowToTop(g_hwnd);
        SetForegroundWindow(g_hwnd);
    }
}

static void bf_tray_hide(void) {
    if (g_hwnd == NULL || !IsWindow(g_hwnd)) return;
    bf_tray_add_icon();
    g_hidden_in_tray = true;
    ShowWindow(g_hwnd, SW_HIDE);
}

static void bf_tray_show_menu(void) {
    if (g_hwnd == NULL || !IsWindow(g_hwnd)) return;
    HMENU menu = CreatePopupMenu();
    if (menu == NULL) return;
    AppendMenuW(menu, MF_STRING, BF_CMD_OPEN, L"Open BloodForge");
    SetMenuDefaultItem(menu, BF_CMD_OPEN, FALSE);
    AppendMenuW(menu, MF_SEPARATOR, 0, NULL);
    AppendMenuW(menu, MF_STRING, BF_CMD_QUIT, L"Quit");

    POINT pt;
    GetCursorPos(&pt);
    SetForegroundWindow(g_hwnd);
    UINT cmd = (UINT)TrackPopupMenu(
        menu,
        TPM_RETURNCMD | TPM_RIGHTBUTTON | TPM_NONOTIFY,
        pt.x,
        pt.y,
        0,
        g_hwnd,
        NULL
    );
    PostMessageW(g_hwnd, WM_NULL, 0, 0);
    DestroyMenu(menu);

    if (cmd == BF_CMD_OPEN) {
        bf_tray_restore();
    } else if (cmd == BF_CMD_QUIT) {
        g_hidden_in_tray = false;
        bf_tray_remove_icon();
        PostMessageW(g_hwnd, WM_CLOSE, 0, 0);
    }
}

static LRESULT CALLBACK bf_tray_wndproc(HWND hwnd, UINT msg, WPARAM wp, LPARAM lp) {
    if (g_wm_activate != 0u && msg == g_wm_activate) {
        bf_tray_restore();
        return 0;
    }
    if (g_wm_taskbar_created != 0u && msg == g_wm_taskbar_created) {
        if (g_hidden_in_tray) {
            g_tray_icon_added = false;
            bf_tray_add_icon();
        }
        return 0;
    }
    if (msg == WM_SYSCOMMAND && g_tray_enabled && ((wp & 0xFFF0u) == SC_MINIMIZE)) {
        bf_tray_hide();
        return 0;
    }
    if (msg == BF_WM_TRAYICON) {
        UINT ev = (UINT)LOWORD(lp);
        if (ev == WM_LBUTTONUP || ev == WM_LBUTTONDBLCLK) {
            bf_tray_restore();
        } else if (ev == WM_RBUTTONUP || ev == WM_CONTEXTMENU) {
            bf_tray_show_menu();
        }
        return 0;
    }
    if (msg == WM_DESTROY) {
        bf_tray_remove_icon();
    }
    return CallWindowProcW(g_orig_wndproc, hwnd, msg, wp, lp);
}

uint32_t bf_single_instance_acquire(void) {
    if (g_instance_mutex != NULL) return 1u;

    HANDLE h = CreateMutexW(NULL, FALSE, L"Local\\BloodForge_SingleInstance_Mutex");
    DWORD err = GetLastError();
    if (h == NULL) {
        if (err == ERROR_ACCESS_DENIED) {
            UINT msg = bf_activate_msg();
            if (msg != 0u) {
                AllowSetForegroundWindow(ASFW_ANY);
                PostMessageW(HWND_BROADCAST, msg, 0, 0);
            }
            return 0u;
        }
        return 1u;
    }

    if (err == ERROR_ALREADY_EXISTS) {
        CloseHandle(h);
        UINT msg = bf_activate_msg();
        if (msg != 0u) {
            AllowSetForegroundWindow(ASFW_ANY);
            PostMessageW(HWND_BROADCAST, msg, 0, 0);
        }
        return 0u;
    }

    g_instance_mutex = h;
    (void)bf_activate_msg();
    return 1u;
}

uint32_t bf_tray_init(uint32_t enabled) {
    g_tray_enabled = (enabled != 0u);
    if (g_hwnd != NULL) return 1u;

    HWND found = NULL;
    EnumThreadWindows(GetCurrentThreadId(), bf_enum_thread_win_cb, (LPARAM)&found);
    if (found == NULL) return 0u;

    g_wm_taskbar_created = RegisterWindowMessageW(L"TaskbarCreated");
    UINT act_msg = bf_activate_msg();
    if (act_msg != 0u) {
        ChangeWindowMessageFilterEx(found, act_msg, MSGFLT_ALLOW, NULL);
    }

    HMODULE hmod = GetModuleHandleW(NULL);
    if (hmod != NULL) {
        EnumResourceNamesW(hmod, RT_GROUP_ICON, bf_enum_icon_cb, 0);
    }
    if (g_tray_icon == NULL) {
        g_tray_icon = LoadIconW(NULL, IDI_APPLICATION);
        g_tray_icon_owned = false;
    }

    WNDPROC prev = (WNDPROC)SetWindowLongPtrW(found, GWLP_WNDPROC, (LONG_PTR)bf_tray_wndproc);
    if (prev == NULL) return 0u;

    g_hwnd = found;
    g_orig_wndproc = prev;
    return 1u;
}

void bf_tray_set_enabled(uint32_t enabled) {
    g_tray_enabled = (enabled != 0u);
    if (!g_tray_enabled && g_hidden_in_tray) {
        bf_tray_restore();
    }
}

void bf_tray_shutdown(void) {
    bf_tray_remove_icon();
    if (g_hwnd != NULL && g_orig_wndproc != NULL && IsWindow(g_hwnd)) {
        SetWindowLongPtrW(g_hwnd, GWLP_WNDPROC, (LONG_PTR)g_orig_wndproc);
    }
    if (g_tray_icon != NULL && g_tray_icon_owned) {
        DestroyIcon(g_tray_icon);
    }
    if (g_instance_mutex != NULL) {
        CloseHandle(g_instance_mutex);
        g_instance_mutex = NULL;
    }
    g_hwnd = NULL;
    g_orig_wndproc = NULL;
    g_tray_enabled = false;
    g_tray_icon_added = false;
    g_hidden_in_tray = false;
    g_tray_icon = NULL;
    g_tray_icon_owned = false;
}

#else

uint32_t bf_single_instance_acquire(void) {
    return 1u;
}

uint32_t bf_tray_init(uint32_t enabled) {
    (void)enabled;
    return 0u;
}

void bf_tray_set_enabled(uint32_t enabled) {
    (void)enabled;
}

void bf_tray_shutdown(void) {
}

#endif
