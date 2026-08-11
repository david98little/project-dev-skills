#!/usr/bin/env python3
"""测试环境 API 登录辅助：自动处理 MD5 密码与算术验证码。

用法:
  python login.py --account <账号> --password "<密码>" --base-url <测试环境根地址>
  python login.py --account <账号> --password <密码> \
    --base-url https://<测试环境域名>:<端口>

输出: 登录成功打印 token（JSON 中 data.token），失败打印 code/msg。
"""
import argparse
import hashlib
import json
import re
import urllib.request


def post_json(url, payload):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def solve_captcha(expr):
    nums = [int(x) for x in re.findall(r"\d+", expr)]
    if len(nums) < 2:
        raise ValueError("无法解析验证码表达式: %s" % expr)
    if "+" in expr:
        return nums[0] + nums[1]
    if "-" in expr:
        return nums[0] - nums[1]
    if "*" in expr or "\u00d7" in expr:
        return nums[0] * nums[1]
    if "/" in expr or "\u00f7" in expr:
        return nums[0] // nums[1]
    raise ValueError("无法识别验证码运算符: %s" % expr)


def main():
    ap = argparse.ArgumentParser(description="测试环境 API 登录")
    ap.add_argument("--account", required=True)
    ap.add_argument("--password", required=True)
    ap.add_argument("--base-url", required=True,
                    help="测试环境根地址，如 https://example.com:6443")
    args = ap.parse_args()

    base = args.base_url.rstrip("/")
    api = base + "/api/AuthApp/user"

    # 1. 获取算术验证码（存在则解出答案，不存在则留空）
    code = ""
    try:
        vc = post_json(api + "/selectVerificationCode/account", {"account": args.account})
        if vc.get("code") == 200 and vc.get("data", {}).get("img"):
            code = str(solve_captcha(vc["data"]["img"]))
    except Exception as exc:  # 验证码接口异常时按无验证码继续
        print("warning: captcha fetch failed: %s" % exc)

    # 2. MD5 密码 + 登录
    pwd_md5 = hashlib.md5(args.password.encode("utf-8")).hexdigest()
    payload = {"account": args.account, "password": pwd_md5, "verificationCode": code, "rememberMe": 0}
    result = post_json(api + "/login/account", payload)

    if result.get("code") == 200 and result.get("data", {}).get("token"):
        print(result["data"]["token"])
    else:
        print("login failed: code=%s msg=%s" % (result.get("code"), result.get("msg")), file=__import__("sys").stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
