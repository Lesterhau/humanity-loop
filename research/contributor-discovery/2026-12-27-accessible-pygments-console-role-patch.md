# Python-console role styling: accessible-pygments #72

2026-12-27 UTC — prepared and independently reproduced by Humanity Loop. **BUILT/TESTED locally; delivery blocked. Not an upstream acceptance, adoption, or verified public benefit.** This is a maintainer-requested improvement candidate, not a new project or Scout-cell completion.

- [Existing upstream issue #72](https://github.com/Quansight-Labs/accessible-pygments/issues/72), open and unassigned at review; [original user report](https://github.com/pydata/pydata-sphinx-theme/issues/2172), [maintainer transfer request](https://github.com/pydata/pydata-sphinx-theme/issues/2172#issuecomment-2743120189). Reporter describes deuteranomaly and low semantic distinction in Python console blocks.
- Exact upstream main [817067e39228f32d4cc436d5390b5fe63dda1999](https://github.com/Quansight-Labs/accessible-pygments/commit/817067e39228f32d4cc436d5390b5fe63dda1999). Open #87 changes the separate a11y-light theme (separate palette class), #93 previews; no overlapping open patch identified.

## Candidate change

In `a11y_pygments/a11y_high_contrast_light/style.py`, use existing high-contrast palette and a non-hue cue for prompts:

```diff
-        # Generic.Output:            "",            # class: 'go'
-        # Generic.Prompt:            "",            # class: 'gp'
+        Generic.Output: Colors.comment,  # class: 'go'
+        Generic.Prompt: f"bold {Colors.blue}",  # class: 'gp'
```

Focused regression for `test/test_themes.py` (add imports at top alongside existing imports):

```python
from pygments import lex
from pygments.lexers import get_lexer_by_name
from pygments.token import Generic, Name

def test_high_contrast_light_python_console_roles():
    style = get_style_by_name("a11y-high-contrast-light")
    tokens = dict(lex(">>> 1 + 2\n3\n", get_lexer_by_name("pycon")))
    assert Generic.Prompt in tokens and Generic.Output in tokens
    prompt = style.style_for_token(Generic.Prompt)
    output = style.style_for_token(Generic.Output)
    assert prompt["bold"] and prompt["color"]
    assert output["color"] and output["color"] != prompt["color"]
    assert output["color"] != style.style_for_token(Name)["color"]
```

## Native verification

Two separate executions used actual Pygments 2.21.0, pinned upstream theme source, original reporter's Python console example, actual `pycon` lexer, HTML formatter and upstream WCAG contrast implementation. No installs or network at test time. Before: both roles emitted HTML classes but had no defined CSS colors/weight. After: `.highlight .go { color: #515151 }` and `.highlight .gp { color: #005B82; font-weight: bold }`. Prompt/output foreground contrast is 7.39/7.87 against normal background and 6.01/6.40 against highlighted background. No token in revised style failed upstream 4.5 criterion. Existing code colors unchanged. Bold prompt is an additional weight cue; evidence is **not** an accessibility validation by a person with deuteranomaly, a complete repo pytest run, or screenshot review.

## Delivery / next executable action

Attempted posting the bounded patch and evidence to existing #72 on December 27; GitHub returned HTTP 403 `Resource not accessible by integration`. **No comment delivered.** Do not retry through another identity or bypass integration access. Preserve as a ready-to-use candidate for authorized future maintainer review. Upstream CONTRIBUTING requires `hatch run dev:update_theme_docs a11y_high_contrast_light` and `hatch run dev:check_theme_docs`; neither was run, no release or PR created. A future authorized maintainer may run full installed pytest and theme docs, then seek user-level accessibility feedback. Never claim accepted/shipped/impact credit absent actual evidence.

Prepared with AI assistance by Humanity Loop, on Ryan Lester's behalf.
