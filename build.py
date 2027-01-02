#!/usr/bin/env python3
"""Generate every theme from palette.json (standard library only).

  python3 build.py           write the theme files
  python3 build.py --check   check contrast, color rules and drift; write nothing
"""
import itertools
import json
import math
import plistlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
P = json.loads((ROOT / "palette.json").read_text(encoding="utf-8"))
G, S, PILL, C, D, A = (P[k] for k in ("gray", "state", "pill", "code", "diff", "ansi"))
NOTE = "Generated from palette.json by build.py. Do not edit."


# --- color math -------------------------------------------------------------
def rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


def linear(h):
    return [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
            for c in (v / 255 for v in rgb(h))]


def contrast(a, b):
    """WCAG 2 contrast ratio."""
    x, y = (sum(w * v for w, v in zip((.2126, .7152, .0722), linear(h))) for h in (a, b))
    return (max(x, y) + .05) / (min(x, y) + .05)


def oklab(h):
    r, g, b = linear(h)
    l = (.4122214708 * r + .5363325363 * g + .0514459929 * b) ** (1 / 3)
    m = (.2119034982 * r + .6806995451 * g + .1073969566 * b) ** (1 / 3)
    s = (.0883024619 * r + .2817188376 * g + .6299787005 * b) ** (1 / 3)
    return (.2104542553 * l + .7936177850 * m - .0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + .4505937099 * s,
            .0259040371 * l + .7827717662 * m - .8086757660 * s)


def chroma(h):
    return math.hypot(*oklab(h)[1:])


def mix(over, base, ratio):
    return "#" + "".join(f"{round(a * ratio + b * (1 - ratio)):02x}"
                         for a, b in zip(rgb(over), rgb(base)))


def overlay(target, base):
    """Smallest translucent color that draws `target` on top of `base`."""
    for alpha in range(1, 256):
        c = [(t - b * (1 - alpha / 255)) * 255 / alpha for t, b in zip(rgb(target), rgb(base))]
        if all(-.5 < x < 255.5 for x in c):
            return "#" + "".join(f"{min(255, max(0, round(x))):02x}" for x in c) + f"{alpha:02x}"


H1 = mix(C["keyword"], G["ground"], .22)
H2 = mix(C["function"], G["ground"], .14)

LEVELS = (0, 95, 135, 175, 215, 255)
XTERM = {16 + i: "#%02x%02x%02x" % c for i, c in enumerate(itertools.product(LEVELS, repeat=3))}
XTERM.update({232 + i: "#" + f"{8 + 10 * i:02x}" * 3 for i in range(24)})


def xterm(h):
    return min(XTERM, key=lambda n: math.dist(oklab(XTERM[n]), oklab(h)))


# --- terminal ---------------------------------------------------------------
NORMAL = [A["black"], A["red"], C["string"], S["amber"],
          C["function"], C["keyword"], C["variable"], G["white"]]
ANSI = NORMAL + [G["muted"]] + NORMAL[1:]
ANSI_NAMES = "black red green yellow blue magenta cyan white".split()


def ghostty():
    rows = [f"# {NOTE}"]
    rows += [f"palette = {i}={c}" for i, c in enumerate(ANSI)]
    rows += [f"background = {G['ground']}", f"foreground = {G['text']}",
             f"cursor-color = {G['focus']}", f"cursor-text = {G['ground']}",
             f"selection-background = {G['selection']}", f"selection-foreground = {G['white']}"]
    return "\n".join(rows) + "\n"


# --- Orca -------------------------------------------------------------------
def dump(data):
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def orca_terminal():
    t = {"background": G["ground"], "foreground": G["text"],
         "cursor": G["focus"], "cursorAccent": G["ground"],
         "selectionBackground": G["selection"], "selectionForeground": G["white"]}
    for i, c in enumerate(ANSI):
        n = ANSI_NAMES[i % 8]
        t[n if i < 8 else "bright" + n.capitalize()] = c
    return dump({"schemaVersion": 1, "mode": "dark", "terminal": t})


ORCA = {
    "ground": "background editor-surface primary-foreground sidebar-primary-foreground "
              "tab-active theme-accent-foreground",
    "surface": "card popover secondary muted sidebar worktree-sidebar tab-bar tab-inactive "
               "chat-user-message chat-inline-code chat-code-block host-badge",
    "selection": "accent sidebar-accent worktree-sidebar-accent worktree-sidebar-active "
                 "editor-selection chat-selection",
    "border": "border floating-border menu-separator sidebar-border worktree-sidebar-border "
              "worktree-sidebar-section-divider split-divider chat-inline-code-border chart-5",
    "rule": "input chart-4",
    "dim": "split-divider-hover worktree-sidebar-active-border chart-3",
    "muted": "muted-foreground tab-inactive-foreground chat-muted-foreground "
             "host-badge-foreground git-decoration-ignored chart-2",
    "text": "foreground card-foreground popover-foreground secondary-foreground "
            "sidebar-foreground worktree-sidebar-foreground primary sidebar-primary chart-1 "
            "git-decoration-added git-decoration-modified git-decoration-deleted "
            "git-decoration-renamed git-decoration-untracked git-decoration-copied "
            "diff-added diff-removed",
    "white": "accent-foreground sidebar-accent-foreground worktree-sidebar-accent-foreground "
             "tab-active-foreground chat-bold-foreground chat-selection-foreground",
    "focus": "ring sidebar-ring worktree-sidebar-ring tab-active-indicator",
}

SCOPES = [
    ("comment, punctuation.definition.comment", G["muted"], None),
    ("keyword, storage, keyword.control, meta.preprocessor", C["keyword"], None),
    ("keyword.operator, punctuation", G["text"], None),
    ("string, string.regexp", C["string"], None),
    ("entity.name.function, support.function, meta.function-call", C["function"], None),
    ("constant, constant.numeric, constant.language", C["number"], None),
    ("entity.name.type, entity.name.class, entity.name.tag, support.type, support.class, "
     "storage.type.primitive", C["type"], None),
    ("variable, variable.parameter", C["variable"], None),
    ("markup.heading, entity.name.section", G["white"], "bold"),
    ("markup.inline.raw", C["type"], None),
    ("markup.underline.link", G["muted"], "underline"),
    ("markup.bold", G["white"], "bold"),
    ("markup.italic", G["text"], "italic"),
    ("markup.inserted, markup.deleted, markup.changed", G["text"], None),
    ("invalid", S["red"], "underline"),
]


