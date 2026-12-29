from PySide6.QtWidgets import QMenuBar


class MenuBar(QMenuBar):
    """Menu bar with actions in separate menus."""

    def __init__(
        self,
        parent: QWidget,
        actions: ActionCollection,
        theme_menu: ThemeMenu,
        language_menu: LanguageMenu,
    ) -> None:
        super().__init__(parent)

        general_menu: QMenu = self.addMenu(self.tr("General"))
        self.addMenu(theme_menu)
        self.addMenu(language_menu)
        edit_menu: QMenu = self.addMenu(self.tr("Edit"))
        help_menu: QMenu = self.addMenu(self.tr("Help"))

        general_menu.addAction(actions.load_game)
        general_menu.addAction(actions.save_game)
        general_menu.addSeparator()
        general_menu.addAction(actions.load_engine)
        general_menu.addAction(actions.unload_engine)
        general_menu.addSeparator()
        general_menu.addAction(actions.quit)

        edit_menu.addAction(actions.settings)

        help_menu.addAction(actions.about)
