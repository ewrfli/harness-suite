#!/bin/bash
# PostToolUse is a quick compile check, not the change verification record.
set -euo pipefail

# 1. 获取当前所有被修改、新增或删除的文件列表
CHANGED_FILES=$(git status --porcelain 2>/dev/null | awk '{print $2}') || {
    echo "[Hook] 无法获取 git status，跳过检查"
    exit 0
}

# 2. 如果没有文件变动，直接退出
if [ -z "$CHANGED_FILES" ]; then
    exit 0
fi

# 3. 检查是否只修改了文档文件（不需要编译检查）
NON_DOC_CHANGES=$(echo "$CHANGED_FILES" | grep -vE '\.(md|txt|csv|json|yaml|yml|properties)$') || true

if [ -z "$NON_DOC_CHANGES" ]; then
    echo "[Hook 拦截] 仅检测到文档变动，跳过编译检查。"
    exit 0
fi

check_build() {
    if ! "$@"; then
        echo "[Hook] 编译失败，不能视为验证通过" >&2
        exit 2
    fi
}

if [ -f "pom.xml" ]; then
    check_build mvn -q -DskipTests compile
elif [ -f "build.gradle" ] || [ -f "build.gradle.kts" ]; then
    check_build ./gradlew compileJava --no-daemon
else
    echo "[Hook] 未配置自动编译，跳过"
    exit 0
fi
echo "[Hook] 编译通过，仍需单独验证"