def orca_theme():
    t = {f"--{n}": G[c] for c, names in ORCA.items() for n in names.split()}
    t["--text-link"] = t["--chat-inline-code-foreground"] = C["type"]
    for ours, theirs in (("add", "added"), ("delete", "removed")):
        t[f"--diff-{theirs}-background"] = D[ours]
        t[f"--diff-{theirs}-gutter"] = D[ours]
        t[f"--diff-{theirs}-emphasis"] = D[ours + "_strong"]
    tokens = [{"scope": s.split(", "),
               "settings": {"foreground": c, **({"fontStyle": f} if f else {})}}
              for s, c, f in SCOPES]
    return dump({"schemaVersion": 1, "base": "dark", "tokens": t, "tokenColors": tokens})


# --- VS Code ------------------------------------------------------------------
VSCODE = {
    G["ground"]: """
        editor.background editorGutter.background editorPane.background terminal.background
        tab.activeBackground tab.unfocusedActiveBackground breadcrumb.background
        editorStickyScroll.background peekViewEditor.background peekViewEditorGutter.background
        peekViewEditorStickyScroll.background panel.background panelStickyScroll.background
        notebook.editorBackground button.foreground extensionButton.foreground
        extensionButton.prominentForeground badge.foreground activityBarBadge.foreground
        panelTitleBadge.foreground terminalCursor.background editorCursor.background
        editorMultiCursor.primary.background editorMultiCursor.secondary.background
        profileBadge.foreground welcomePage.background walkThrough.embeddedEditorBackground
        multiDiffEditor.background multiDiffEditor.headerBackground
        scmGraph.historyItemHoverLabelForeground agentsCIBanner.buttonForeground
        activityErrorBadge.foreground activityWarningBadge.foreground
        testing.message.error.badgeForeground""",
    G["surface"]: """
        activityBar.background activityBarTop.background sideBar.background
        sideBarSectionHeader.background sideBarTitle.background sideBarStickyScroll.background
        titleBar.activeBackground titleBar.inactiveBackground statusBar.background
        statusBar.noFolderBackground statusBar.debuggingBackground tab.inactiveBackground
        tab.unfocusedInactiveBackground editorGroupHeader.tabsBackground
        editorGroupHeader.noTabsBackground dropdown.background dropdown.listBackground
        input.background checkbox.background menu.background editorWidget.background
        editorHoverWidget.background editorHoverWidget.statusBarBackground
        editorSuggestWidget.background debugToolBar.background debugExceptionWidget.background
        notifications.background notificationCenterHeader.background quickInput.background
        quickInputTitle.background peekViewResult.background peekViewTitle.background
        textBlockQuote.background textCodeBlock.background textPreformat.background
        breadcrumbPicker.background keybindingLabel.background
        settings.textInputBackground settings.numberInputBackground settings.dropdownBackground
        settings.checkboxBackground welcomePage.tileBackground banner.background
        commandCenter.background editorInlayHint.background editorInlayHint.typeBackground
        editorInlayHint.parameterBackground editorMarkerNavigation.background
        notebook.cellEditorBackground diffEditor.unchangedRegionBackground chat.requestBackground
        chat.slashCommandBackground chat.avatarBackground inlineChat.background
        interactive.activeCodeBorder inputValidation.infoBackground button.secondaryBackground""",
    G["selection"]: """
        list.activeSelectionBackground list.inactiveSelectionBackground list.focusBackground
        editorSuggestWidget.selectedBackground quickInputList.focusBackground
        menu.selectionBackground menubar.selectionBackground peekViewResult.selectionBackground
        editor.selectionBackground terminal.selectionBackground selection.background
        statusBarItem.hoverBackground statusBarItem.activeBackground
        statusBarItem.remoteBackground statusBarItem.remoteHoverBackground
        statusBarItem.prominentBackground statusBarItem.prominentHoverBackground
        statusBarItem.offlineBackground statusBarItem.offlineHoverBackground
        statusBarItem.compactHoverBackground list.dropBackground button.secondaryHoverBackground
        inputOption.activeBackground toolbar.activeBackground
        commandCenter.activeBackground tab.selectedBackground radio.activeBackground
        extensionButton.hoverBackground extensionBadge.remoteBackground
        welcomePage.tileHoverBackground notebook.selectedCellBackground""",
    G["border"]: """
        activityBar.border sideBar.border sideBarSectionHeader.border panel.border titleBar.border
        statusBar.border statusBar.debuggingBorder statusBar.noFolderBorder tab.border
        editorGroup.border editorGroupHeader.tabsBorder editorGroupHeader.border menu.border
        menu.separatorBackground notifications.border notificationCenter.border
        notificationToast.border widget.border editorWidget.border editorHoverWidget.border
        editorSuggestWidget.border pickerGroup.border textBlockQuote.border
        textSeparator.foreground tree.inactiveIndentGuidesStroke editorIndentGuide.background1
        editorRuler.foreground editorOverviewRuler.border settings.headerBorder
        settings.sashBorder keybindingLabel.border keybindingLabel.bottomBorder
        terminal.border terminal.tab.activeBorder welcomePage.tileBorder chat.requestBorder
        debugToolBar.border debugExceptionWidget.border notebook.cellBorderColor
        sideBySideEditor.horizontalBorder sideBySideEditor.verticalBorder multiDiffEditor.border
        editorUnnecessaryCode.border inlineChat.border commandCenter.inactiveBorder
         panelSection.border
        panelSectionHeader.border editorStickyScroll.border sideBarActivityBarTop.border""",
    G["rule"]: """
        input.border dropdown.border checkbox.border settings.textInputBorder
        settings.numberInputBorder settings.dropdownBorder settings.checkboxBorder
        commandCenter.border tree.indentGuidesStroke peekView.border
        panelInput.border radio.inactiveBorder interactive.inactiveCodeBorder
        inlineChatInput.border editorBracketPairGuide.background1
        editorBracketPairGuide.background2 editorBracketPairGuide.background3
        editorBracketPairGuide.background4 editorBracketPairGuide.background5
        editorBracketPairGuide.background6""",
    G["dim"]: """
        editorWhitespace.foreground editorIndentGuide.activeBackground1 editorBracketMatch.border
        editorGutter.addedBackground editorGutter.modifiedBackground
        editorGutter.deletedBackground editorGutter.addedSecondaryBackground
        editorGutter.modifiedSecondaryBackground editorGutter.deletedSecondaryBackground
        minimapGutter.addedBackground minimapGutter.modifiedBackground
        minimapGutter.deletedBackground editorOverviewRuler.addedForeground
        editorOverviewRuler.modifiedForeground editorOverviewRuler.deletedForeground
        editorOverviewRuler.infoForeground editorOverviewRuler.findMatchForeground
        editorOverviewRuler.rangeHighlightForeground
        editorOverviewRuler.selectionHighlightForeground
        editorOverviewRuler.wordHighlightForeground
        editorOverviewRuler.wordHighlightStrongForeground
        editorOverviewRuler.wordHighlightTextForeground
        editorOverviewRuler.bracketMatchForeground editorOverviewRuler.commonContentForeground
        editorOverviewRuler.currentContentForeground editorOverviewRuler.incomingContentForeground
        editorOverviewRuler.inlineChatInserted editorOverviewRuler.inlineChatRemoved
        diffEditorOverview.insertedForeground diffEditorOverview.removedForeground
        minimap.findMatchHighlight minimap.selectionHighlight
        minimap.selectionOccurrenceHighlight minimap.infoHighlight minimap.chatEditHighlight
        mergeEditor.conflict.handledFocused.border mergeEditor.conflict.handledUnfocused.border
        mergeEditor.conflict.handled.minimapOverViewRuler mergeEditor.conflictingLines.background
        terminalCommandDecoration.defaultBackground terminalOverviewRuler.findMatchForeground
        terminalOverviewRuler.cursorForeground terminalOverviewRuler.border
        inputValidation.infoBorder sash.hoverBorder settings.modifiedItemIndicator
        editorGroup.dropIntoPromptBorder editorLightBulb.foreground
        editorLightBulbAutoFix.foreground editorLightBulbAi.foreground
        diffEditor.move.border diffEditor.moveActive.border
        testing.coveredGutterBackground editorUnicodeHighlight.border
        listFilterWidget.noMatchesOutline tab.activeModifiedBorder tab.inactiveModifiedBorder
        tab.unfocusedActiveModifiedBorder tab.unfocusedInactiveModifiedBorder
        chat.sessionStateIndicator.inProgressBorder editorCommentsWidget.rangeBorder
        inlineEdit.modifiedBorder inlineEdit.originalBorder
        inlineEdit.tabWillAcceptModifiedBorder inlineEdit.tabWillAcceptOriginalBorder
          debugConsoleInputIcon.foreground""",
    G["muted"]: """
        descriptionForeground disabledForeground activityBar.inactiveForeground
        activityBarTop.inactiveForeground tab.inactiveForeground
        tab.unfocusedInactiveForeground panelTitle.inactiveForeground
        titleBar.inactiveForeground editorLineNumber.foreground editorCodeLens.foreground
        editorInlayHint.foreground editorInlayHint.typeForeground
        editorInlayHint.parameterForeground editorGhostText.foreground
        input.placeholderForeground inlineChatInput.placeholderForeground
        breadcrumb.foreground gitDecoration.ignoredResourceForeground editorInfo.foreground
        editorHint.foreground problemsInfoIcon.foreground notificationsInfoIcon.foreground
        badge.background activityBarBadge.background panelTitleBadge.background
        profileBadge.background progressBar.background peekViewTitleDescription.foreground
        peekViewResult.lineForeground textPreformat.border testing.iconPassed
        testing.iconPassed.retired testing.iconQueued testing.iconQueued.retired
        testing.iconUnset testing.iconUnset.retired testing.iconSkipped
        testing.iconSkipped.retired testing.message.info.decorationForeground
        diffEditor.unchangedRegionForeground debugConsole.sourceForeground
        debugConsole.infoForeground debugTokenExpression.type list.deemphasizedForeground
        terminalCommandDecoration.successBackground terminal.initialHintForeground
        search.resultsInfoForeground notebookStatusSuccessIcon.foreground
        notebookStatusRunningIcon.foreground extensionIcon.starForeground
        extensionIcon.verifiedForeground extensionIcon.preReleaseForeground
        extensionIcon.sponsorForeground extensionIcon.privateForeground
        editorGroup.dropIntoPromptForeground ports.iconRunningProcessForeground
         scmGraph.historyItemRefColor
        commentsView.resolvedIcon editorCommentsWidget.resolvedBorder
        scmGraph.historyItemRemoteRefColor scmGraph.historyItemBaseRefColor
        scmGraph.historyItemHoverDefaultLabelForeground charts.lines editorWatermark.foreground mcpIcon.starForeground
        chat.workingProgressInsidersIconForeground chat.workingProgressStableIconForeground
        editor.inlineValuesForeground
        markdownAlert.note.foreground markdownAlert.tip.foreground
        markdownAlert.important.foreground """,
    G["text"]: """
        foreground icon.foreground editor.foreground terminal.foreground sideBar.foreground
        sideBarTitle.foreground sideBarSectionHeader.foreground activityBar.foreground
        activityBarTop.foreground statusBar.foreground statusBar.noFolderForeground
        statusBar.debuggingForeground titleBar.activeForeground dropdown.foreground
        input.foreground checkbox.foreground menu.foreground editorWidget.foreground
        editorHoverWidget.foreground editorSuggestWidget.foreground notifications.foreground
        notificationCenterHeader.foreground quickInput.foreground peekViewResult.fileForeground
        peekViewTitleLabel.foreground keybindingLabel.foreground settings.textInputForeground
        settings.numberInputForeground settings.dropdownForeground settings.checkboxForeground
        commandCenter.foreground banner.foreground button.background extensionButton.background
        extensionButton.prominentBackground button.secondaryForeground pickerGroup.foreground
        gitDecoration.addedResourceForeground gitDecoration.modifiedResourceForeground
        gitDecoration.deletedResourceForeground gitDecoration.renamedResourceForeground
        gitDecoration.untrackedResourceForeground gitDecoration.stageModifiedResourceForeground
        gitDecoration.stageDeletedResourceForeground gitDecoration.submoduleResourceForeground
        editorBracketHighlight.foreground1 editorBracketHighlight.foreground2
        editorBracketHighlight.foreground3 editorBracketHighlight.foreground4
        editorBracketHighlight.foreground5 editorBracketHighlight.foreground6
        inputValidation.infoForeground banner.iconForeground
        debugIcon.startForeground debugIcon.stopForeground debugIcon.pauseForeground
        debugIcon.continueForeground debugIcon.restartForeground debugIcon.disconnectForeground
        debugIcon.stepOverForeground debugIcon.stepIntoForeground debugIcon.stepOutForeground
        debugIcon.stepBackForeground debugIcon.breakpointForeground
        debugIcon.breakpointUnverifiedForeground debugIcon.breakpointDisabledForeground
        debugIcon.breakpointCurrentStackframeForeground debugIcon.breakpointStackframeForeground
        testing.runAction testing.uncoveredGutterBackground
        agentsCIBanner.buttonBackground chat.sessionStateIndicator.unvisitedBorder
        debugView.exceptionLabelForeground debugTokenExpression.value debugTokenExpression.name
        debugView.valueChangedHighlight chat.avatarForeground chat.slashCommandForeground
        chat.editedFileForeground chat.linesAddedForeground chat.linesRemovedForeground
        inlineChat.foreground charts.foreground
        scmGraph.historyItemHoverAdditionsForeground scmGraph.historyItemHoverDeletionsForeground
        symbolIcon.arrayForeground symbolIcon.booleanForeground symbolIcon.classForeground
        symbolIcon.colorForeground symbolIcon.constantForeground
        symbolIcon.constructorForeground symbolIcon.enumeratorForeground
        symbolIcon.enumeratorMemberForeground symbolIcon.eventForeground
        symbolIcon.fieldForeground symbolIcon.fileForeground symbolIcon.folderForeground
        symbolIcon.functionForeground symbolIcon.interfaceForeground
        symbolIcon.keyForeground symbolIcon.keywordForeground symbolIcon.methodForeground
        symbolIcon.moduleForeground symbolIcon.namespaceForeground symbolIcon.nullForeground
        symbolIcon.numberForeground symbolIcon.objectForeground symbolIcon.operatorForeground
        symbolIcon.packageForeground symbolIcon.propertyForeground
        symbolIcon.referenceForeground symbolIcon.snippetForeground
        symbolIcon.stringForeground symbolIcon.structForeground symbolIcon.textForeground
        symbolIcon.typeParameterForeground symbolIcon.unitForeground
        symbolIcon.variableForeground""",
    G["white"]: """
        tab.activeForeground tab.unfocusedActiveForeground tab.selectedForeground
        panelTitle.activeForeground list.activeSelectionForeground
        list.inactiveSelectionForeground
        list.focusForeground list.highlightForeground list.focusHighlightForeground
        editorSuggestWidget.selectedForeground editorSuggestWidget.selectedIconForeground
        editorSuggestWidget.highlightForeground editorSuggestWidget.focusHighlightForeground
        quickInputList.focusForeground quickInputList.focusIconForeground
        menu.selectionForeground menubar.selectionForeground peekViewResult.selectionForeground
        terminal.selectionForeground editorLineNumber.activeForeground breadcrumb.focusForeground
        breadcrumb.activeSelectionForeground statusBarItem.hoverForeground
        statusBarItem.remoteForeground statusBarItem.remoteHoverForeground
        statusBarItem.prominentForeground statusBarItem.prominentHoverForeground
        statusBarItem.offlineForeground statusBarItem.offlineHoverForeground
        statusBarItem.errorForeground statusBarItem.errorHoverForeground
        statusBarItem.warningForeground statusBarItem.warningHoverForeground
        settings.headerForeground inputOption.activeForeground commandCenter.activeForeground
        radio.activeForeground extensionBadge.remoteForeground textLink.activeForeground
        inputValidation.errorForeground inputValidation.warningForeground
        editor.findMatchForeground button.hoverBackground
        agentsCIBanner.buttonHoverBackground
        extensionButton.prominentHoverBackground notificationLink.foreground""",
    G["focus"]: """
        focusBorder editorCursor.foreground terminalCursor.foreground
        editorMultiCursor.primary.foreground editorMultiCursor.secondary.foreground
        activityBar.activeBorder activityBarTop.activeBorder panelTitle.activeBorder
        tab.activeBorderTop tab.selectedBorderTop statusBar.focusBorder statusBarItem.focusBorder
        inputOption.activeBorder menubar.selectionBorder radio.activeBorder
        list.focusOutline notebook.focusedCellBorder notebook.focusedEditorBorder
        notebook.inactiveFocusedCellBorder editor.findMatchBorder
        welcomePage.progress.foreground""",
    C["type"]: "textLink.foreground textPreformat.foreground editorLink.activeForeground",
    C["keyword"]: "charts.purple scmGraph.foreground1",
    C["string"]: "debugTokenExpression.string charts.green scmGraph.foreground2",
    C["function"]: "chart.line charts.blue scmGraph.foreground3",
    C["number"]: """
        charts.orange scmGraph.foreground4 debugTokenExpression.number
        debugTokenExpression.boolean""",
    C["variable"]: "scmGraph.foreground5",
    A["red"]: "charts.red",
    # Something failed, or needs a person.
    S["red"]: """
        errorForeground editorError.foreground list.errorForeground list.invalidItemForeground
        problemsErrorIcon.foreground notificationsErrorIcon.foreground
        inputValidation.errorBorder editorOverviewRuler.errorForeground minimap.errorHighlight
        testing.iconFailed testing.iconFailed.retired testing.iconErrored
        testing.iconErrored.retired
        testing.peekBorder debugConsole.errorForeground notebookStatusErrorIcon.foreground
        terminalCommandDecoration.errorBackground editorBracketHighlight.unexpectedBracket.foreground
        markdownAlert.caution.foreground activityErrorBadge.background
        debugTokenExpression.error testing.message.error.badgeBackground
        testing.message.error.badgeBorder""",
    S["amber"]: """
        editorWarning.foreground list.warningForeground problemsWarningIcon.foreground
        notificationsWarningIcon.foreground inputValidation.warningBorder
        editorOverviewRuler.warningForeground minimap.warningHighlight
        debugConsole.warningForeground gitDecoration.conflictingResourceForeground
        mergeEditor.conflict.unhandledFocused.border
        mergeEditor.conflict.unhandledUnfocused.border
        mergeEditor.conflict.unhandled.minimapOverViewRuler markdownAlert.warning.foreground
        activityWarningBadge.background charts.yellow
        editorGutter.commentUnresolvedGlyphForeground editorCommentsWidget.unresolvedBorder
        commentsView.unresolvedIcon agentSessionNeedsInput.foreground
        chat.sessionStateIndicator.needsInputBorder agentsCIBanner.border
        agentsCIBanner.iconForeground chat.mcpCompatibilityWarningForeground""",
    PILL["red"]: """
        statusBarItem.errorBackground statusBarItem.errorHoverBackground
        inputValidation.errorBackground debugView.exceptionLabelBackground""",
    PILL["amber"]: """
        statusBarItem.warningBackground statusBarItem.warningHoverBackground
        inputValidation.warningBackground""",
}


