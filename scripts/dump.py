import ctypes
import re
import shutil
import subprocess
import time
import traceback
from pathlib import Path

WAYBACK_PREFIX = "https://web.archive.org/web/1if_/"
PROCESS_PRIORITY = ["chrome", "msedge", "brave", "firefox", "opera"]
VK_F2 = 0x71
VK_F3 = 0x72
VK_F5 = 0x74
VK_F7 = 0x76
VK_F8 = 0x77
VK_F9 = 0x78
VK_F1 = 0x70
VK_ESC = 0x1B


def parse_data_read(path):
    entries = []
    with open(path, "r", encoding="utf-8") as file:
        for raw_line in file:
            line = raw_line.strip()
            if not line:
                continue

            parts = line.split(" - ", 4)
            if len(parts) < 5:
                continue

            artwork_id, url, page_count_text, ok_text, _note = parts
            if url == "None" or ok_text.lower() != "true":
                continue

            try:
                page_count = int(page_count_text)
            except ValueError:
                page_count = 1

            entries.append(
                {
                    "artwork_id": artwork_id,
                    "url": url,
                    "page_count": max(page_count, 1),
                }
            )
    return entries


def build_page_urls(base_url, page_count):
    urls = []
    for idx in range(page_count):
        if idx == 0:
            page_url = base_url
        else:
            page_url = re.sub(r"_p0(\.[A-Za-z0-9]+)$", rf"_p{idx}\1", base_url)
            if page_url == base_url:
                page_url = base_url.replace("_p0", f"_p{idx}", 1)
        urls.append(f"{WAYBACK_PREFIX}{page_url}")
    return urls


def detect_last_browser():
    ps_cmd = (
        "Get-Process chrome,msedge,brave,firefox,opera -ErrorAction SilentlyContinue | "
        "Sort-Object StartTime -Descending | "
        "Select-Object -First 1 ProcessName,Path | "
        "ForEach-Object { "
        "if ($_.Path) { Write-Output ($_.ProcessName + '|' + $_.Path) } "
        "else { Write-Output ($_.ProcessName + '|') } "
        "}"
    )
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps_cmd],
        capture_output=True,
        text=True,
        check=False,
    )
    line = result.stdout.strip()
    if line and "|" in line:
        process_name, process_path = line.split("|", 1)
        process_name = process_name.strip().lower()
        process_path = process_path.strip()
        if process_name in PROCESS_PRIORITY:
            if process_path and Path(process_path).exists():
                return process_path
            resolved = shutil.which(process_name)
            if resolved:
                return resolved

    for browser in PROCESS_PRIORITY:
        resolved = shutil.which(browser)
        if resolved:
            return resolved
    return None


