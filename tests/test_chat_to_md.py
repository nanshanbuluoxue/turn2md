import unittest

from chat_to_md import convert, count_markdown_formulas, repair_plain_text


class ConversionTests(unittest.TestCase):
    def test_katex_inline_and_display(self):
        source = """
        <div><p>内联
          <span class="katex"><span class="katex-mathml"><math><semantics>
          <annotation encoding="application/x-tex">E=mc^2</annotation>
          </semantics></math></span><span class="katex-html">rendered</span></span>。
        </p>
        <span class="katex-display"><span class="katex"><span class="katex-mathml">
          <annotation encoding="application/x-tex">\\frac{a}{b}</annotation>
        </span><span class="katex-html">rendered fraction</span></span></span></div>
        """
        result = convert(source, "html")
        self.assertIn("$E=mc^2$", result)
        self.assertIn("$$\n\\frac{a}{b}\n$$", result)
        self.assertNotIn("rendered", result)

    def test_mathjax_3(self):
        source = """<p>x=<mjx-container display="false"><math><semantics>
        <annotation encoding="application/x-tex">\\sqrt{2}</annotation>
        </semantics></math></mjx-container></p>"""
        self.assertIn("$\\sqrt{2}$", convert(source, "html"))

    def test_plain_delimiters(self):
        source = r"行内 \(x_1+x_2\)，块级：\[\frac{1}{2}\]"
        result = repair_plain_text(source)
        self.assertIn("$x_1+x_2$", result)
        self.assertIn("$$\n\\frac{1}{2}\n$$", result)

    def test_count_markdown_formulas(self):
        md = "行内 $a+b$ 与 $c^2$，金额 \\$100 不算公式。\n\n$$\n\\int_0^1 x\\,dx\n$$\n"
        display_cnt, inline_cnt = count_markdown_formulas(md)
        self.assertEqual(display_cnt, 1)
        self.assertEqual(inline_cnt, 2)


if __name__ == "__main__":
    unittest.main()