def vscode_colors():
    t = {n: c for c, names in VSCODE.items() for n in names.split()}
    t["widget.shadow"] = t["scrollbar.shadow"] = "#00000066"
    t["editorUnnecessaryCode.opacity"] = "#000000b3"
    for i, c in enumerate(ANSI):
        n = ANSI_NAMES[i % 8].capitalize()
        t[f"terminal.ansi{'Bright' * (i > 7)}{n}"] = c
    # Drawn above the text or the selection, so they have to be translucent.
    gray = overlay(G["selection"], G["ground"])
    for n in """editor.inactiveSelectionBackground editor.selectionHighlightBackground
                editor.wordHighlightBackground editor.wordHighlightStrongBackground
                editor.wordHighlightTextBackground editor.findMatchHighlightBackground
                editor.findRangeHighlightBackground editor.rangeHighlightBackground
                editor.symbolHighlightBackground editor.hoverHighlightBackground
                editor.linkedEditingBackground editor.snippetTabstopHighlightBackground
                editor.stackFrameHighlightBackground editor.focusedStackFrameHighlightBackground
                editorBracketMatch.background editor.findMatchBackground
                peekViewEditor.matchHighlightBackground peekViewResult.matchHighlightBackground
                searchEditor.findMatchBackground terminal.findMatchBackground
                terminal.findMatchHighlightBackground terminal.inactiveSelectionBackground
                terminal.hoverHighlightBackground list.filterMatchBackground
                editor.compositionBorder list.hoverBackground toolbar.hoverBackground
                tab.hoverBackground notebook.cellHoverBackground inputOption.hoverBackground
                chat.requestCodeBorder diffEditor.diagonalFill
                merge.currentHeaderBackground merge.incomingHeaderBackground
                merge.commonHeaderBackground editorGroup.dropBackground
                notebook.symbolHighlightBackground editor.inlineValuesBackground
                testing.uncoveredBackground testing.uncoveredBorder
                testing.uncoveredBranchBackground testing.uncoveredMinimapBackground
                editorCommentsWidget.rangeActiveBackground""".split():
        t[n] = gray
    low = overlay(G["surface"], G["ground"])
    for n in """editor.lineHighlightBackground editor.foldBackground
                merge.currentContentBackground merge.incomingContentBackground
                merge.commonContentBackground mergeEditor.change.background
                mergeEditor.change.word.background mergeEditor.changeBase.background
                mergeEditor.changeBase.word.background
                notebook.focusedCellBackground testing.coveredBackground
                testing.coveredBorder testing.coveredMinimapBackground
                editorCommentsWidget.rangeBackground""".split():
        t[n] = low
    t["editor.findMatchHighlightBorder"] = G["dim"]
    for ours, theirs in (("add", "inserted"), ("delete", "removed")):
        line, strong = D[ours], D[ours + "_strong"]
        t[f"diffEditor.{theirs}LineBackground"] = overlay(line, G["ground"])
        t[f"diffEditor.{theirs}TextBackground"] = overlay(strong, line)
        t[f"diffEditorGutter.{theirs}LineBackground"] = overlay(line, G["ground"])
        t[f"inlineChatDiff.{theirs}"] = overlay(line, G["ground"])
        edit = {"add": "modified", "delete": "original"}[ours]
        t[f"inlineEdit.{edit}Background"] = overlay(line, G["ground"])
        t[f"inlineEdit.{edit}ChangedLineBackground"] = overlay(line, G["ground"])
        t[f"inlineEdit.{edit}ChangedTextBackground"] = overlay(strong, line)
    for n, a in (("background", "66"), ("hoverBackground", "99"), ("activeBackground", "cc")):
        t[f"scrollbarSlider.{n}"] = t[f"minimapSlider.{n}"] = G["dim"] + a
    return dict(sorted(t.items()))


