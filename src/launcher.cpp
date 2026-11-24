// SPDX-License-Identifier: MIT
#include <windows.h>
#include <commdlg.h>
#include <shellapi.h>
#include <shlobj.h>

#include <filesystem>
#include <string>
#include <vector>

namespace fs = std::filesystem;

namespace {
constexpr wchar_t title[] = L"GameCube Menu";
constexpr int ipl_field = 100;
constexpr int module_field = 101;
constexpr int browse_ipl = 102;
constexpr int browse_module = 103;
constexpr int play_button = 104;

struct Settings {
    fs::path ipl;
    fs::path module;
    fs::path profile;
};

struct Launcher {
    Settings settings;
    HANDLE game = nullptr;
};

std::wstring quote(const std::wstring& argument) {
    // CreateProcess passes a command line. Follow the Windows C runtime's
    // rules for backslashes before a closing quote.
    std::wstring result = L"\"";
    for (size_t i = 0; i < argument.size();) {
        const size_t start = i;
        while (i < argument.size() && argument[i] == L'\\') {
            ++i;
        }
        const size_t slashes = i - start;
        const bool quote_follows = i < argument.size() && argument[i] == L'"';
        result.append(slashes * ((i == argument.size() || quote_follows) ? 2 : 1), L'\\');
        if (quote_follows) {
            result += L'\\';
        }
        if (i < argument.size()) {
            result += argument[i++];
        }
    }
    return result + L'"';
}

fs::path runtime_path() {
    std::wstring executable(32768, L'\0');
    const DWORD length = GetModuleFileNameW(nullptr, executable.data(), static_cast<DWORD>(executable.size()));
    if (!length || length >= executable.size()) {
        return {};
    }
    executable.resize(length);
    return fs::path(executable).parent_path() / L"runtime" / L"gcnllr-native-reset.exe";
}

HANDLE launch(const Settings& settings, const wchar_t* check_port, std::wstring& error) {
    std::error_code ec;
    if (fs::file_size(settings.ipl, ec) != 0x200000 || ec) {
        error = L"Select an original 2 MiB GameCube IPL image.";
        return nullptr;
    }
    if (!fs::is_regular_file(settings.module)) {
        error = L"Select the BIOS CPU module built for this release.";
        return nullptr;
    }
    const auto runtime = runtime_path();
    if (!fs::is_regular_file(runtime)) {
        error = L"Extract the release ZIP with its runtime folder before opening the menu.";
        return nullptr;
    }
    const auto data = settings.profile / L"data";
    const auto cache = settings.profile / L"cache";
    fs::create_directories(data);
    fs::create_directories(cache);
    std::vector<std::wstring> arguments{
        runtime.native(), settings.ipl.native(), L"--menu",
        L"--module", settings.module.native(), L"--graphics", data.native(), cache.native(),
        L"--sram", (settings.profile / L"SRAM.raw").native(),
    };
    const auto card_a = settings.profile / L"MemoryCardA.raw";
    const auto card_b = settings.profile / L"MemoryCardB.raw";
    if (fs::exists(card_a)) {
        arguments.insert(arguments.end(), {L"--card-a", card_a.native()});
    }
    if (fs::exists(card_b)) {
        arguments.insert(arguments.end(), {L"--card-b", card_b.native()});
    }
    if (check_port) {
        arguments.insert(arguments.end(), {L"--hidden", L"--mute", L"--start-paused", L"--debug-port", check_port});
    }
    std::wstring command;
    for (const auto& argument : arguments) {
        if (!command.empty()) {
            command += L' ';
        }
        command += quote(argument);
    }

    // Hold the log open in the child to prevent overlapping writes to the
    // same profile's SRAM and memory cards.
    SECURITY_ATTRIBUTES inherited{sizeof(inherited), nullptr, TRUE};
    const auto log_path = settings.profile / L"runtime.log";
    HANDLE log = CreateFileW(log_path.c_str(), GENERIC_WRITE, FILE_SHARE_READ,
                             &inherited, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, nullptr);
    if (log == INVALID_HANDLE_VALUE) {
        error = L"Could not open the runtime log. Check whether this profile is already running.";
        return nullptr;
    }
    HANDLE input = CreateFileW(L"NUL", GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE,
                               &inherited, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, nullptr);
    if (input == INVALID_HANDLE_VALUE) {
        CloseHandle(log);
        error = L"Could not open the runtime's standard input.";
        return nullptr;
    }
    STARTUPINFOW startup{sizeof(startup)};
    startup.dwFlags = STARTF_USESTDHANDLES;
    startup.hStdOutput = startup.hStdError = log;
    startup.hStdInput = input;
    PROCESS_INFORMATION process{};
    const BOOL started = CreateProcessW(runtime.c_str(), command.data(), nullptr, nullptr,
                                        TRUE, CREATE_NO_WINDOW, nullptr, runtime.parent_path().c_str(),
                                        &startup, &process);
    const DWORD failure = started ? ERROR_SUCCESS : GetLastError();
    CloseHandle(input);
    CloseHandle(log);
    if (!started) {
        error = L"Could not start the GameCube runtime. Windows error " + std::to_wstring(failure) + L".";
        return nullptr;
    }
    CloseHandle(process.hThread);
    return process.hProcess;
}

fs::path get_path(HWND window, int id) {
    const HWND field = GetDlgItem(window, id);
    std::wstring path(GetWindowTextLengthW(field) + 1, L'\0');
    path.resize(GetWindowTextW(field, path.data(), static_cast<int>(path.size())));
    return path.empty() ? fs::path{} : fs::absolute(path);
}

void browse(HWND window, int field, const wchar_t* filter) {
    wchar_t path[32768]{};
    OPENFILENAMEW picker{sizeof(picker)};
    picker.hwndOwner = window;
    picker.lpstrFilter = filter;
    picker.lpstrFile = path;
    picker.nMaxFile = ARRAYSIZE(path);
    picker.Flags = OFN_FILEMUSTEXIST | OFN_PATHMUSTEXIST | OFN_NOCHANGEDIR;
    if (GetOpenFileNameW(&picker)) {
        SetDlgItemTextW(window, field, path);
    }
}

LRESULT CALLBACK window_proc(HWND window, UINT message, WPARAM wparam, LPARAM lparam) {
    if (message == WM_NCCREATE) {
        const auto create = reinterpret_cast<const CREATESTRUCTW*>(lparam);
        SetWindowLongPtrW(window, GWLP_USERDATA, reinterpret_cast<LONG_PTR>(create->lpCreateParams));
    }
    auto* launcher = reinterpret_cast<Launcher*>(GetWindowLongPtrW(window, GWLP_USERDATA));
    if (message == WM_COMMAND && launcher) {
        switch (LOWORD(wparam)) {
        case browse_ipl:
            browse(window, ipl_field, L"GameCube IPL image (*.bin)\0*.bin\0");
            return 0;
        case browse_module:
            browse(window, module_field, L"BIOS CPU module (*.dll)\0*.dll\0");
            return 0;
        case play_button:
            try {
                auto& settings = launcher->settings;
                settings.ipl = get_path(window, ipl_field);
                settings.module = get_path(window, module_field);
                std::wstring error;
                launcher->game = launch(settings, nullptr, error);
                if (launcher->game) {
                    const auto ini = settings.profile / L"launcher.ini";
                    WritePrivateProfileStringW(L"menu", L"ipl", settings.ipl.c_str(), ini.c_str());
                    WritePrivateProfileStringW(L"menu", L"module", settings.module.c_str(), ini.c_str());
                    EnableWindow(GetDlgItem(window, play_button), FALSE);
                    SetTimer(window, 1, 250, nullptr);
                } else {
                    MessageBoxW(window, error.c_str(), title, MB_ICONERROR);
                }
            } catch (const std::exception&) {
                MessageBoxW(window, L"Could not access the selected files or the menu profile.", title, MB_ICONERROR);
            }
            return 0;
        }
    }
    if (message == WM_TIMER && launcher && launcher->game &&
        WaitForSingleObject(launcher->game, 0) == WAIT_OBJECT_0) {
        DWORD code = 0;
        GetExitCodeProcess(launcher->game, &code);
        CloseHandle(launcher->game);
        launcher->game = nullptr;
        KillTimer(window, 1);
        EnableWindow(GetDlgItem(window, play_button), TRUE);
        if (code) {
            const auto log = launcher->settings.profile / L"runtime.log";
            const auto error = L"The GameCube runtime closed with an error. See " + log.native();
            MessageBoxW(window, error.c_str(), title, MB_ICONERROR);
        }
        return 0;
    }
    if (message == WM_DESTROY) {
        if (launcher && launcher->game) {
            CloseHandle(launcher->game);
        }
        PostQuitMessage(0);
        return 0;
    }
    return DefWindowProcW(window, message, wparam, lparam);
}

void control(HWND window, const wchar_t* kind, const wchar_t* label, DWORD style,
             int x, int y, int width, int height, int id = 0, DWORD extended = 0) {
    const auto child = CreateWindowExW(extended, kind, label, WS_CHILD | WS_VISIBLE | style,
                                       x, y, width, height, window,
                                       reinterpret_cast<HMENU>(static_cast<INT_PTR>(id)), nullptr, nullptr);
    SendMessageW(child, WM_SETFONT, reinterpret_cast<WPARAM>(GetStockObject(DEFAULT_GUI_FONT)), TRUE);
}

int show_launcher(HINSTANCE instance, int show) {
    PWSTR app_data = nullptr;
    if (FAILED(SHGetKnownFolderPath(FOLDERID_LocalAppData, 0, nullptr, &app_data))) {
        return 1;
    }
    Launcher launcher{};
    launcher.settings.profile = fs::path(app_data) / L"GameCube Menu Recomp";
    CoTaskMemFree(app_data);
    const auto ini = launcher.settings.profile / L"launcher.ini";
    wchar_t ipl[32768]{}, module[32768]{};
    GetPrivateProfileStringW(L"menu", L"ipl", L"", ipl, ARRAYSIZE(ipl), ini.c_str());
    GetPrivateProfileStringW(L"menu", L"module", L"", module, ARRAYSIZE(module), ini.c_str());

    WNDCLASSW type{};
    type.lpfnWndProc = window_proc;
    type.hInstance = instance;
    type.hCursor = LoadCursorW(nullptr, IDC_ARROW);
    type.hbrBackground = GetSysColorBrush(COLOR_BTNFACE);
    type.lpszClassName = L"GameCubeMenuRecomp";
    if (!RegisterClassW(&type)) {
        return 1;
    }
    constexpr DWORD style = WS_OVERLAPPED | WS_CAPTION | WS_SYSMENU | WS_MINIMIZEBOX;
    RECT bounds{0, 0, 504, 196};
    AdjustWindowRect(&bounds, style, FALSE);
    RECT work{};
    SystemParametersInfoW(SPI_GETWORKAREA, 0, &work, 0);
    const int width = bounds.right - bounds.left;
    const int height = bounds.bottom - bounds.top;
    const HWND window = CreateWindowExW(WS_EX_CONTROLPARENT, type.lpszClassName, title, style,
                                        (work.right + work.left - width) / 2,
                                        (work.bottom + work.top - height) / 2,
                                        width, height, nullptr, nullptr, instance, &launcher);
    if (!window) {
        return 1;
    }
    control(window, L"STATIC", L"Original IPL image", 0, 16, 16, 340, 20);
    control(window, L"EDIT", ipl, WS_TABSTOP | ES_AUTOHSCROLL, 16, 38, 378, 25, ipl_field, WS_EX_CLIENTEDGE);
    control(window, L"BUTTON", L"Browse…", WS_TABSTOP, 406, 38, 82, 25, browse_ipl);
    control(window, L"STATIC", L"Locally built BIOS CPU module", 0, 16, 80, 340, 20);
    control(window, L"EDIT", module, WS_TABSTOP | ES_AUTOHSCROLL, 16, 102, 378, 25, module_field, WS_EX_CLIENTEDGE);
    control(window, L"BUTTON", L"Browse…", WS_TABSTOP, 406, 102, 82, 25, browse_module);
    control(window, L"BUTTON", L"Open GameCube Menu", WS_TABSTOP | BS_DEFPUSHBUTTON, 328, 151, 160, 30, play_button);
    ShowWindow(window, show);
    MSG message{};
    while (GetMessageW(&message, nullptr, 0, 0) > 0) {
        if (!IsDialogMessageW(window, &message)) {
            TranslateMessage(&message);
            DispatchMessageW(&message);
        }
    }
    return static_cast<int>(message.wParam);
}
} // namespace

int WINAPI wWinMain(HINSTANCE instance, HINSTANCE, PWSTR, int show) {
    int argc = 0;
    auto argv = CommandLineToArgvW(GetCommandLineW(), &argc);
    int result = 2;
    try {
        if (argc == 1) {
            result = show_launcher(instance, show);
        } else if (argc == 6 && std::wstring(argv[1]) == L"--check") {
            std::wstring error;
            const Settings settings{fs::absolute(argv[2]), fs::absolute(argv[3]), fs::absolute(argv[4])};
            if (const auto game = launch(settings, argv[5], error)) {
                WaitForSingleObject(game, INFINITE);
                DWORD code = 1;
                GetExitCodeProcess(game, &code);
                CloseHandle(game);
                result = static_cast<int>(code);
            }
        }
    } catch (const std::exception&) {
        result = 1;
    }
    LocalFree(argv);
    return result;
}
