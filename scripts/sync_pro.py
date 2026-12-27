"""
Pro 版安全同步脚本：开源公共代码 main → pro-main

双分支为独立历史线（无共同祖先），禁止 git merge。
本脚本用 git checkout main -- <file> 单文件检出实现安全同步。

用法：
    python scripts/sync_pro.py diff    # 只读：显示 main 与 pro-main 工作区的差异
    python scripts/sync_pro.py verify  # 校验 pro 独占文件未被 stub 污染
    python scripts/sync_pro.py apply   # 安全执行同步（保护清单内的文件自动跳过）
"""

import subprocess
import sys

MAIN_BRANCH = "main"

# Pro 独占文件（精确匹配）：同步时绝不覆盖
# 包含：6个HFT真实源码 + 授权系统 + 加入授权校验的共享文件
PROTECTED_EXACT = {
    "src/strategy/hft_ofi.py",
    "src/strategy/hft_imbalance.py",
    "src/strategy/hft_micro_momentum.py",
    "src/strategy/hft_ob_derivative.py",
    "src/strategy/hft_tick_vwap.py",
    "src/strategy/hft_volatility_breakout.py",
    "src/utils/license_manager.py",
    "tools/generate_license.py",
    "scripts/manage_pro.py",
    "src/backtest/engine.py",
    "src/strategy/base.py",
    "scripts/run_full_live_hft.py",
    "scripts/run_live_hft.py",
    "scripts/sync_pro.py",
}

# Pro 独占目录（前缀匹配）
PROTECTED_PREFIX = {
    "license_server/",
}

# 排除的垃圾文件（子串匹配），不同步缓存/日志
EXCLUDE_SUBSTRINGS = {
    "__pycache__",
    ".pyc",
    "debug.log",
    ".git/",
    ".pytest_cache",
}

# HFT 策略指纹：pro 版必须包含此调用，否则视为被 stub 污染
HFT_FINGERPRINT = "get_core_params"
HFT_FILES = [
    "src/strategy/hft_ofi.py",
    "src/strategy/hft_imbalance.py",
    "src/strategy/hft_micro_momentum.py",
    "src/strategy/hft_ob_derivative.py",
    "src/strategy/hft_tick_vwap.py",
    "src/strategy/hft_volatility_breakout.py",
]


def git(*args):
    """执行 git 命令，返回 stdout（失败抛异常）"""
    r = subprocess.run(
        ["git", *args],
        capture_output=True,
        text=True,
    )
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} 失败: {r.stderr.strip()}")
    return r.stdout.strip()


def normalize(path):
    """统一为正斜杠相对路径"""
    return path.replace("\\", "/").strip()


def is_protected(path):
    p = normalize(path)
    if p in PROTECTED_EXACT:
        return True
    for prefix in PROTECTED_PREFIX:
        if p.startswith(prefix):
            return True
    return False


def is_excluded(path):
    p = normalize(path)
    for bad in EXCLUDE_SUBSTRINGS:
        if bad in p:
            return True
    return False


def list_main_files():
    """列出 main 分支跟踪的所有文件"""
    out = git("ls-tree", "-r", "--name-only", MAIN_BRANCH)
    return [normalize(f) for f in out.splitlines() if f.strip()]


def working_tree_hash(path):
    """计算工作区文件的 git blob hash；文件不存在返回 None"""
    import os
    if not os.path.exists(path):
        return None
    return git("hash-object", path)


def main_blob_hash(path):
    """读取 main 分支该文件的 blob hash；main 中不存在返回 None"""
    try:
        return git("rev-parse", f"{MAIN_BRANCH}:{normalize(path)}")
    except RuntimeError:
        return None


def ensure_clean_worktree():
    """同步前必须工作区干净，避免污染未提交改动"""
    status = git("status", "--porcelain")
    if status:
        print("❌ 工作区不干净，请先提交或 stash 当前改动：")
        for line in status.splitlines():
            print("   ", line)
        sys.exit(1)


def cmd_diff():
    """只读：分类显示可同步 / 保护跳过 / 排除文件"""
    syncable, protected, excluded, pro_new = [], [], [], []
    for f in list_main_files():
        if is_excluded(f):
            excluded.append(f)
            continue
        main_h = main_blob_hash(f)
        wt_h = working_tree_hash(f)
        if main_h is None:
            # main 中不存在的理论上不会出现（ls-tree 已限定 main），兜底
            pro_new.append(f)
            continue
        if is_protected(f):
            protected.append(f)
            continue
        if main_h != wt_h:
            syncable.append(f)

    print(f"=== 可同步（main → 工作区，共 {len(syncable)} 个）===")
    for f in syncable:
        print("   [sync]", f)
    print(f"\n=== 保护跳过（pro 独占，共 {len(protected)} 个）===")
    for f in protected:
        print("   [PROTECT]", f)
    print(f"\n=== 排除垃圾（共 {len(excluded)} 个）===")
    for f in excluded:
        print("   [skip]", f)

    if not syncable:
        print("\n✅ 无差异，公共代码已是最新。")


def cmd_verify():
    """校验 pro HFT 策略仍是真实源码（含指纹），未被 stub 污染"""
    import os
    bad = []
    for f in HFT_FILES:
        if not os.path.exists(f):
            bad.append((f, "文件缺失"))
            continue
        with open(f, "r", encoding="utf-8") as fh:
            content = fh.read()
        if HFT_FINGERPRINT not in content:
            bad.append((f, "缺少 get_core_params 指纹（疑似被 stub 覆盖）"))

    if bad:
        print("❌ pro HFT 源码完整性校验失败：")
        for f, reason in bad:
            print(f"   {f}: {reason}")
        sys.exit(1)
    print(f"✅ {len(HFT_FILES)} 个 HFT 策略指纹校验通过，均为 pro 真实源码。")


def cmd_apply():
    """安全同步：先 verify，再检出可同步文件"""
    print(">> 步骤1/3：校验工作区干净")
    ensure_clean_worktree()

    print(">> 步骤2/3：校验 pro HFT 源码未被污染")
    cmd_verify()

    print(">> 步骤3/3：检出可同步文件（保护清单自动跳过）")
    count = 0
    for f in list_main_files():
        if is_excluded(f) or is_protected(f):
            continue
        main_h = main_blob_hash(f)
        wt_h = working_tree_hash(f)
        if main_h != wt_h:
            git("checkout", MAIN_BRANCH, "--", f)
            print("   [sync]", f)
            count += 1

    print(f"\n✅ 同步完成，共更新 {count} 个公共文件。")
    print("   提示：HFT 策略 / 授权模块 / license_server 已自动跳过。")
    print("   请审查 git status 后再提交：git commit -m 'sync: merge open-source updates'")


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("diff", "verify", "apply"):
        print(__doc__)
        sys.exit(1)
    {"diff": cmd_diff, "verify": cmd_verify, "apply": cmd_apply}[sys.argv[1]]()


if __name__ == "__main__":
    main()