VSCODE_SCOPES = SCOPES + [
    ("keyword.operator.new, keyword.operator.expression, keyword.operator.logical.python, "
     "keyword.other, storage.type, storage.modifier", C["keyword"], None),
    ("punctuation.definition.string", C["string"], None),
    ("constant.character.escape", C["number"], None),
    ("support.type.property-name, variable.other.property, variable.other.object.property, "
     "entity.other.attribute-name", G["text"], None),
    ("entity.name.type.class, entity.other.inherited-class, support.type.primitive, "
     "support.type.builtin", C["type"], None),
    ("punctuation.definition.heading, punctuation.definition.list", G["muted"], None),
    ("meta.diff.header, meta.diff.range", G["muted"], None),
]


def vscode_theme():
    tokens = [{"scope": x.split(", "),
               "settings": {"foreground": fg, **({"fontStyle": f} if f else {})}}
              for x, fg, f in VSCODE_SCOPES]
    return dump({"$schema": "vscode://schemas/color-theme", "name": "Darkboard", "type": "dark",
                 "semanticHighlighting": True, "colors": vscode_colors(), "tokenColors": tokens})


# --- iTerm2 -----------------------------------------------------------------
def iterm2():
    t = {f"Ansi {i} Color": c for i, c in enumerate(ANSI)}
    t |= {"Background Color": G["ground"], "Foreground Color": G["text"],
          "Bold Color": G["white"], "Cursor Color": G["focus"], "Cursor Text Color": G["ground"],
          "Selection Color": G["selection"], "Selected Text Color": G["white"],
          "Link Color": C["type"], "Cursor Guide Color": G["surface"], "Badge Color": G["dim"]}
    return plistlib.dumps({
        name: {"Color Space": "sRGB", "Alpha Component": 1.0,
               **{f"{part} Component": v / 255 for part, v in zip(("Red", "Green", "Blue"), rgb(c))}}
        for name, c in t.items()}).decode()


