# macOS Desktop Control Notes

## Recommended base mechanisms

### Accessibility APIs
Use macOS Accessibility for robust element access when available.

### CGEvent / Quartz event synthesis
Use for keyboard and mouse event injection.

### AppleScript / Shortcuts / app-specific automation
Use opportunistically as a faster path.

### Screen understanding
Use screenshots plus OCR / vision reasoning when accessibility is insufficient.

## macOS-specific cautions
- permission dialogs can steal focus
- menu bar interactions differ from in-window controls
- coordinate systems can vary across retina scaling contexts
- multi-monitor support adds complexity
- notification popups can shift click targets
