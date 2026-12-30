#!/usr/bin/env python3
"""给 Fairway 改版 SideStore (SideStore-Watch-2026.12.16) 的 SideSign 登录请求
补上苹果 2026-12-25 起要求的「来源 App 身份」请求头。

背景：
  2026-12-25 起 Apple GrandSlam 登录校验收紧，登录请求必须带
  X-Apple-Client-App-Name 和 X-Apple-I-Client-Bundle-Id，缺失时苹果在
  校验密码之前就直接返回 -20970（界面误报“账号信息不正确”）。
  SideStore 0.7.0 与 12-16 的 Watch 改版都缺这两个头；
  社区已在真机 (iOS 27.2.1) 验证：补上后密码 + 2FA 登录全部通过。

用法: python3 patch_20970.py <解压后的源码根目录>   (里面应有 SideStore/ 子目录)
"""
import pathlib
import sys

OLD_GSA = '''        let headers: [String: String] = [
            "Content-Type": "text/x-xml-plist",
            "X-MMe-Client-Info": anisetteData.clientInfo,
            "Accept": "*/*",
            "User-Agent": h.grandSlam.userAgent,
            "Connection": "close"
        ]'''
NEW_GSA = '''        let headers: [String: String] = [
            "Content-Type": "text/x-xml-plist",
            "X-MMe-Client-Info": anisetteData.clientInfo,
            "Accept": "*/*",
            "User-Agent": h.grandSlam.userAgent,
            "X-Apple-Client-App-Name": "SideStore",
            "X-Apple-I-Client-Bundle-Id": "com.SideStore.SideStore",
            "Connection": "close"
        ]'''

OLD_2FA = '''            "X-Apple-App-Info": h.grandSlam.authApp,
            "X-Xcode-Version": context.xcodeVersion,
            "X-Apple-Identity-Token": encodedIdentityToken,'''
NEW_2FA = '''            "X-Apple-App-Info": h.grandSlam.authApp,
            "X-Xcode-Version": context.xcodeVersion,
            "X-Apple-Client-App-Name": "SideStore",
            "X-Apple-I-Client-Bundle-Id": "com.SideStore.SideStore",
            "X-Apple-Identity-Token": encodedIdentityToken,'''


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: patch_20970.py <source-root>")
        return 2
    root = pathlib.Path(sys.argv[1])
    target = root / "Dependencies/SideSign/Sources/DeveloperPortal/Authentication.swift"
    if not target.exists():
        print(f"ERROR: not found: {target}")
        return 1
    text = target.read_text(encoding="utf-8")
    if "X-Apple-Client-App-Name" in text:
        print("already patched, nothing to do")
        return 0
    if text.count(OLD_GSA) != 1 or text.count(OLD_2FA) != 1:
        print("ERROR: source layout unexpected; markers not found exactly once")
        return 1
    text = text.replace(OLD_GSA, NEW_GSA).replace(OLD_2FA, NEW_2FA)
    target.write_text(text, encoding="utf-8", newline="\n")
    print(f"patched {target} (X-Apple-Client-App-Name x{text.count('X-Apple-Client-App-Name')})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