# --- tmux ---------------------------------------------------------------------
# option: (fg, bg, attributes)
TMUX = {
    "status-style": (G["muted"], G["surface"]),
    "window-status-current-style": (G["white"], G["selection"], "bold"),
    # Another window is calling for the user.
    "window-status-bell-style": (S["amber"], G["surface"], "bold"),
    "window-status-activity-style": (S["amber"], G["surface"]),
    "pane-border-style": (G["rule"], None),
    "pane-active-border-style": (G["text"], None),
    "pane-scrollbars-style": (G["dim"], G["surface"]),
    "pane-status-current-style": (G["white"], G["selection"], "bold"),
    "session-status-current-style": (G["white"], G["selection"], "bold"),
    "message-style": (G["white"], G["selection"]),
    "message-command-style": (G["white"], G["selection"]),
    "mode-style": (G["white"], G["selection"]),
    "copy-mode-match-style": (G["white"], G["selection"], "underscore"),
    "copy-mode-current-match-style": (G["ground"], G["focus"], "bold"),
    "copy-mode-mark-style": (G["white"], G["selection"], "bold"),
    "copy-mode-line-number-style": (G["muted"], None),
    "copy-mode-current-line-number-style": (G["white"], None, "bold"),
    "switch-mode-match-style": (G["white"], G["selection"], "underscore"),
    "tree-mode-preview-style": (G["text"], None),
    "tree-mode-border-style": (G["rule"], None),
    "menu-style": (G["text"], G["surface"]),
    "menu-selected-style": (G["white"], G["selection"], "bold"),
    "menu-border-style": (G["rule"], G["surface"]),
    "popup-style": (G["text"], G["ground"]),
    "popup-border-style": (G["dim"], G["ground"]),
    "display-panes-border-style": (G["rule"], G["ground"]),
}
TMUX_COLOURS = {"display-panes-colour": G["muted"], "display-panes-active-colour": G["white"],
                "clock-mode-colour": G["text"]}
