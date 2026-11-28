# Publishing G15 v2 Port to GitHub - Legal & Clean Checklist

## Current Situation ✅

You're forking **youxufkhan/carozerra** which is:
- Licensed under **MIT License** (very permissive)
- Allows commercial use, modification, and distribution
- Just requires: copyright notice + license copy

## Your Contributions

You've made legitimate technical contributions:
1. Fixed G15 v2 LCD HID interface bug (wrong interface selection)
2. Added missing 32-byte HID report header
3. Implemented button controls
4. Added buffer caching for performance
5. Created comprehensive documentation

These are non-trivial engineering improvements to extend the original project.

---

## Two Legal Paths Forward

### Option 1: Contribute Upstream (Recommended if Original Maintainer is Active)

**Best for**: Getting your work into the original project
**Process**:
1. Create a feature branch from `youxufkhan/carozerra`
2. Clean up your commits to be atomic (one fix = one commit)
3. Submit a pull request with clear description of G15 v2 support
4. Original maintainer reviews and merges
5. Your work reaches all users automatically

**Pros**:
- Helps the original project
- Single source of truth
- More visibility
- Community benefits

**Cons**:
- Requires original maintainer approval
- May take time

---

### Option 2: Maintain as Your Own Fork

**Best for**: Adding G15-specific features beyond the original scope
**Process**:
1. Keep MIT license
2. Update copyright to include both authors
3. Document original source clearly
4. Create README explaining your additions
5. Add CONTRIBUTING.md if accepting contributions

**Pros**:
- Your own GitHub presence
- Can move faster than upstream
- Own release schedule
- G15-focused development

**Cons**:
- Maintenance burden
- Duplicate effort if original updates
- Potential for divergence

---

## Legal Checklist (Both Options)

### ✅ Licensing
- [ ] Keep MIT License file from original
- [ ] Update copyright line to include your name
- [ ] Add "Contributors" section with original author

### ✅ Attribution
- [ ] Link to original repository in README
- [ ] Credit original author (youxufkhan) prominently
- [ ] Document what you changed (new CHANGELOG section)

### ✅ Documentation
- [ ] Clear README explaining your contributions
- [ ] Document G15 v2 specific setup
- [ ] Link original project
- [ ] Explain which features are yours vs. original

