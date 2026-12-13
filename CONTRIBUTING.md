# Help shape ThomOS

The most useful starting point is one sentence someone might say and what you’d like the screen to do next.

> “How many sleeps until Saturday?” Show the number, then turn it into a row of little moons.

[Suggest an interaction](https://github.com/hooperalex/thomos-updates/issues/new?template=idea.md) or [report a problem](https://github.com/hooperalex/thomos-updates/issues/new?template=bug.md). A sketch, a clearer setup step or a report from a different laptop is welcome too.

## Try a first change offline

1. [Fork the repository](https://github.com/hooperalex/thomos-updates/fork), clone your fork and create a branch with `git switch -c beach-list`.
2. Open **Open display demo.html** in Chrome or Edge. Select **Checklist** and look at the sample message.
3. Find `Water bottle` in [demo/template.html](demo/template.html). Change one sample item or try a longer label. For changes to the renderer itself, edit [src/home.html](src/home.html).
4. From the repository root, run `python3 demo/build.py`. Reload the demo. Check **Checklist**, **Heart** and **Table** at wide and narrow window sizes. Include the rebuilt HTML if you changed its inputs.
5. Review your diff, commit the changed files and push your branch to your fork. [Open a pull request against main](https://github.com/hooperalex/thomos-updates/compare). Tell us what you tried, what happened and what you couldn’t test.

For voice or hardware changes, include the version and device type, and distinguish a simulated test from one on physical hardware. Maintainers review changes before signing an app update. Opening a pull request does not deploy anything.

## Keep family data private

GitHub issues and pull requests are public. Use invented examples. Leave out children’s names, faces, voices, transcripts, keys, settings, raw logs and configured disk images. If a problem involves sensitive data, keep those details out of the public report.

## Share a reusable screen

Start in the [screen editor](https://hooperalex.github.io/thomos-updates/create.html). Submit the downloaded JSON under templates with an invented example and explain when an agent should use it. Run the [template checks](TEMPLATES.md) before submitting. To change the runtime, use the [code explorer](https://hooperalex.github.io/thomos-updates/code.html) and [developer checks](guide/VERIFY.md).

[How documentation follows a release](guide/Releases.md)