def open_url(browser, url):
    try:
        if browser:
            subprocess.Popen([browser, "--new-window", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            subprocess.Popen(["cmd", "/c", "start", "", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except FileNotFoundError:
        # Browser path/name not executable; fallback to system default handler.
        subprocess.Popen(["cmd", "/c", "start", "", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as exc:
        print(f"[ERROR] Failed opening URL: {url}")
        print(f"[ERROR] {exc}")
        raise
    else:
        print(f"[OK] Opened: {url}")


def open_entry_all_pages(browser, entry):
    urls = build_page_urls(entry["url"], entry["page_count"])
    for url in urls:
        open_url(browser, url)
        time.sleep(0.2)
    print(f'Opened all pages for {entry["artwork_id"]}: {len(urls)} page(s).')


def open_entry_from_page(browser, entry, start_page_index):
    urls = build_page_urls(entry["url"], entry["page_count"])
    if start_page_index < 0:
        start_page_index = 0
    if start_page_index >= len(urls):
        print(f'No remaining pages for {entry["artwork_id"]}.')
        return

    for url in urls[start_page_index:]:
        open_url(browser, url)
        time.sleep(0.2)
    print(
        f'Opened remaining pages for {entry["artwork_id"]}: '
        f'{len(urls) - start_page_index} page(s), start p{start_page_index}.'
    )


def rank_variant(url):
    # Lower rank = better quality.
    if "img-original" in url:
        return (0, -len(url))
    if "master1200" in url:
        return (1, -len(url))
    if "/c/540x540" in url:
        return (2, -len(url))
    if "/c/360x360" in url:
        return (3, -len(url))
    if "/c/250x250" in url:
        return (4, -len(url))
    if "/c/150x150" in url:
        return (5, -len(url))
    if "/c/50x50" in url:
        return (6, -len(url))
    if "/c/25x25" in url:
        return (7, -len(url))
    return (8, -len(url))


def open_code_alternatives(browser, entry, output_dir):
    code_file = output_dir / f'{entry["artwork_id"]}.txt'
    if not code_file.exists():
        print(f'[INFO] No per-code file: {code_file.name}')
        return

    with open(code_file, "r", encoding="utf-8") as file:
        raw_urls = [line.strip() for line in file if line.strip()]

    filtered = []
    seen = set()
    code = entry["artwork_id"]
    for url in raw_urls:
        if code not in url:
            continue
        if url not in seen:
            seen.add(url)
            filtered.append(url)

    if not filtered:
        print(f'[INFO] No alternative URL for code {code}.')
        return

    ordered = sorted(filtered, key=rank_variant)
    for raw_url in ordered:
        open_url(browser, f"{WAYBACK_PREFIX}{raw_url}")
        time.sleep(0.2)
    print(f"[OK] Opened alternatives for {code}: {len(ordered)} URL(s), best -> smallest.")


def is_key_down(vk_code):
    return (ctypes.windll.user32.GetAsyncKeyState(vk_code) & 0x8000) != 0


def get_global_hotkey():
    key_map = [
        (VK_F1, "F1"),
        (VK_F2, "F2"),
        (VK_F3, "F3"),
        (VK_F5, "F5"),
        (VK_F7, "F7"),
        (VK_F8, "F8"),
        (VK_F9, "F9"),
        (VK_ESC, "QUIT"),
    ]
    while True:
        for vk, action in key_map:
            if is_key_down(vk):
                # Wait until key is released so one press = one action.
                while is_key_down(vk):
                    time.sleep(0.03)
                return action
        time.sleep(0.03)


def main():
    try:
        script_dir = Path(__file__).resolve().parent
        data_read_path = script_dir / "output" / "data_read.txt"
        if not data_read_path.exists():
            print(f"File not found: {data_read_path}")
            return

        entries = parse_data_read(data_read_path)
        if not entries:
            print("No valid entries found in data_read.txt")
            return

        browser = detect_last_browser()
        chosen = Path(browser).name if browser else "system handler"
        print(f"Browser target: {chosen} (Chrome prioritized).")
        print("Controls: F1=alternatives, F2=next page, F3=remaining pages, F5=skip code, F7=prev code, F8=jump, F9=open all, ESC=quit")
        print("Global hotkeys active via Windows API: keep focus on browser.")
        output_dir = script_dir / "output"

        entry_index = 0
        page_index = 0
        last_viewed_entry = None

        def print_pointer():
            if 0 <= entry_index < len(entries):
                current_code = entries[entry_index]["artwork_id"]
                print(f"[PTR] index={entry_index + 1}/{len(entries)} code={current_code} page={page_index + 1}")
            else:
                print(f"[PTR] index={entry_index + 1}/{len(entries)} out-of-range")

        def jump_to_index(target_index):
            nonlocal entry_index, page_index
            target_index = max(0, min(target_index, len(entries) - 1))
            entry_index = target_index
            page_index = 0
            print_pointer()

        while True:
            try:
                key = get_global_hotkey()
                if key == "QUIT":
                    print("Exit.")
                    break
                if key == "F9":
                    for entry in entries:
                        open_entry_all_pages(browser, entry)
                        last_viewed_entry = entry
                    print("Opened all entries from start.")
                    continue
                if key == "F7":
                    if entry_index <= 0:
                        print("[INFO] Already at first code.")
                    else:
                        jump_to_index(entry_index - 1)
                    continue
                if key == "F8":
                    user_value = input("Jump target (line<3 digits or full code): ").strip()
                    if not user_value:
                        print("[INFO] Jump canceled.")
                        continue

                    if user_value.isdigit() and len(user_value) < 3:
                        line_no = int(user_value)
                        if line_no < 1:
                            print("[INFO] Line must be >= 1.")
                        else:
                            jump_to_index(line_no - 1)
                        continue

                    target_index = next(
                        (idx for idx, row in enumerate(entries) if str(row["artwork_id"]) == user_value),
                        None,
                    )
                    if target_index is None:
                        print(f"[INFO] Code not found: {user_value}")
                    else:
                        jump_to_index(target_index)
                    continue

                if entry_index >= len(entries):
                    print("All entries completed.")
                    continue

                entry = entries[entry_index]
                page_urls = build_page_urls(entry["url"], entry["page_count"])

                if key == "F1":
                    if last_viewed_entry is None:
                        print("[INFO] No active viewed code yet. Open at least one page first (F2/F3/F9).")
                    else:
                        open_code_alternatives(browser, last_viewed_entry, output_dir)
                elif key == "F3":
                    open_entry_from_page(browser, entry, page_index)
                    last_viewed_entry = entry
                    entry_index += 1
                    page_index = 0
                elif key == "F2":
                    open_url(browser, page_urls[page_index])
                    last_viewed_entry = entry
                    print(f'Opened {entry["artwork_id"]} page {page_index + 1}/{len(page_urls)}')
                    page_index += 1
                    if page_index >= len(page_urls):
                        entry_index += 1
                        page_index = 0
                elif key == "F5":
                    print(f'Skipped remaining pages for {entry["artwork_id"]}.')
                    last_viewed_entry = entry
                    entry_index += 1
                    page_index = 0
            except Exception as exc:
                print(f"[ERROR] Runtime loop failed: {exc}")
                traceback.print_exc()
                time.sleep(0.3)
    except KeyboardInterrupt:
        print("Interrupted by user.")
    except Exception as exc:
        print(f"[FATAL] Program crashed: {exc}")
        traceback.print_exc()
        input("Press Enter to exit...")


if __name__ == "__main__":
    main()