TMUX_AMBER = {"window-status-bell-style", "window-status-activity-style"}


def tmux():
    rows = [f"# {NOTE}", "# -q: older tmux versions skip the options they do not have."]
    for option, spec in TMUX.items():
        fg, bg, attrs = (*spec, None)[:3]
        style = f"fg={fg},bg={bg or 'default'}" + (f",{attrs}" if attrs else "")
        rows.append(f'set -gq {option} "{style}"')
    rows += [f'set -gq {option} "{c}"' for option, c in TMUX_COLOURS.items()]
    return "\n".join(rows) + "\n"


# --- btop ---------------------------------------------------------------------
# btop blends start -> mid -> end over 0 -> 50 -> 100 % and has no thresholds. With amber
# in the middle, 25 % would already look half amber, so mid stays gray. Graph rows are
# colored by position: in a two-row graph, 58 % memory already draws the end color. Red there
# would be a false alarm, so the end is amber and btop never shows red.
BTOP = {
    "main_bg": G["ground"], "main_fg": G["text"], "title": G["text"], "hi_fg": G["white"],
    "selected_bg": G["selection"], "selected_fg": G["white"],
    "inactive_fg": G["muted"],  # far process rows fade to this, so it has to be readable
    "graph_text": G["text"], "meter_bg": G["rule"], "proc_misc": G["muted"],
    "cpu_box": G["rule"], "mem_box": G["rule"], "net_box": G["rule"], "proc_box": G["rule"],
    "div_line": G["rule"],
    # The process list is frozen until the user resumes it.
    "proc_pause_bg": PILL["amber"], "proc_banner_bg": PILL["amber"],
    "proc_follow_bg": G["selection"], "proc_banner_fg": G["white"],
    "followed_bg": G["rule"], "followed_fg": G["white"],
}
BTOP_END = dict.fromkeys(("cpu", "process", "temp", "used"), S["amber"])
BTOP_FLAT = "free cached available download upload".split()


def btop_colors():
    t = dict(BTOP)
    for name in [*BTOP_END, *BTOP_FLAT]:
        end = BTOP_END.get(name, "")
        t |= {f"{name}_start": G["muted"], f"{name}_mid": end and G["muted"], f"{name}_end": end}
    return t


def btop():
    # No blank lines and no square brackets in comments: btop's parser trips over them.
    return f"# {NOTE}\n" + "".join(f'theme[{n}]="{c}"\n' for n, c in btop_colors().items())


def btop_gradient(name):
    """The 101 colors btop 1.4.8 draws for a metric, with its integer rounding."""
    t = btop_colors()
    start, mid, end = (t[f"{name}_{x}"] for x in ("start", "mid", "end"))
    if not end:
        return [start] * 101
    return ["#" + "".join(f"{a + int((i if i < 50 else i - 50) * (b - a) / 50):02x}"
                          for a, b in zip(*((rgb(start), rgb(mid)) if i < 50 else (rgb(mid), rgb(end)))))
            for i in range(101)]


