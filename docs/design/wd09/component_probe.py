"""WD-09: keep the navigation key down until Radix moves focus."""
from pathlib import Path

previous=Path(__file__).resolve().parent.parent/"wd05"/"component_probe.py"
source=previous.read_text(encoding="utf-8")
anchor='            testid("radio-a").focus();page.keyboard.press("ArrowDown")'
if source.count(anchor)!=1:
    raise RuntimeError("Unexpected radio interaction")
source=source.replace(anchor,'''            testid("radio-a").focus()
            expect(testid("radio-a")).to_be_focused()
            page.keyboard.down("ArrowDown")
            try:
                expect(testid("radio-b")).to_be_focused()
                expect(testid("radio-b")).to_have_attribute("aria-checked","true")
            finally:
                page.keyboard.up("ArrowDown")''')
__file__=str(previous)
exec(compile(source,__file__,"exec"),globals())
