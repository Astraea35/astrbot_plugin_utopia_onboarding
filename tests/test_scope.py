"""Run with python -m unittest discover -s tests (no AstrBot runtime required)."""

import importlib
import json
import sys
import types
import unittest
from pathlib import Path

package = types.ModuleType("onboarding_test_source")
package.__path__ = [str(Path(__file__).resolve().parents[1])]
sys.modules[package.__name__] = package
intent = importlib.import_module(package.__name__ + ".intent_detection")
dialog = importlib.import_module(package.__name__ + ".dialog_context")
knowledge = importlib.import_module(package.__name__ + ".site_knowledge")


class WebsiteTests(unittest.TestCase):
    def test_world_page_keeps_document_ids_and_points_to_real_sections(self):
        page = """<main><div class="world-cover-caption"><h1>乌托邦</h1></div>
        <div id="connect"><div data-world-lines="utopia"><code>mc.example:1234</code></div>
        <a href="rules.html#trading">交易</a></div>
        <section id="gallery">图片</section></main>"""
        rules = '<main><h1>规则</h1><section id="trading">交易规则</section></main>'
        docs = knowledge.build_documents({"index.html": page, "rules.html": rules})
        self.assertEqual(len(docs), 3)
        routes = docs["官网_index_connect.txt"]
        self.assertTrue(routes["source_url"].endswith("utopia.html#connect"))
        self.assertIn("mc.example:1234", routes["chunks"][0])
        trading = docs["官网_rules_trading.txt"]["source_url"]
        self.assertTrue(trading.endswith("rules.html?world=all#trading"))
        self.assertIn(trading, routes["chunks"][0])
        with self.assertRaises(ValueError):
            knowledge.build_documents({"index.html": page.replace("utopia", "cobblemon")})


class ScopeTests(unittest.TestCase):
    def test_missing_maid_report_needs_help_context_or_explicit_self_report(self):
        self.assertFalse(dialog.reports_missing_maid("没装车万女仆", active=False))
        self.assertTrue(dialog.reports_missing_maid("没装车万女仆", active=True))
        self.assertTrue(dialog.reports_missing_maid("客户端提示缺少 touhou_little_maid", active=False))
        self.assertTrue(dialog.reports_missing_maid("Missing required mod: touhou_little_maid", active=False))
        for text in ("装车万女仆", "他说没装车万女仆", "你没装车万女仆", "没装车万女仆也能进"):
            with self.subTest(text=text):
                self.assertFalse(dialog.reports_missing_maid(text, active=True))

    def test_glass_armor_learning_still_requires_current_specific_phrase(self):
        result = intent.parse_answer_result(
            json.dumps(
                {
                    "should_reply": True,
                    "confidence": 0.99,
                    "answer": "请按官网合成并放入时装盔甲栏。",
                    "phrases": ["隐藏盔甲", "玻璃套怎么合成", "玻璃锭123456", "怎么"],
                }
            ),
            "怎么隐藏盔甲，玻璃套怎么合成？",
        )
        self.assertEqual(result["phrases"], ["隐藏盔甲", "玻璃套怎么合成"])

    def test_documented_clipping_help_accepts_specific_learning_phrase(self):
        text = "怎么解决攻击人物穿模的问题啊"
        self.assertFalse(dialog.is_outside_onboarding(text))
        result = intent.parse_answer_result(
            json.dumps(
                {
                    "should_reply": True,
                    "confidence": 0.99,
                    "answer": "如果使用YSM，按官网教程关闭第一人称玩家动画。",
                    "phrases": ["攻击人物穿模", "怎么解决"],
                }
            ),
            text,
        )
        self.assertTrue(result["is_help"])
        self.assertEqual(result["phrases"], ["攻击人物穿模"])

    def test_development_and_cosmetic_chat_stays_silent(self):
        for text in (
            "这些文件能不能转换成服务器版本的？",
            "这我用的光影问题吗，为啥月亮是这",
            "就一张正经的服务器地址卡，那你要什么样的图？",
            "这个Forge模组能移植到Fabric服务端吗？",
        ):
            with self.subTest(text=text):
                self.assertTrue(dialog.is_outside_onboarding(text))
                result = intent.parse_answer_result(
                    json.dumps(
                        {
                            "should_reply": True,
                            "confidence": 1,
                            "answer": "请重装整合包",
                            "phrases": [text],
                        }
                    ),
                    text,
                )
                self.assertFalse(result["is_help"])
                self.assertEqual(result["answer"], "")
                self.assertEqual(result["phrases"], [])

    def test_explicit_entry_failure_still_allows_help(self):
        for text in (
            "装了光影后游戏闪退，进不去服务器怎么办？",
            "服务器地址卡的地址连不上，连接失败",
            "适配这个mod后注册表同步失败，实体无法识别",
            "未绑定怎么办",
        ):
            with self.subTest(text=text):
                self.assertFalse(dialog.is_outside_onboarding(text))
                result = intent.parse_answer_result(
                    json.dumps(
                        {
                            "should_reply": True,
                            "confidence": 0.99,
                            "answer": "请提供完整报错",
                            "phrases": [],
                        }
                    ),
                    text,
                )
                self.assertTrue(result["is_help"])


if __name__ == "__main__":
    unittest.main()