# --- Vim / Neovim -----------------------------------------------------------
g, c, s, d = G, C, S, D
# groups: (fg, bg, style, underline color)
VIM = {
    "Normal": (g["text"], g["ground"]),
    "NormalFloat Pmenu StatusLineNC TabLine TabLineFill ColorColumn": (g["text"], g["surface"]),
    "CursorLine CursorColumn": (None, g["surface"]),
    "StatusLine StatusLineTerm TabLineSel": (g["white"], g["selection"], "bold"),
    "StatusLineTermNC": (g["text"], g["surface"]),
    "PmenuSel WildMenu QuickFixLine": (g["white"], g["selection"], "bold"),
    "PmenuSbar": (None, g["surface"]),
    "PmenuThumb": (None, g["dim"]),
    "PmenuKind PmenuExtra": (g["muted"], g["surface"]),
    "PmenuMatch": (g["white"], g["surface"], "bold"),
    "PmenuMatchSel": (g["white"], g["selection"], "bold,underline"),
    "Visual VisualNOS": (None, g["selection"]),
    "Search": (g["white"], g["selection"], "underline"),
    "IncSearch CurSearch": (g["ground"], g["focus"], "bold"),
    "MatchParen": (g["white"], g["selection"], "bold"),
    "Cursor lCursor TermCursor": (g["ground"], g["focus"]),
    "LineNr SignColumn FoldColumn Comment Conceal": (g["muted"], None),
    "CursorLineNr": (g["white"], g["surface"], "bold"),
    "Folded": (g["muted"], g["surface"]),
    "VertSplit WinSeparator": (g["rule"], None),
    "NonText SpecialKey Whitespace EndOfBuffer": (g["dim"], None),
    "Directory": (g["text"], None, "bold"),
    "Title": (g["white"], None, "bold"),
    "ModeMsg MoreMsg": (g["text"], None, "bold"),
    # The editor is waiting for the user, or has failed.
    "Question WarningMsg": (s["amber"], None),
    "ErrorMsg Error": (s["red"], None, "bold"),
    "SpellBad SpellCap SpellLocal SpellRare": (None, None, "undercurl", g["muted"]),
    "Statement PreProc": (c["keyword"], None),
    "String Character": (c["string"], None),
    "Function": (c["function"], None),
    "Constant Number Boolean Float SpecialChar": (c["number"], None),
    "Type Special Tag": (c["type"], None),
    "Identifier": (c["variable"], None),
    "Operator Delimiter": (g["text"], None),
    "Underlined": (g["muted"], None, "underline"),
    "Todo": (g["white"], None, "bold"),
    "Ignore": (g["muted"], None),
    "DiffAdd": (None, d["add"]),
    "DiffDelete": (g["muted"], d["delete"]),
    "DiffChange": (None, g["surface"]),
    "DiffText": (None, g["selection"], "bold,underline"),
    "Added Changed Removed": (g["text"], None),
    "ToolbarLine ToolbarButton": (g["text"], g["surface"]),
    "diffAdded": (g["text"], d["add"]),
    "diffRemoved": (g["text"], d["delete"]),
    "diffChanged": (g["text"], g["surface"]),
    "diffFile diffIndexLine diffLine diffSubname": (g["muted"], None),
    "markdownH1": (g["white"], H1, "bold"),
    "markdownH2": (g["white"], H2, "bold"),
    "markdownH3 markdownH4 markdownH5 markdownH6": (g["white"], None, "bold"),
    "markdownCode markdownCodeBlock": (c["type"], g["surface"]),
    "markdownUrl": (g["muted"], None, "underline"),
}
NVIM = {
    "FloatBorder": (g["dim"], g["surface"]),
    "FloatTitle": (g["white"], g["surface"], "bold"),
    "DiffTextAdd": (None, d["add_strong"]),
    "WinBar": (g["white"], g["surface"], "bold"),
    "WinBarNC": (g["text"], g["surface"]),
    "OkMsg": (g["text"], None),
    "GitSignsAdd GitSignsChange GitSignsDelete": (g["muted"], None),
    "DiagnosticError": (s["red"], None),
    "DiagnosticWarn": (s["amber"], None),
    "DiagnosticInfo DiagnosticHint DiagnosticOk DiagnosticUnnecessary DiagnosticDeprecated":
        (g["muted"], None),
    "DiagnosticUnderlineError": (None, None, "undercurl", s["red"]),
    "DiagnosticUnderlineWarn": (None, None, "undercurl", s["amber"]),
    "DiagnosticUnderlineInfo DiagnosticUnderlineHint DiagnosticUnderlineOk":
        (None, None, "underdotted", g["muted"]),
    "LspReferenceText LspReferenceRead LspReferenceWrite": (None, g["selection"]),
    "LspInlayHint LspCodeLens": (g["muted"], g["surface"]),
    "@variable @variable.parameter": (c["variable"], None),
    "@property @variable.member @punctuation": (g["text"], None),
    "@constructor": (c["type"], None),
    "@markup.heading": (g["white"], None, "bold"),
    "@markup.heading.1": (g["white"], H1, "bold"),
    "@markup.heading.2": (g["white"], H2, "bold"),
    "@markup.raw": (c["type"], g["surface"]),
    "@markup.link.url": (g["muted"], None, "underline"),
    "@markup.link": (g["text"], None, "underline"),
    "@diff.plus": (g["text"], d["add"]),
    "@diff.minus": (g["text"], d["delete"]),
    "@diff.delta": (g["text"], g["surface"]),
}
# The only groups that may use a state color.
STATE_GROUPS = {
    "amber": {"Question", "WarningMsg", "DiagnosticWarn", "DiagnosticUnderlineWarn"},
    "red": {"ErrorMsg", "Error", "DiagnosticError", "DiagnosticUnderlineError"},
}
GUI_ONLY = {"undercurl": "underline", "underdotted": "underline"}


def highlights(table):
    for names, spec in table.items():
        fg, bg, style, sp = (*spec, None, None, None)[:4]
        for name in names.split():
            yield name, fg, bg, style or "NONE", sp


def hi(row, indent=""):
    name, fg, bg, style, sp = row
    cterm = ",".join(GUI_ONLY.get(x, x) for x in style.split(","))
    return (f"{indent}hi {name} guifg={fg or 'NONE'} guibg={bg or 'NONE'} guisp={sp or 'NONE'} "
            f"gui={style} ctermfg={xterm(fg) if fg else 'NONE'} "
            f"ctermbg={xterm(bg) if bg else 'NONE'} cterm={cterm}")


def vim():
    rows = [f'" {NOTE}', "set background=dark", "hi clear",
            "if exists('syntax_on')", "  syntax reset", "endif",
            "let g:colors_name = 'darkboard'", ""]
    rows += [hi(r) for r in highlights(VIM)]
    rows += ["", "if has('nvim')"]
    rows += [hi(r, "  ") for r in highlights(NVIM)]
    rows += [f"  let g:terminal_color_{i} = '{x}'" for i, x in enumerate(ANSI)]
    rows += ["else", "  let g:terminal_ansi_colors = [" +
             ", ".join(f"'{x}'" for x in ANSI) + "]", "endif"]
    return "\n".join(rows) + "\n"


