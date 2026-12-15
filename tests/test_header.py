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


async def test_header_startup_cancel_before_app_mount_has_no_header_error():
    import asyncio
    import textual.app
    import textual.events

    compose_held = asyncio.Event()
    app_mount_seen = False

    class CancelDuringComposeApp(App):
        def compose(self):
            yield Header()

        async def _on_compose(self) -> None:
            await super()._on_compose()
            header = self.query_one(Header)
            assert header.is_mounted
            header.query_one("HeaderTitle", Static)
            compose_held.set()
            async with asyncio.timeout(10):
                await asyncio.Event().wait()

        async def _dispatch_message(self, message) -> None:
            nonlocal app_mount_seen
            if isinstance(message, textual.events.Mount):
                app_mount_seen = True
            await super()._dispatch_message(message)

    app = CancelDuringComposeApp()
    task = asyncio.create_task(app.run_async(headless=True))
    await asyncio.wait_for(compose_held.wait(), timeout=10)
    assert not app_mount_seen
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass
    assert not app_mount_seen
    assert app._exception is None
    assert app.return_code in (None, 0)


async def test_header_live_missing_title_still_raises_no_matches():
    import pytest
    from textual.css.query import NoMatches

    class LiveHeaderApp(App):
        def compose(self):
            yield Header()

    app = LiveHeaderApp()
    with pytest.raises(NoMatches):
        async with app.run_test() as pilot:
            await pilot.pause()
            header = app.query_one(Header)
            await header.query_one("HeaderTitle", Static).remove()
            app.title = "live lookup must fail"
            await pilot.pause()
