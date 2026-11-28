# Contributing to Carozerra G15 v2 Port

Thanks for your interest in contributing! This is a fork of [youxufkhan/carozerra](https://github.com/youxufkhan/carozerra) focused on G15 v2 Logitech keyboard support.

---

## Before You Start

This is a **fork**, not the original project. Please consider:

1. **For original Carozerra issues** → Contribute to [youxufkhan/carozerra](https://github.com/youxufkhan/carozerra)
2. **For G15 v2 specific features** → Contribute here
3. **For general improvements** → Can contribute to either (preferably original)

---

## How to Contribute

### Report a Bug

1. Run the diagnostic tool:
   ```powershell
   python diagnose_g15.py
   ```

2. Create an issue with:
   - Your Windows/OS version
   - Python version (`python --version`)
   - Diagnostic output
   - Clear description of the problem
   - Steps to reproduce

### Suggest a Feature

1. Check if it's G15 v2 specific or general
2. If G15 v2 specific: open an issue here
3. If general: consider contributing to original project
4. Include use case and expected behavior

### Submit Code Changes

1. **Fork this repository**
   ```
   github.com/fretslapper97/G15_Carozerra
   ```

2. **Create a feature branch**
   ```powershell
   git checkout -b feature/my-feature
   git checkout -b fix/my-bugfix
   ```

3. **Make your changes**
   - Keep commits atomic (one logical change per commit)
   - Write clear commit messages
   - Include docstrings for functions
   - Follow PEP 8 style guide

4. **Test thoroughly**
   ```powershell
   # Test animation playback
   python -m g15v2.player_g15 --clip assets/clips/alt_airship.lkd
   
   # Run diagnostics
   python diagnose_g15.py
   
   # Test all patterns
   python test_patterns.py
   ```

5. **Submit a pull request**
   - Clear title and description
   - Link any related issues
   - Include testing notes
   - Windows version tested on

---

## Commit Message Style

Good commit messages help everyone understand your changes:

```
Brief one-line summary (50 chars max)

Longer explanation if needed. Explain:
- What you changed
- Why you changed it
- How it fixes the problem

Fixes #123
Co-authored-by: Name <email@example.com>
```

Example:
```
Add threshold/invert button feedback

Previously L3 and L4 button presses were silent. Now they print
to console when threshold or polarity changes, making it clear
the buttons are working during animation playback.

Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>
```

---

## Code Style Guidelines

### Python
- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/)
- Use 4-space indentation
- Max line length: 100 characters
- Use type hints where possible

### Documentation
- Docstrings for all functions
- Comments for complex logic
- Clear variable names
- README updates for new features

### Git
- Meaningful commit messages
- One feature/fix per commit
- Rebase before submitting PR (keep history clean)
- Include trailers: `Co-authored-by`, `Fixes`, etc.

---

## Testing Checklist

Before submitting a PR, verify:

- [ ] Code follows PEP 8
- [ ] No breaking changes to existing features
- [ ] Animation playback still works
- [ ] All buttons still respond
- [ ] `python diagnose_g15.py` runs without errors
- [ ] `python test_patterns.py` displays all patterns
- [ ] New features have clear documentation
- [ ] Commit messages are clear and atomic

---

## Areas for Contribution

### High Priority
- **Windows 10 compatibility testing** (currently on Windows 11)
- **Linux support** (requires libhidapi-dev)
- **macOS support** (G15 v2 may not be available)
- **Error messages** (make them clearer for users)

### Medium Priority
- **Performance optimization** (beyond current caching)
- **Additional clip effects** (threshold, dithering modes)
- **On-screen display** (LCD info overlay)
- **Logging/debugging** (better diagnostic output)

### Nice to Have
- **Custom button bindings**
- **Clip playlists**
- **Configuration files**
- **WebSocket control** (remote playback)

---

## Questions?

- Check [G15_SETUP.md](./G15_SETUP.md) for setup help
- Check [PROJECT_COMPLETE.md](./PROJECT_COMPLETE.md) for technical details
- Review existing issues and PRs
- Ask in a new issue

---

## Code of Conduct

- Be respectful and inclusive
- No harassment or discrimination
- Constructive feedback only
- Follow the spirit of open source

---

## Relationship to Original Project

This is a **fork** that:
- Maintains the original MIT license
- Credits the original author (youxufkhan)
- Adds G15 v2 specific features
- May diverge from original in some areas

If your contribution is:
- **G15 v2 specific** → Best here
- **General improvement** → Consider original repo
- **Both** → Consider contributing to original first

---

## Legal Notes

By contributing, you agree that:
- Your contributions will be licensed under MIT
- Original Carozerra project retains its copyright
- You have rights to your contributed code
- You understand the fork relationship

See [LICENSE](./LICENSE) and [CONTRIBUTORS.md](./CONTRIBUTORS.md) for details.

---

Thank you for contributing to Carozerra! 🎉

---

*Last Updated: 2026-11-27*
