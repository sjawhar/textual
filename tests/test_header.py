import asyncio

from textual.app import App
from textual.screen import Screen
from textual.widgets import Header, Static


async def test_screen_title_none_is_ignored():
    class MyScreen(Screen):
        def compose(self):
            yield Header()

    class MyApp(App):
        TITLE = "app title"

        def on_mount(self):
            self.push_screen(MyScreen())

    app = MyApp()
    async with app.run_test():
        assert app.screen.query_one("HeaderTitle", Static).content == "app title"


async def test_screen_title_overrides_app_title():
    class MyScreen(Screen):
        TITLE = "screen title"

        def compose(self):
            yield Header()

    class MyApp(App):
        TITLE = "app title"

        def on_mount(self):
            self.push_screen(MyScreen())

    app = MyApp()
    async with app.run_test():
        assert app.screen.query_one("HeaderTitle", Static).content == "screen title"


async def test_screen_title_reactive_updates_title():
    class MyScreen(Screen):
        TITLE = "screen title"

        def compose(self):
            yield Header()

    class MyApp(App):
        TITLE = "app title"

        def on_mount(self):
            self.push_screen(MyScreen())

    app = MyApp()
    async with app.run_test() as pilot:
        app.screen.title = "new screen title"
        await pilot.pause()
        assert app.screen.query_one("HeaderTitle", Static).content == "new screen title"


async def test_app_title_reactive_does_not_update_title_when_screen_title_is_set():
    class MyScreen(Screen):
        TITLE = "screen title"

        def compose(self):
            yield Header()

    class MyApp(App):
        TITLE = "app title"

        def on_mount(self):
            self.push_screen(MyScreen())

    app = MyApp()
    async with app.run_test() as pilot:
        app.title = "new app title"
        await pilot.pause()
        assert app.screen.query_one("HeaderTitle", Static).content == "screen title"


async def test_screen_sub_title_none_is_ignored():
    class MyScreen(Screen):
        def compose(self):
            yield Header()

    class MyApp(App):
        SUB_TITLE = "app sub-title"

        def on_mount(self):
            self.push_screen(MyScreen())

    app = MyApp()
    async with app.run_test():
        assert (
            app.screen.query_one("HeaderTitle", Static).content
            == "MyApp — app sub-title"
        )


async def test_screen_sub_title_overrides_app_sub_title():
    class MyScreen(Screen):
        SUB_TITLE = "screen sub-title"

        def compose(self):
            yield Header()

    class MyApp(App):
        SUB_TITLE = "app sub-title"

        def on_mount(self):
            self.push_screen(MyScreen())

    app = MyApp()
    async with app.run_test():
        assert (
            app.screen.query_one("HeaderTitle", Static).content
            == "MyApp — screen sub-title"
        )


async def test_screen_sub_title_reactive_updates_sub_title():
    class MyScreen(Screen):
        SUB_TITLE = "screen sub-title"

        def compose(self):
            yield Header()

    class MyApp(App):
        SUB_TITLE = "app sub-title"

        def on_mount(self):
            self.push_screen(MyScreen())

    app = MyApp()
    async with app.run_test() as pilot:
        app.screen.sub_title = "new screen sub-title"
        await pilot.pause()
        assert (
            app.screen.query_one("HeaderTitle", Static).content
            == "MyApp — new screen sub-title"
        )


async def test_header_cancel_during_app_compose_has_no_error():
    """Cancelling the app while it composes does not run the Header's title
    watcher after the Header's children are removed."""
    compose_held = asyncio.Event()

    class CancelDuringComposeApp(App):
        def compose(self):
            yield Header()

        async def _on_compose(self) -> None:
            await super()._on_compose()
            assert self.query_one(Header).is_mounted
            compose_held.set()
            await asyncio.Event().wait()

    app = CancelDuringComposeApp()
    task = asyncio.create_task(app.run_async(headless=True))
    await asyncio.wait_for(compose_held.wait(), timeout=10)
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass
    assert app._exception is None
