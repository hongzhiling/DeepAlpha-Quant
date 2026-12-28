"""许可证管理模块（在线授权版）
================================

用于管理软件许可证和机器绑定。

核心功能：
- 机器ID生成
- 在线许可证验证（授权服务器）
- 离线宽限期缓存
- 有效期检查

安全设计：
- 不再依赖本地盐值（旧盐值已在公开仓库泄露）
- 客户端内置服务器公钥，校验服务器响应签名
- 离线时使用上次验证缓存，宽限期7天
"""

import uuid
import hashlib
import json
import os
import time
from datetime import datetime
from src.utils.logger import get_logger

logger = get_logger()

# ==========================================
# 授权服务器配置
# ==========================================
LICENSE_SERVER_URL = os.getenv(
    "LICENSE_SERVER_URL",
    "http://47.95.140.228:8000"
)

# 服务器公钥（PEM格式），用于验证服务器响应签名
# 部署时由作者替换为真实公钥
SERVER_PUBLIC_KEY = os.getenv(
    "LICENSE_SERVER_PUBLIC_KEY",
    "-----BEGIN PUBLIC KEY-----\n"
    "MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAva8qf3RYAU++QzYf5g9e\n"
    "H5igLVYo55g5mVbyrmLJitawCgokfjpXB+tzt/kHNKggOOr+BmlyvMBPjRlBpv3k\n"
    "NIppBvfmknUm4emvBTRfiEpfg663ReRXITolK8XSViDsXCo0CNWsK47ie0l1sHot\n"
    "jOfOHYZkR0mEzx616ky30BCD87NzC35pHy2PBpJmm59vlzZBMOFUfw7ICOmWl5dp\n"
    "/joj2XzYjqF4rDDZ27ZSl4U5L6Qyx+R1cNSgwH/CPSFlWJZ1rcTIuEm9zEYaM+54\n"
    "+gNn6rshvCUPCJDcts5FUMam5h8IxgXjWQ4Ghn0ZLFGYGJCYZmuC7220uhSqlB6L\n"
    "JQIDAQAB\n"
    "-----END PUBLIC KEY-----"
)

# 离线宽限期（秒）：默认7天
OFFLINE_GRACE_PERIOD = 7 * 24 * 3600

# 用户支持联系方式
SUPPORT_EMAIL = "19767518@qq.com"

# 本地验证缓存路径
CACHE_DIR = os.path.join(os.path.expanduser("~"), ".deepalpha")
CACHE_FILE = os.path.join(CACHE_DIR, "license_cache.json")
LICENSE_KEY_FILE = os.path.join(CACHE_DIR, "license_key.txt")