### ✅ Git History
- [ ] Commits should be clean and atomic
- [ ] Include "Co-authored-by: Copilot" trailers (you've done this)
- [ ] Clear commit messages explaining changes

### ✅ Files
- [ ] All original files intact
- [ ] New files clearly marked (G15_*.md, etc.)
- [ ] No removal of original work

---

## Recommended Approach: Hybrid

**Best practice for quality open source:**

1. **Keep as fork** - Add "G15 v2 Support" to your fork name
2. **Maintain MIT license** with updated copyright
3. **Submit pull request** to original project with your fixes
4. **If merged**: Remove fork, contribute upstream
5. **If not merged**: Keep fork alive as "G15 v2 extended version"

---

## Implementation (Cleanest Path)

### Step 1: Update Copyright in LICENSE
```
MIT License

Copyright (c) 2026 Yousuf Khan, [Your Name]

Permission is hereby granted...
```

### Step 2: Create CONTRIBUTORS.md
```markdown
# Contributors

## Original Project
- **Yousuf Khan** (youxufkhan) - Original Carozerra project

## G15 v2 Port
- **[Your Name]** - G15 v2 LCD HID interface fixes, button controls, documentation

## How to Contribute
See CONTRIBUTING.md
```

### Step 3: Update README.md
Add at top or bottom:

```markdown
## G15 v2 Logitech Keyboard Support

This fork adds full support for playing animations on a **Logitech G15 v2** keyboard's monochrome LCD display.

### What's New
- G15 v2 HID interface support (vendor-specific display interface 0xff00)
- Proper 32-byte HID report format
- Real-time animation playback
- Full button control (L1-L4, Menu button)
- Buffer caching for instant mode switching

### G15 v2 Setup
See [G15_SETUP.md](./G15_SETUP.md) for Windows 11 installation and usage.

### Original Project
This is a fork of [youxufkhan/carozerra](https://github.com/youxufkhan/carozerra).
```

### Step 4: Create G15_SETUP.md
```markdown
# Logitech G15 v2 Setup Guide

## Requirements
- Windows 10/11 (Linux with libhidapi-dev)
- Logitech G15 v2 keyboard (USB)
- Python 3.8+
- Logitech Gaming Software or G HUB **closed** during use

## Installation
```powershell
pip install hidapi pillow
```

## Usage
```powershell
python -m g15v2.player_g15 --clip assets/clips/alt_airship.lkd --fps 10
```

## Button Controls
...
```

### Step 5: Create CONTRIBUTING.md
```markdown
# Contributing

## G15 v2 Specific Issues?
- Report them here with Windows version and G15 model
- Include console output from `python diagnose_g15.py`

## Want to Contribute?
1. Fork this repository
2. Create feature branch (`git checkout -b feature/my-feature`)
3. Make changes with clear commit messages
4. Include tests if applicable
5. Submit pull request

## Code Style
- Follow PEP 8
- Add comments for non-obvious logic
- Include docstrings for functions
```

### Step 6: Rename Repository (if yours on GitHub)
On GitHub, name it:
- `carozerra-g15v2` (fork with specific hardware)
- OR `carozerra` (if maintaining as main version)

### Step 7: Add Upstream Remote (if keeping as fork)
```powershell
git remote add upstream https://github.com/youxufkhan/carozerra.git
git fetch upstream
```

This lets you:
- Pull original updates if needed
- Submit PRs easily
- Stay in sync with original

---

## Git Commits - Format for Legal Clarity

Each commit should indicate:
1. **What you fixed** (clear commit message)
2. **Why it was needed** (commit body)
3. **Attribution** (Co-authored-by trailer)

Example:
```
Fix G15 v2 LCD display not responding to writes

The G15 v2 keyboard presents two HID interfaces: keyboard (0x0001) 
and display (0xff00). The code was opening the keyboard interface 
which rejects display writes. Changed to strictly require the 
vendor-specific display interface.

Also discovered the 992-byte HID report requires a 32-byte header 
before framebuffer data, which was missing.

Fixes: LCD stuck on "g15" splash screen
Verified against: G15Display and LCDHost-Revival implementations

Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>
```

---

## Legal Summary

**You're safe because:**
✅ MIT license allows modifications
✅ You're keeping attribution
✅ You're not hiding the original source
✅ You're adding legitimate technical value
✅ You're not claiming ownership of original work

**Best practice is to:**
1. Keep the MIT license
2. Update copyright to include both authors
3. Document your changes clearly
4. Link to original project
5. Consider contributing back upstream

---

## GitHub Publishing Steps

### Create New Repository on GitHub

1. Go to https://github.com/new
2. Name it: `carozerra` or `carozerra-g15v2`
3. Description: "Carozerra with Logitech G15 v2 LCD support (fork of youxufkhan/carozerra)"
4. **Public** (open source)
5. **Do NOT initialize with README** (you have one)
6. Create repository

### Push Your Code

```powershell
cd C:\Users\Mew\carozerra
git remote set-url origin https://github.com/YOUR_USERNAME/carozerra.git
git branch -M main g15v2-port  # Rename to merge to main
git push -u origin g15v2-port  # Push your branch
```

Then on GitHub:
1. Create Pull Request from `g15v2-port` to `main`
2. Merge it
3. Set `main` as default branch

### Add Original as Upstream (Optional but Recommended)

```powershell
git remote add upstream https://github.com/youxufkhan/carozerra.git
git fetch upstream
```

This keeps you connected to original project.

---

## Final Checklist Before Publishing

- [ ] LICENSE file present and unmodified (MIT)
- [ ] Copyright updated with your name
- [ ] README mentions this is based on youxufkhan/carozerra
- [ ] README explains G15 v2 support
- [ ] CONTRIBUTORS.md lists original author
- [ ] G15_SETUP.md provides clear installation
- [ ] All commits have clear messages
- [ ] No personal info in code/docs
- [ ] git history is clean
- [ ] All features tested and working

---

## Questions to Consider

**Will you contribute back upstream?**
- Yes → Submit PR to youxufkhan/carozerra with your fixes
- No → Keep as fork, clearly communicate this

**Will you accept contributions?**
- Yes → Create CONTRIBUTING.md, add .gitignore, set up CI/CD if desired
- No → Document this in README

**Will you maintain this independently?**
- Yes → Plan for security updates, dependency updates
- No → Mention it's not actively maintained

---

**Once all this is done, your project is legal, clean, and ready for public GitHub!** ✅

---

*Last Updated: 2026-11-27*
*Legal Path: MIT License with Proper Attribution*
