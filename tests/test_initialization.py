"""Real hook failures must escape speculative settings preview."""

from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from pixiu.base import EABase, EAInitializationError
from pixiu.tester import EATester

GOOD = """def PX_InitScriptSettings():
    return {'charts': {}, 'params': {}}
def PX_ValidScriptSettings(settings):
    return {'success': True}
"""


class Loader(EABase):
    def get_api(self):
        return SimpleNamespace(set_fun=lambda sg: sg.update({'__metaclass__': type, '__name__': 'initialization_test'}))


class InitializationTests(unittest.TestCase):
    def loader(self):
        return Loader(SimpleNamespace(identity="original"), {})

    def test_declared_init_hook_error_is_not_swallowed(self):
        script = GOOD.replace(
            "return {'charts': {}, 'params': {}}", "raise ValueError('init failure')"
        )
        for method in ["init_script_env", "get_script_init_settings", "parse_script"]:
            with self.subTest(method=method):
                loader = self.loader()
                original = loader.context
                with self.assertRaises(EAInitializationError) as caught:
                    getattr(loader, method)(script)
                self.assertEqual(caught.exception.hook, "PX_InitScriptSettings")
                self.assertIsInstance(caught.exception.__cause__, ValueError)
                self.assertIs(loader.context, original)

    def test_declared_validation_hook_error_is_not_swallowed(self):
        script = GOOD.replace(
            "return {'success': True}", "raise RuntimeError('validation failure')"
        )
        loader = self.loader()
        original = loader.context
        with self.assertRaises(EAInitializationError) as caught:
            loader.parse_script(script)
        self.assertEqual(caught.exception.hook, "PX_ValidScriptSettings")
        self.assertIsInstance(caught.exception.__cause__, RuntimeError)
        self.assertIs(loader.context, original)

    def test_speculative_market_error_does_not_hide_hook_error(self):
        script = GOOD.replace(
            "return {'charts': {}, 'params': {}}", "raise ValueError('init failure')"
        )
        script += "\nmissing_market_api()\n"
        with self.assertRaises(EAInitializationError):
            self.loader().parse_script(script)

    def test_speculative_market_error_preserves_valid_hooks(self):
        result = self.loader().parse_script(GOOD + "\nmissing_market_api()\n")
        self.assertEqual(result["script_settings"], {"charts": {}, "params": {}})

    def test_optional_hooks_for_engine_only_scripts(self):
        self.assertEqual(
            self.loader().parse_script("answer = 42")["script_settings"], {}
        )

    def test_invalid_declared_hook_signature_is_an_error_not_legacy_fallback(self):
        script = GOOD.replace(
            "def PX_ValidScriptSettings(settings):", "def PX_ValidScriptSettings():"
        )
        with self.assertRaises(EAInitializationError) as caught:
            self.loader().parse_script(script)
        self.assertIsInstance(caught.exception.__cause__, TypeError)

    def test_compile_failure_propagates_and_restores_context(self):
        loader = self.loader()
        original = loader.context
        with self.assertRaises(SyntaxError):
            loader.parse_script("def invalid(:")
        self.assertIs(loader.context, original)

    def test_tester_constructor_propagates_initialization_error(self):
        params = dict(
            script=GOOD.replace(
                "return {'charts': {}, 'params': {}}",
                "raise ValueError('init failure')",
            ),
            symbol="EURUSD",
            balance=10000,
            currency="USD",
        )
        with self.assertRaises(EAInitializationError):
            EATester(params)

    def test_final_effective_settings_validation_error_propagates(self):
        script = GOOD.replace(
            "return {'success': True}",
            "if settings['params'].get('bad'):\n        raise ValueError('bad override')\n    return {'success': True}",
        )
        with self.assertRaises(EAInitializationError):
            EATester(
                dict(
                    script=script,
                    symbol="EURUSD",
                    balance=10000,
                    script_settings={"params": {"bad": True}},
                    currency="USD",
                )
            )

    def test_loaded_library_init_and_validation_errors_propagate(self):
        with tempfile.TemporaryDirectory() as directory:
            library = Path(directory) / "library.py"

            class Tester(EATester):
                def lib_path(self, name, version):
                    return str(library)

            for old, new in [
                ("return {'charts': {}, 'params': {}}", "raise ValueError('lib init')"),
                ("return {'success': True}", "raise ValueError('lib validate')"),
            ]:
                with self.subTest(hook=old):
                    library.write_text(GOOD.replace(old, new))
                    with self.assertRaises(EAInitializationError):
                        Tester(
                            dict(
                                script='###[lib]=["Lib==1.0"]\n' + GOOD,
                                symbol="EURUSD",
                                balance=10000,
                                currency="USD",
                            )
                        )

    def test_rejected_settings_remain_a_structured_rejection(self):
        result = self.loader().parse_script(
            GOOD.replace("'success': True", "'success': False")
        )
        self.assertIs(result["valid_script_settings"]["success"], False)

    def test_explicit_library_is_available_to_late_settings_hooks(self):
        library = {'path': 'Library_V1.0', 'code': 'class Base:\n    pass\n'}
        script = "class Child(Base):\n    pass\n" + GOOD
        loader = self.loader()
        original = loader.context
        with patch('builtins.open', side_effect=AssertionError('No filesystem dependency resolution')), \
                patch.object(EABase, 'compile', wraps=EABase.compile) as compile_source:
            result = loader.parse_script(script, [library])
        self.assertEqual(result['script_settings'], {'charts': {}, 'params': {}})
        self.assertTrue(any(call.args == (library['code'], 'Library_V1.0') for call in compile_source.call_args_list))
        self.assertIs(loader.context, original)

    def test_injected_library_init_failure_restores_context(self):
        loader = self.loader()
        original = loader.context
        with self.assertRaisesRegex(ValueError, 'library failure'):
            loader.parse_script(GOOD, [{'path': 'Lib_V1', 'code': "raise ValueError('library failure')"}])
        self.assertIs(loader.context, original)

    def test_incompatible_library_is_rejected_before_any_library_executes(self):
        from pixiu.base import EACompatibilityError
        called = []
        loader = Loader(SimpleNamespace(), {'global_values': {'record': called.append}})
        libraries = [{'path': 'first', 'code': "record('first')"},
                     {'path': 'future', 'code': '###[requires_pixiu]=>=999.0\npass'}]
        with self.assertRaises(EACompatibilityError):
            loader.parse_script(GOOD, libraries)
        self.assertEqual(called, [])

    def test_tester_uses_frozen_library_for_preview_and_final_validation(self):
        library = {'path': 'Library_V1.0', 'code': 'class Base:\n    pass\n'}
        script = "class Child(Base):\n    pass\n" + GOOD.replace(
            "return {'charts': {}, 'params': {}}", "return {'charts': {}, 'params': {'enabled': False}}")
        tester = EATester(dict(script=script, script_libs=[library], symbol='EURUSD', balance=10000, currency='USD'))
        self.assertEqual(tester.context.script_settings['params'], {'enabled': False})
        self.assertEqual(tester.context.script_libs, [library])

    def test_frozen_library_validation_hook_cannot_be_skipped_after_override(self):
        library = {'path': 'Library_V1.0', 'code': 'class Base:\n    pass\n'}
        script = "class Child(Base):\n    pass\n" + GOOD.replace(
            "return {'success': True}",
            "if settings['params'].get('bad'):\n        raise ValueError('bad frozen override')\n    return {'success': True}")
        with self.assertRaises(EAInitializationError):
            EATester(dict(script=script, script_libs=[library], script_settings={'params': {'bad': True}},
                          symbol='EURUSD', balance=10000, currency='USD'))


if __name__ == "__main__":
    unittest.main()
