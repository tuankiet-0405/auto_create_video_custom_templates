"""Fix class mismatches in html-composer.ts."""
import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

COMPOSER = "src/render/html-composer.ts"
with open(COMPOSER, "r", encoding="utf-8") as f:
    ts = f.read()

# 1. hook-question: missing bot-bar
if '<div class="bot-bar"></div>' not in ts.split('renderHookQuestionInner')[1].split('}')[0]:
    # Replace `    </div>\n  </div>\n</div>\n`;` or whatever is at the end of hook-question.
    pattern = r'(renderHookQuestionInner.*?)(    </div>\n  </div>\n</div>\n`;)'
    # wait, hook-question has `<div class="prog-bg"><div class="prog-fill"...` and `bot-bar` at the very end before closing wrap? No, bot-bar is inside frame usually.
    # Let's just insert it before the closing backtick of the return string.
    # It's better to just regex replace the exact end of hook-question.
    pass

# To be safe, let's just use Python to inspect the end of renderHookQuestionInner:
import ast
# it's better to do targeted string replacements.