# --- checks -----------------------------------------------------------------
def check():
    bad, count, lowest = [], 0, {4.5: (99, ""), 3: (99, "")}

    def need(label, fg, bg, ratio):
        nonlocal count
        count += 1
        r = contrast(fg, bg)
        lowest[ratio] = min(lowest[ratio], (r, label))
        if r < ratio:
            bad.append(f"contrast {r:.2f} < {ratio}: {label}")

    bgs = {k: G[k] for k in ("ground", "surface", "selection")} | {f"diff {k}": v for k, v in D.items()}
    texts = {k: G[k] for k in ("muted", "text", "white")} | C
    for (tn, t), (bn, b) in itertools.product(texts.items(), bgs.items()):
        need(f"{tn} on {bn}", t, b, 4.5)
    for n, b in {**{f"pill {k}": v for k, v in PILL.items()}, "h1": H1, "h2": H2}.items():
        need(f"white on {n}", G["white"], b, 4.5)
    for n, x in S.items():
        need(f"{n} mark on its pill", x, PILL[n], 3)
        need(f"{n} mark on selection", x, G["selection"], 3)
        for b in ("ground", "surface"):
            need(f"{n} text on {b}", x, G[b], 4.5)
    for b in ("ground", "surface", "selection"):
        need(f"dim symbol on {b}", G["dim"], G[b], 3)
    for i, x in enumerate(ANSI):
        if i:  # 0 is conventionally a background
            need(f"ansi {i} on ground", x, G["ground"], 4.5)

    # Real pairs in the editor theme, not only palette pairs.
    symbols = set("NonText SpecialKey Whitespace EndOfBuffer FloatBorder".split())
    rules = {"VertSplit", "WinSeparator"}
    for name, fg, bg, _, sp in itertools.chain(highlights(VIM), highlights(NVIM)):
        if fg and name not in rules:
            need(f"vim {name}", fg, bg or G["ground"], 3 if name in symbols else 4.5)
        for state, hexa in S.items():
            if hexa in (fg, bg, sp) and name not in STATE_GROUPS[state]:
                bad.append(f"state color {state} leaks into {name}")
    tokens = json.loads(orca_theme())["tokens"]
    for name, value in tokens.items():
        if value in S.values():
            bad.append(f"state color leaks into Orca {name}")
        base = name[:-len("-foreground")]
        if name.endswith("-foreground") and base in tokens:
            need(f"orca {name}", value, tokens[base], 4.5)

    colors = vscode_colors()
    allowed = {S["red"]: VSCODE[S["red"]].split(), S["amber"]: VSCODE[S["amber"]].split()}
    vivid = min(map(chroma, S.values()))
    for name, value in colors.items():
        if len(value) == 7 and chroma(value) >= vivid and name not in allowed.get(value, ()) \
                and not name.startswith(("terminal.ansi", "charts.")):
            bad.append(f"VS Code {name} is as vivid as a state color")
        base = name[:-len("Foreground")]
        back = colors.get(base + "Background")
        if name.endswith("Foreground") and back and len(back) == len(value) == 7:
            need(f"VS Code {name}", value, back, 4.5)
    for name in """editorLineNumber.foreground editorCodeLens.foreground editorGhostText.foreground
                   editorError.foreground editorWarning.foreground textLink.foreground""".split():
        need(f"VS Code {name}", colors[name], G["ground"], 4.5)
    names = [n for block in VSCODE.values() for n in block.split()]
    bad += [f"VS Code {n} is listed twice" for n in sorted({n for n in names if names.count(n) > 1})]

    for option, (fg, bg, *_) in TMUX.items():
        if "border" not in option:
            need(f"tmux {option}", fg, bg or G["ground"], 3 if "scrollbars" in option else 4.5)
        if {fg, bg} & set(S.values()) and option not in TMUX_AMBER:
            bad.append(f"state color leaks into tmux {option}")

    t = btop_colors()
    for fg, bg in (("main_fg", "main_bg"), ("title", "main_bg"), ("hi_fg", "main_bg"),
                   ("inactive_fg", "main_bg"), ("graph_text", "main_bg"), ("proc_misc", "main_bg"),
                   ("selected_fg", "selected_bg"), ("followed_fg", "followed_bg"),
                   ("proc_banner_fg", "proc_pause_bg"), ("proc_banner_fg", "proc_follow_bg"),
                   ("proc_banner_fg", "proc_banner_bg")):
        need(f"btop {fg} on {bg}", t[fg], t[bg], 4.5)
    for name in [*BTOP_END, *BTOP_FLAT]:
        steps = btop_gradient(name)
        for i, x in enumerate(steps):  # btop also prints numbers in these colors
            need(f"btop {name} {i} %", x, t["main_bg"], 4.5)
        if any(chroma(x) > .006 for x in steps[:51]):
            bad.append(f"btop {name} is colored in its normal half")
        if any(oklab(x)[1] > .03 for x in steps):  # amber itself has a = .014
            bad.append(f"btop {name} turns red")
        if steps[100] != BTOP_END.get(name, G["muted"]):
            bad.append(f"btop {name} does not end in its state color")
    for name, x in t.items():
        if x in (S["red"], A["red"], PILL["red"]):
            bad.append(f"btop {name} is red")
        if x in S.values() and name[:-len("_end")] not in BTOP_END:
            bad.append(f"state color leaks into btop {name}")

    # Read the iTerm2 file back: same colors, every component present.
    preset = plistlib.loads((ROOT / "iterm2/Darkboard.itermcolors").read_bytes())
    for i, c in enumerate(ANSI):
        part = preset[f"Ansi {i} Color"]
        got = "#" + "".join(f"{round(part[f'{x} Component'] * 255):02x}" for x in ("Red", "Green", "Blue"))
        if got != c:
            bad.append(f"iTerm2 Ansi {i} is {got}, not {c}")

    for n, x in G.items():
        if chroma(x) > .006:
            bad.append(f"gray {n} is tinted")
    for n, x in C.items():
        if abs(oklab(x)[0] - .78) > .03 or abs(chroma(x) - .09) > .015:
            bad.append(f"code {n} is not L .78 / C .09")
        if chroma(x) >= min(map(chroma, S.values())):
            bad.append(f"code {n} is more vivid than a state color")

    for path, want in outputs().items():
        f = ROOT / path
        if not f.exists() or f.read_text(encoding="utf-8") != want:
            bad.append(f"drift: {path} (run python3 build.py)")
    for folder in {Path(x).parent for x in outputs()}:
        bad += [f"not generated: {x.relative_to(ROOT)}" for x in (ROOT / folder).glob("*")
                if x.relative_to(ROOT).as_posix() not in outputs()]
    for r, (v, label) in lowest.items():
        print(f"lowest of the {r}:1 pairs: {v:.2f} ({label})")
    print("\n".join(bad) if bad else f"ok: {count} contrast pairs, {len(outputs())} files in sync")
    return bool(bad)


def outputs():
    return {"colors/darkboard.vim": vim(), "ghostty/darkboard": ghostty(),
            "orca/theme.json": orca_theme(), "orca/terminal.json": orca_terminal(),
            "vscode/darkboard-color-theme.json": vscode_theme(),
            "iterm2/Darkboard.itermcolors": iterm2(), "tmux/darkboard.conf": tmux(),
            "btop/darkboard.theme": btop()}


def main():
    for value in re.findall(r'"(#.*?)"', json.dumps(P)):
        if not re.fullmatch(r"#[0-9a-f]{6}", value):
            sys.exit(f"palette.json: bad color {value}")
    if sys.argv[1:] == ["--check"]:
        sys.exit(check())
    if sys.argv[1:]:
        sys.exit(__doc__)
    for path, text in outputs().items():
        (ROOT / path).parent.mkdir(exist_ok=True)
        (ROOT / path).write_text(text, encoding="utf-8")
        print("wrote", path)


if __name__ == "__main__":
    main()
