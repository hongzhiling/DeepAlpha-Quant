"""
授权生成工具
============

用于生成一机一码的授权文件，仅供作者使用。

使用方式:
    python tools/generate_license.py --mac <机器码> --expire <到期日期>
    
示例:
    python tools/generate_license.py --mac ABC123 --expire 2026-12-31
    python tools/generate_license.py --mac ABC123 --expire 9999-12-31  # 永久授权

流程:
    1. 用户运行 python manage.py dashboard 获取机器码
    2. 使用此工具生成授权文件
    3. 将 license.key 发送给用户
"""

import hashlib
import json
import argparse
import os

# 必须与客户端的盐值一致
PUBLIC_SALT = "DeepAlpha_Quant_V1_Public_Hash_Salt_8848"


def generate_key(machine_id: str, expire_date: str, output_path: str = "license.key"):
    """
    生成一机一码的授权文件
    
    Args:
        machine_id: str - 客户机器码
        expire_date: str - 过期日期 (YYYY-MM-DD)
        output_path: str - 输出文件路径
    """
    machine_id = machine_id.strip().upper()
    
    # 签名算法
    content = f"{machine_id}|{expire_date}|{PUBLIC_SALT}"
    signature = hashlib.sha256(content.encode('utf-8')).hexdigest().upper()
    
    lic_data = {
        "software": "DeepAlpha-Quant Pro",
        "machine_id": machine_id,
        "expire_date": expire_date,
        "signature": signature
    }
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(lic_data, f, indent=4)
        
    print(f"🎉 授权文件已生成: {output_path}")
    print(f"🔑 绑定机器码: {machine_id}")
    print(f"📅 到期时间: {expire_date}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="DeepAlpha 授权发放工具")
    parser.add_argument("--mac", required=True, help="客户提供的机器码")
    parser.add_argument("--expire", default="2026-12-31", help="过期日期")
    parser.add_argument("--out", default="license.key", help="输出文件名")
    
    args = parser.parse_args()
    generate_key(args.mac, args.expire, args.out)
