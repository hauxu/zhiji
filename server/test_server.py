#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""服务端纯函数/接口轻量测试：不依赖第三方库、不起真实端口。

运行：python -m unittest -v test_server.py（在 server/ 目录下）
覆盖：口令校验（PBKDF2 与旧 SHA-256）、明文留言拒绝、空留言拒绝、
加密留言写入、report_event 空文本空操作、评价系统消息固定文案。
"""
import importlib.util
import os
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "server", os.path.join(HERE, "server.py"))
server = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(server)


class ServerApiTest(unittest.TestCase):
    def setUp(self):
        # 清空模块内存状态，每个用例独立注入账号/房间。
        server._accounts.clear()
        server._tokens.clear()
        server._rooms.clear()
        server._snapshots.clear()
        server._token_devices.clear()
        self.aid, self.partner = "aid-1", "aid-2"
        self.token = "x" * 40
        server._tokens[self.token] = self.aid
        server._accounts["u1"] = {
            "accountId": self.aid,
            "username": "a@example.com",
            "tokens": [self.token],
        }
        server._accounts[self.partner] = {
            "accountId": self.partner,
            "username": "b@example.com",
            "tokens": [],
        }
        self.room = {
            "roomId": "r1",
            "members": [self.aid, self.partner],
            "messages": [],
            "comments": [],
            "memberInfo": {
                self.aid: {"name": "小王"},
                self.partner: {"name": "小李"},
            },
        }
        server._rooms["r1"] = self.room

    # ---------- 口令校验 ----------

    def test_password_pbkdf2_ok_and_wrong(self):
        salt = server.secrets.token_hex(8)
        rec = {"passHash": server._hash_password("secret", salt)}
        self.assertTrue(server._verify_password(rec, "secret"))
        self.assertFalse(server._verify_password(rec, "wrong"))

    def test_password_legacy_sha256(self):
        rec = {"salt": "abc", "passHash": server._hash("abc", "secret")}
        self.assertTrue(server._verify_password(rec, "secret"))
        self.assertFalse(server._verify_password(rec, "nope"))

    # ---------- 留言 ----------

    def test_plaintext_message_rejected(self):
        with self.assertRaises(server.ApiError) as ctx:
            server.api_send_message(
                {"token": self.token, "text": "hello", "enc": False}, "127.0.0.1")
        self.assertEqual(str(ctx.exception), "消息必须加密传输")

    def test_empty_message_rejected(self):
        with self.assertRaises(server.ApiError) as ctx:
            server.api_send_message(
                {"token": self.token, "text": "   ", "enc": True}, "127.0.0.1")
        self.assertEqual(str(ctx.exception), "消息不能为空")

    def test_encrypted_message_written(self):
        res = server.api_send_message(
            {"token": self.token, "text": "ciphertext-1", "enc": True},
            "127.0.0.1")
        self.assertEqual(res["message"]["text"], "ciphertext-1")
        self.assertTrue(res["message"]["enc"])

    # ---------- report_event ----------

    def test_report_event_empty_text_noop(self):
        before = len(self.room["messages"])
        server.api_report_event({"token": self.token, "text": ""}, "127.0.0.1")
        self.assertEqual(len(self.room["messages"]), before)

    # 注：客户端仓库目前没有 reportEvent 调用点（见审计 Z2-005）。
    # 当前服务端按文本落系统消息；待客户端接入固定事件集合后，
    # 再补服务端白名单/模板校验，并同步收紧本用例。
    def test_report_event_status_quo(self):
        server.api_report_event(
            {"token": self.token, "text": "某人完成了任务"}, "127.0.0.1")
        last = self.room["messages"][-1]
        self.assertEqual(last["kind"], "system")
        self.assertEqual(last["text"], "某人完成了任务")

    # ---------- 评价 ----------

    def test_comment_system_message_fixed_label(self):
        server.api_add_comment({
            "token": self.token,
            "targetOwnerAccountId": self.partner,
            "targetKind": "journal",
            "text": "评价正文密文",
            "displayTitle": "标题密文",
            "enc": True,
        }, "127.0.0.1")
        sys_msgs = [m for m in self.room["messages"] if m["kind"] == "system"]
        self.assertTrue(sys_msgs)
        sys_msg = sys_msgs[-1]
        self.assertIn("日记", sys_msg["text"])
        self.assertNotIn("评价正文密文", sys_msg["text"])

    # ---------- 安全与同步 ----------

    def test_prehash_skips_too_long_password(self):
        payload = {"username": "a@b.c", "password": "x" * 2000}
        server._prehash_register(payload)
        self.assertIsNone(payload["_prepared"])
        server._prehash_login(payload)
        self.assertIsNone(payload["_prepared"])

    def _with_temp_data_dir(self):
        old = server.DATA_DIR
        self._tmp = tempfile.TemporaryDirectory()
        server.DATA_DIR = server.Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)
        self.addCleanup(setattr, server, "DATA_DIR", old)

    def test_sync_want_latest_picks_newest_slot(self):
        self._with_temp_data_dir()
        server._snapshots[self.aid] = {"devices": {
            "old": {"data": {"v": 2, "shared_enc": True, "shared": "old"},
                    "updatedAt": 100},
            "new": {"data": {"v": 2, "shared_enc": True, "shared": "new"},
                    "updatedAt": 200},
        }}
        res = server.api_sync(
            {"token": self.token, "device": "old", "wantLatest": True},
            "127.0.0.1")
        self.assertEqual(res["serverSnapshot"]["shared"], "new")

    def test_partner_snapshot_hides_private_package(self):
        self._with_temp_data_dir()
        server._rooms["r1"]["messages"] = []
        server._rooms["r1"]["comments"] = []
        server._snapshots[self.partner] = {"devices": {
            "p-dev": {"updatedAt": 300, "data": {
                "v": 2,
                "priv": {"journal": {"_encrypted": "private-secret"}},
                "shared_enc": True,
                "shared": "cipher-shared",
                "shared_key": "couple",
                "shared_kid": "kid1",
            }},
        }}
        res = server.api_sync(
            {"token": self.token, "device": "my-dev"}, "127.0.0.1")
        data = res["partnerSnapshot"]["data"]
        self.assertNotIn("priv", data)
        self.assertEqual(data["shared"], "cipher-shared")
        self.assertEqual(data["shared_kid"], "kid1")


if __name__ == "__main__":
    unittest.main()