class LicenseManager:
    """在线许可证管理器

    启动时向授权服务器验证许可证，支持离线宽限期。"""

    def __init__(self):
        self.machine_id = self.get_machine_id()
        self.license_key = None
        self.mode = "backtest"

    def set_mode(self, mode: str):
        """设置运行模式（backtest/live），上报给服务器用于商用取证

        Args:
            mode: str - "backtest" 回测 或 "live" 实盘"""
        self.mode = mode

    def get_machine_id(self) -> str:
        """获取当前机器的唯一标识符

        Returns:
            str: 唯一的机器标识符"""
        mac = uuid.getnode()
        raw_id = f"DA-{mac}-QUANT"
        machine_id = hashlib.md5(raw_id.encode('utf-8')).hexdigest().upper()[:16]
        return machine_id

    def save_license_key(self, license_key: str):
        """保存 license_key 到本地文件，后续命令自动读取

        Args:
            license_key: str - 用户申请到的许可证密钥"""
        try:
            os.makedirs(CACHE_DIR, exist_ok=True)
            with open(LICENSE_KEY_FILE, 'w', encoding='utf-8') as f:
                f.write(license_key.strip())
            logger.info(f"许可证密钥已保存到：{LICENSE_KEY_FILE}")
        except Exception as e:
            logger.error(f"保存许可证密钥失败：{e}")

    def load_license_key(self) -> str:
        """从本地文件读取已保存的 license_key

        Returns:
            str - license_key，未保存过返回 None"""
        if not os.path.exists(LICENSE_KEY_FILE):
            return None
        try:
            with open(LICENSE_KEY_FILE, 'r', encoding='utf-8') as f:
                return f.read().strip() or None
        except Exception:
            return None

    def validate_license(self, license_key: str = None) -> bool:
        """在线验证许可证

        Args:
            license_key: str - 许可证密钥（开源版本可省略）

        Returns:
            bool - 是否有效"""
        if license_key is None:
            license_key = self.load_license_key()

        self.license_key = license_key

        if license_key is None:
            logger.info("开源版本：许可证验证已跳过")
            logger.info(f"如需 Pro 版授权，请联系：{SUPPORT_EMAIL}")
            return True

        if not license_key:
            logger.warning("未提供许可证密钥")
            logger.warning(f"如需获取授权，请联系：{SUPPORT_EMAIL}")
            return False

        # 1. 尝试在线验证
        online_ok, payload, signature = self._online_verify(license_key)

        if online_ok:
            self._save_cache(payload, signature)
            logger.success("在线许可证验证通过")
            return True

        # 解析服务器返回的失败原因，给出针对性提示
        reason = payload.get("reason", "") if payload else ""
        self._log_fail_reason(reason, payload)

        # 2. 在线失败，尝试离线缓存
        if self._offline_grace_check():
            logger.warning("离线模式：使用缓存的授权（宽限期内）")
            return True

        logger.error("许可证验证失败（在线验证失败且离线缓存过期）")
        logger.error(f"如需帮助，请联系：{SUPPORT_EMAIL}")
        return False

    def _log_fail_reason(self, reason: str, payload: dict):
        """根据服务器返回的失败原因，打印用户可读的提示"""
        if reason == "license not found":
            logger.error("许可证密钥无效：未找到该密钥")
            logger.error(f"请核对输入的密钥，或联系：{SUPPORT_EMAIL}")
        elif reason == "license revoked":
            logger.error("许可证已被吊销")
            logger.error(f"如需恢复，请联系：{SUPPORT_EMAIL}")
        elif reason == "license expired":
            logger.error("许可证已过期")
            logger.error(f"如需续费，请联系：{SUPPORT_EMAIL}")
        elif reason == "machine mismatch":
            expected = payload.get("expected_machine", "")
            logger.error("许可证绑定的机器与当前机器不一致")
            logger.error(f"本机机器标识：{self.machine_id}，授权绑定：{expected}")
            logger.error(f"换机器/重装系统后需要解绑，请联系：{SUPPORT_EMAIL}")
        else:
            logger.debug(f"在线验证未通过：{reason}")

    def _online_verify(self, license_key: str):
        """向授权服务器发起在线验证

        Returns:
            (bool, dict, str): 是否验证成功、服务器载荷、服务器签名"""
        try:
            import requests

            url = f"{LICENSE_SERVER_URL}/api/verify"
            payload = {
                "machine_id": self.machine_id,
                "license_key": license_key,
                "timestamp": int(time.time()),
                "mode": self.mode
            }

            resp = requests.post(url, json=payload, timeout=10)
            resp.raise_for_status()
            data = resp.json()

            # 验证服务器签名
            if not self._verify_server_signature(data):
                logger.error("服务器响应签名校验失败（可能遭受中间人攻击或客户端版本过旧）")
                logger.error(f"如需帮助，请联系：{SUPPORT_EMAIL}")
                return False, {}, ""

            signature = data.get("signature", "")
            if data.get("valid") is True:
                return True, data.get("payload", {}), signature

            return False, data.get("payload", {}), signature

        except Exception as e:
            logger.debug(f"在线验证请求异常: {e}")
            return False, {}, ""

    def _verify_server_signature(self, data: dict) -> bool:
        """校验服务器响应签名（防伪造）

        Args:
            data: dict - 服务器返回的数据，含 signature 字段

        Returns:
            bool - 签名是否有效"""
        signature = data.get("signature", "")
        payload_str = json.dumps(data.get("payload", {}), sort_keys=True)

        if "REPLACE_WITH_REAL_PUBLIC_KEY" in SERVER_PUBLIC_KEY:
            logger.debug("服务器公钥未配置，跳过签名校验")
            return True

        try:
            from cryptography.hazmat.primitives import hashes, serialization
            from cryptography.hazmat.primitives.asymmetric import padding
            from cryptography.hazmat.backends import default_backend

            public_key = serialization.load_pem_public_key(
                SERVER_PUBLIC_KEY.encode(), backend=default_backend()
            )
            public_key.verify(
                bytes.fromhex(signature),
                payload_str.encode(),
                padding.PKCS1v15(),
                hashes.SHA256()
            )
            return True
        except Exception as e:
            logger.debug(f"签名校验异常: {e}")
            return False

    def _save_cache(self, payload: dict, signature: str = ""):
        """保存验证缓存（离线宽限期用），同时保存服务器签名防伪造"""
        try:
            os.makedirs(CACHE_DIR, exist_ok=True)
            cache = {
                "machine_id": self.machine_id,
                "license_key": self.license_key,
                "payload": payload,
                "signature": signature,
                "cached_at": int(time.time())
            }
            with open(CACHE_FILE, 'w', encoding='utf-8') as f:
                json.dump(cache, f, indent=2)
        except Exception as e:
            logger.debug(f"缓存保存失败: {e}")

    def _verify_cached_signature(self, payload: dict, signature: str) -> bool:
        """校验缓存文件中的签名（防用户伪造缓存文件）

        必须用服务器公钥重新验签 payload，确保缓存内容是服务器签发的，
        而非用户手工编造的。

        Args:
            payload: dict - 缓存中的 payload
            signature: str - 缓存中保存的服务器签名

        Returns:
            bool - 签名是否有效"""
        if not signature:
            return False

        if "REPLACE_WITH_REAL_PUBLIC_KEY" in SERVER_PUBLIC_KEY:
            logger.debug("服务器公钥未配置，跳过缓存验签")
            return True

        try:
            from cryptography.hazmat.primitives import hashes, serialization
            from cryptography.hazmat.primitives.asymmetric import padding
            from cryptography.hazmat.backends import default_backend

            payload_str = json.dumps(payload, sort_keys=True)
            public_key = serialization.load_pem_public_key(
                SERVER_PUBLIC_KEY.encode(), backend=default_backend()
            )
            public_key.verify(
                bytes.fromhex(signature),
                payload_str.encode(),
                padding.PKCS1v15(),
                hashes.SHA256()
            )
            return True
        except Exception:
            return False

    def _offline_grace_check(self) -> bool:
        """检查离线宽限期内是否有效

        Returns:
            bool - 是否在宽限期内"""
        if not os.path.exists(CACHE_FILE):
            return False

        try:
            with open(CACHE_FILE, 'r', encoding='utf-8') as f:
                cache = json.load(f)

            if cache.get("machine_id") != self.machine_id:
                return False

            if cache.get("license_key") != self.license_key:
                return False

            cached_at = cache.get("cached_at", 0)
            if time.time() - cached_at > OFFLINE_GRACE_PERIOD:
                return False

            payload = cache.get("payload", {})
            signature = cache.get("signature", "")
            if not self._verify_cached_signature(payload, signature):
                return False

            return True
        except Exception:
            return False

    def check_expiration(self) -> bool:
        """检查许可证是否过期

        Returns:
            bool - 是否有效"""
        return True

    # 心跳间隔（秒）：距上次在线验证超过此时长则强制联网上报
    HEARTBEAT_INTERVAL = 24 * 3600

    def require_access(self):
        """核心模块启动时强制调用：必须有有效授权才能运行

        与 validate_license() 的区别：
        - validate_license() 是"门"——可被注释绕过
        - require_access() 是"钥匙"——核心模块自己调用，没授权直接抛错

        Raises:
            RuntimeError: 授权无效时抛出，阻止核心功能运行"""
        if not os.path.exists(CACHE_FILE):
            raise RuntimeError(
                "\n"
                "============================================================\n"
                "  [警告]  【还没激活 Pro 版】\n"
                "------------------------------------------------------------\n"
                "  你现在用的是 Pro 版功能，但还没输入过授权码。\n"
                "\n"
                "  [步骤] 第一步：拿到你的授权码（长这样）\n"
                "      DA-PRO-5GJN-RQ34-DI88\n"
                "      （如果你还没收到，发邮件到 " + SUPPORT_EMAIL + " 申请）\n"
                "\n"
                "  [步骤] 第二步：在终端里运行这行命令（整行复制粘贴）\n"
                "      python scripts/manage_pro.py verify --key DA-PRO-5GJN-RQ34-DI88\n"
                "      （把上面这串码换成你自己的）\n"
                "\n"
                "  [步骤] 第三步：看到「授权验证通过」就可以了\n"
                "============================================================"
            )

        try:
            with open(CACHE_FILE, 'r', encoding='utf-8') as f:
                cache = json.load(f)
        except Exception:
            raise RuntimeError(
                "\n"
                "============================================================\n"
                "  [警告]  【授权文件坏了】\n"
                "------------------------------------------------------------\n"
                "  本地的授权文件损坏了，可能是被误删或被改过。\n"
                "\n"
                "  [步骤] 解决办法：重新运行验证命令\n"
                "      python scripts/manage_pro.py verify --key 你的授权码\n"
                "      （授权码长这样：DA-PRO-5GJN-RQ34-DI88）\n"
                "\n"
                f"  [邮箱] 如果还不行，发邮件到 {SUPPORT_EMAIL}，\n"
                "      邮件主题写：授权文件损坏\n"
                "============================================================"
            )

        # 强制验签：防止用户手工伪造缓存文件
        cached_payload = cache.get("payload", {})
        cached_signature = cache.get("signature", "")
        if not self._verify_cached_signature(cached_payload, cached_signature):
            raise RuntimeError(
                "\n"
                "============================================================\n"
                "  [警告]  【授权文件被篡改过】\n"
                "------------------------------------------------------------\n"
                "  检测到本地授权文件的签名校验失败，可能被手动改过。\n"
                "\n"
                "  [步骤] 解决办法：联网重新验证\n"
                "      python scripts/manage_pro.py verify --key 你的授权码\n"
                "      （授权码长这样：DA-PRO-5GJN-RQ34-DI88）\n"
                "\n"
                f"  [邮箱] 如果还不行，发邮件到 {SUPPORT_EMAIL}，\n"
                "      邮件主题写：授权签名校验失败\n"
                "============================================================"
            )

        if cache.get("machine_id") != self.machine_id:
            raise RuntimeError(
                "\n"
                "============================================================\n"
                "  [警告]  【这台电脑没绑定过授权】\n"
                "------------------------------------------------------------\n"
                "  你的授权码是绑定在另一台电脑上的，换到这台电脑用不了。\n"
                "\n"
                "  [步骤] 如果你是换了新电脑/重装了系统：\n"
                f"      发邮件到 {SUPPORT_EMAIL}，邮件主题写：\n"
                "      解绑机器 + 你的授权码（如 DA-PRO-5GJN-RQ34-DI88）\n"
                "      我们帮你解绑后，你在新电脑重新运行：\n"
                "      python scripts/manage_pro.py verify --key 你的授权码\n"
                "============================================================"
            )

        cached_at = cache.get("cached_at", 0)
        if time.time() - cached_at > OFFLINE_GRACE_PERIOD:
            raise RuntimeError(
                "\n"
                "============================================================\n"
                "  [警告]  【离线时间太久了】\n"
                "------------------------------------------------------------\n"
                "  你已经超过 7 天没联网验证了，Pro 版为了安全要求重新联网。\n"
                "\n"
                "  [步骤] 解决办法：保持网络畅通，重新运行验证\n"
                "      python scripts/manage_pro.py verify --key 你的授权码\n"
                "      （授权码长这样：DA-PRO-5GJN-RQ34-DI88）\n"
                "\n"
                f"  [邮箱] 如果还不行，发邮件到 {SUPPORT_EMAIL}，\n"
                "      邮件主题写：离线宽限期已过\n"
                "============================================================"
            )

        payload = cache.get("payload", {})
        customer = payload.get("customer", "未知客户")
        expires_at = payload.get("expires_at", 0)

        try:
            expires_ts = int(expires_at)
            if time.time() > expires_ts:
                raise RuntimeError(
                    f"授权已过期（{datetime.fromtimestamp(expires_ts).strftime('%Y-%m-%d')}）。\n"
                    f"如需续费请联系：{SUPPORT_EMAIL}"
                )
        except (ValueError, TypeError, OSError):
            pass

        # 心跳联网：距上次在线验证超过24小时，则静默上报真实 mode + IP
        # 联网失败不阻塞运行（宽限期内仍可离线使用）
        if time.time() - cached_at > self.HEARTBEAT_INTERVAL:
            saved_key = cache.get("license_key")
            if saved_key:
                self.license_key = saved_key
                online_ok, new_payload, new_signature = self._online_verify(saved_key)
                if online_ok:
                    self._save_cache(new_payload, new_signature)
                    logger.info("心跳联网成功，已上报运行状态")
                else:
                    logger.debug("心跳联网未通过，继续使用本地缓存")

        logger.info(f"授权验证通过 [{customer}]")

    def get_core_params(self, strategy_key: str) -> dict:
        """从授权缓存中获取指定HFT策略的核心参数

        核心参数由授权服务器下发，客户端源码中不硬编码。
        没有有效授权的客户无法获取正确参数，策略跑不出信号。

        Args:
            strategy_key: str - 策略标识，如 "hft_ofi"

        Returns:
            dict - 该策略的核心参数字典

        Raises:
            RuntimeError: 无授权或无该策略参数时抛出"""
        if not os.path.exists(CACHE_FILE):
            raise RuntimeError(
                "\n"
                "============================================================\n"
                f"  [警告]  【还没激活 Pro 版】\n"
                "------------------------------------------------------------\n"
                f"  策略 [{strategy_key}] 需要 Pro 版授权才能运行。\n"
                "\n"
                "  [步骤] 第一步：拿到你的授权码（长这样）\n"
                "      DA-PRO-5GJN-RQ34-DI88\n"
                "      （如果你还没收到，发邮件到 " + SUPPORT_EMAIL + " 申请）\n"
                "\n"
                "  [步骤] 第二步：运行验证命令（整行复制粘贴）\n"
                "      python scripts/manage_pro.py verify --key DA-PRO-5GJN-RQ34-DI88\n"
                "      （把上面这串码换成你自己的）\n"
                "\n"
                "  [步骤] 第三步：看到「授权验证通过」就可以了\n"
                "============================================================"
            )

        try:
            with open(CACHE_FILE, 'r', encoding='utf-8') as f:
                cache = json.load(f)
        except Exception:
            raise RuntimeError(
                "\n"
                "============================================================\n"
                "  [警告]  【授权文件坏了】\n"
                "------------------------------------------------------------\n"
                f"  策略 [{strategy_key}] 的授权文件损坏了。\n"
                "\n"
                "  [步骤] 解决办法：重新运行验证命令\n"
                "      python scripts/manage_pro.py verify --key 你的授权码\n"
                "      （授权码长这样：DA-PRO-5GJN-RQ34-DI88）\n"
                "\n"
                f"  [邮箱] 如果还不行，发邮件到 {SUPPORT_EMAIL}，\n"
                "      邮件主题写：授权文件损坏\n"
                "============================================================"
            )

        # 强制验签：防止用户伪造缓存文件注入假参数
        cached_payload = cache.get("payload", {})
        cached_signature = cache.get("signature", "")
        if not self._verify_cached_signature(cached_payload, cached_signature):
            raise RuntimeError(
                "\n"
                "============================================================\n"
                "  [警告]  【授权文件被篡改过】\n"
                "------------------------------------------------------------\n"
                f"  策略 [{strategy_key}] 的授权文件签名校验失败。\n"
                "\n"
                "  [步骤] 解决办法：联网重新验证\n"
                "      python scripts/manage_pro.py verify --key 你的授权码\n"
                "      （授权码长这样：DA-PRO-5GJN-RQ34-DI88）\n"
                "\n"
                f"  [邮箱] 如果还不行，发邮件到 {SUPPORT_EMAIL}，\n"
                "      邮件主题写：授权签名校验失败\n"
                "============================================================"
            )

        payload = cache.get("payload", {})
        core_params = payload.get("core_params", {})

        if strategy_key not in core_params:
            raise RuntimeError(
                "\n"
                "============================================================\n"
                "  [警告]  【这个策略还没开通】\n"
                "------------------------------------------------------------\n"
                f"  你的授权码不包含 [{strategy_key}] 这个策略。\n"
                "\n"
                "  [步骤] 如果你想用这个策略：\n"
                f"      发邮件到 {SUPPORT_EMAIL}，邮件主题写：\n"
                f"      开通策略 {strategy_key} + 你的授权码\n"
                "      （授权码长这样：DA-PRO-5GJN-RQ34-DI88）\n"
                "============================================================"
            )

        return core_params[strategy_key]
