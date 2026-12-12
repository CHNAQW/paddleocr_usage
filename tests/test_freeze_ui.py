import tempfile
import threading
import time
import tkinter as tk
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import app_updater
import literature_processing as lp
import literature_ui
import paddleocr_pdf_to_md_gui as application
import update_ui
from test_app_updater import pe_payload
from ui_i18n import set_language


class InterfaceResponsivenessTests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            raise unittest.SkipTest(str(exc))
        self.destroyed = False
        self.addCleanup(set_language, 'zh')
        self.addCleanup(self._destroy_root)
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.directory = Path(self.folder.name)
        self.load = patch.object(application, 'load_config', return_value=application.AppConfig(token=''))
        self.save = patch.object(application, 'save_config')
        self.info = patch.object(application.messagebox, 'showinfo')
        self.error = patch.object(application.messagebox, 'showerror')
        for patcher in (self.load, self.save, self.info, self.error):
            self.addCleanup(patcher.stop)
            started = patcher.start()
            if patcher is self.info:
                self.notice = started
        application.configure_unicode_ui_fonts(self.root)
        application.configure_design_language(self.root)
        self.app = application.PaddleOCRBatchGUI(self.root)
        self.c = self.app.literature
        for role, model in self.c.profiles.items():
            model.url.set('https://example.invalid/v1')
            model.key.set('fixture-key')
            model.model.set(role)
        self.root.update()

    def tearDown(self):
        self._destroy_root()

    def _destroy_root(self):
        if self.destroyed:
            return
        try:
            for timer in self.root.tk.call('after', 'info'):
                # Native ttk timers contain Tcl scripts, not Python callback
                # command names accepted by Tkinter's after_cancel cleanup.
                self.root.tk.call('after', 'cancel', timer)
        finally:
            try:
                self.root.destroy()
            finally:
                self.destroyed = True

    def pump(self, predicate, timeout=3):
        deadline = time.monotonic() + timeout
        while not predicate() and time.monotonic() < deadline:
            self.root.update()
            time.sleep(.005)
        self.assertTrue(predicate())

    def heartbeat(self):
        beats = []
        self.root.after(15, lambda: beats.append(True))
        self.pump(lambda: bool(beats), timeout=.5)

    def test_ocr_model_refresh_respects_selection_and_updates_submission(self):
        release = threading.Event()
        self.addCleanup(release.set)
        models = ["PaddleOCR-VL-1.10", "PaddleOCR-VL-1.8", "PP-StructureV3"]
        def fetch(_latest):
            release.wait(3)
            return models, "AI Studio"

        with patch.object(application, "fetch_ocr_models", side_effect=fetch) as request:
            self.app.fetch_ocr_models_btn.invoke()
            self.app.refresh_ocr_models()
            self.assertTrue(self.app.fetch_ocr_models_btn.instate(["disabled"]))
            self.app.model_combo.set("PP-StructureV3")
            self.app.model_combo.event_generate("<<ComboboxSelected>>")
            release.set()
            self.pump(lambda: "ocr_models" not in self.app.background_jobs)
            request.assert_called_once()
        self.assertFalse(self.app.follow_latest_var.get())
        self.assertEqual(self.app.config.model, "PP-StructureV3")
        self.assertEqual(list(self.app.model_combo.cget("values")), models)
        self.app.follow_latest_check.invoke()
        self.assertEqual(self.app.config.model, models[0])
        self.app.change_ui_language("en")
        self.assertEqual(self.app.follow_latest_check.cget("text"), "Use latest recommended model")
        with patch.object(application, "fetch_ocr_models", side_effect=RuntimeError("offline")):
            self.app.fetch_ocr_models_btn.invoke()
            self.pump(lambda: "ocr_models" not in self.app.background_jobs)
        self.assertFalse(self.app.fetch_ocr_models_btn.instate(["disabled"]))
        self.assertEqual(self.app.config.ocr_models, models)
        pdf = self.directory / "sample.pdf"
        pdf.write_bytes(b"%PDF-test")
        response = Mock(status_code=200)
        response.json.return_value = {"code": 0, "data": {"jobId": "fixture"}}
        with patch.object(application.requests, "post", return_value=response) as submit:
            application.submit_document_job_once(pdf, "sample-key", self.app.config.model,
                                                 "batch", application.DEFAULT_BASE_URL, 1)
        self.assertEqual(submit.call_args.kwargs["data"]["model"], models[0])

    def stage(self):
        exe = self.directory / 'old.exe'
        exe.write_bytes(pe_payload())
        archive = app_updater.build_package(exe, '27.1.1.1', self.directory)
        panel = self.app.updates
        panel.staged = app_updater.import_package(archive, application.APP_VERSION, cache=self.directory/'cache')
        panel.executable = exe
        return panel

    def test_install_handoff_does_not_block_tk_and_closes_only_after_acknowledgement(self):
        panel = self.stage()
        release = threading.Event()
        def handoff(*_, **_kwargs):
            release.wait(2)
        try:
            with patch.object(update_ui, 'launch_install', side_effect=handoff), \
                    patch.object(update_ui.messagebox, 'askyesno', return_value=True), patch.object(self.root, 'destroy') as close:
                started = time.monotonic()
                panel.install()
                self.assertLess(time.monotonic()-started, .2)
                self.heartbeat()
                close.assert_not_called()
                self.assertTrue(panel.handoff)
                release.set()
                self.pump(lambda: panel.installing)
                close.assert_called_once()
                self.assertTrue(panel.staged.payload.exists())
        finally:
            release.set()
            panel.installing = False
            panel.handoff = False

    def test_failed_handoff_restores_install_controls_and_keeps_app_running(self):
        panel = self.stage()
        with patch.object(update_ui, 'launch_install', side_effect=RuntimeError('startup failure')), \
                patch.object(update_ui.messagebox, 'askyesno', return_value=True):
            panel.install()
            self.pump(lambda: not panel.handoff)
        self.assertTrue(self.root.winfo_exists())
        self.assertIn('startup failure', panel.status.get())
        self.assertEqual(str(panel.install_button.cget('state')), 'normal')

    def test_pdf_scan_is_background_work_and_tk_keeps_receiving_events(self):
        release = threading.Event()
        self.app.input_var.set(str(self.directory))
        try:
            with patch.object(application, 'find_pdf_files', side_effect=lambda *_: release.wait(2) and []):
                started = time.monotonic()
                self.app.scan_pdfs()
                self.assertLess(time.monotonic()-started, .2)
                self.heartbeat()
                self.assertIn('pdf_scan', self.app.background_jobs)
                release.set()
                self.pump(lambda: not self.app.background_jobs)
        finally:
            release.set()

    def test_opening_a_slow_output_folder_keeps_the_interface_responsive(self):
        release, entered = threading.Event(), threading.Event()
        self.app.output_var.set(str(self.directory))
        def open_folder(_path):
            entered.set()
            release.wait(2)
        try:
            with patch.object(application.os, "startfile", side_effect=open_folder, create=True):
                self.app.open_output_dir()
                self.assertTrue(entered.wait(.5))
                self.heartbeat()
                self.assertIn("open_output", self.app.background_jobs)
                release.set()
                self.pump(lambda: "open_output" not in self.app.background_jobs)
            self.notice.assert_not_called()
        finally:
            release.set()

    def test_old_model_list_does_not_overwrite_a_new_service_configuration(self):
        release, entered = threading.Event(), threading.Event()
        self.app.llm_base_url_var.set("https://old.example.invalid/v1")
        self.app.llm_api_key_var.set("old-key")
        self.app.llm_model_var.set("old-model")
        def fetch(*_args, **_kwargs):
            entered.set()
            release.wait(2)
            return ["returned-old-model"]
        try:
            with patch.object(application, "fetch_openai_compatible_models", side_effect=fetch):
                self.app.fetch_llm_models()
                self.assertTrue(entered.wait(.5))
                self.app.llm_base_url_var.set("https://new.example.invalid/v1")
                self.app.llm_api_key_var.set("new-key")
                self.app.llm_model_var.set("new-model")
                release.set()
                self.pump(lambda: not self.app.model_fetch_thread.is_alive() and self.app.log_queue.empty())
            self.assertEqual(self.app.llm_model_var.get(), "new-model")
            self.assertNotIn("returned-old-model", self.app.llm_model_combo.cget("values"))
            self.assertEqual(str(self.app.fetch_models_btn.cget("state")), "normal")
            self.assertIn("已忽略旧请求", self.app.status_var.get())
        finally:
            release.set()

    def test_translation_scan_and_automatic_completion_do_not_block_or_prompt(self):
        source = self.directory/'paper.md'
        source.write_text('Paper', encoding='utf-8')
        self.c.input.set(str(self.directory))
        self.c.force_auto.set(True)
        release = threading.Event()
        def scan(*_, **_kwargs):
            release.wait(2)
            return [source]
        try:
            with patch.object(literature_ui, 'find_markdown_files', side_effect=scan), \
                    patch.object(self.c, 'process', return_value={'status':'target_language'}):
                self.c.start()
                self.heartbeat()
                self.assertTrue(self.c.thread.is_alive())
                release.set()
                self.pump(lambda: self.c.thread is None and self.c.events.empty())
                self.notice.assert_not_called()
        finally:
            release.set()

    def test_ocr_preparation_blocks_conflicting_translation_and_manual_review(self):
        self.app.background_jobs['pdf_prepare'] = object()
        self.assertTrue(self.c.busy())
        self.app.llm_api_key_var.set('fixture-key')
        self.app.llm_model_var.set('fixture-model')
        with patch.object(application.messagebox, 'showwarning') as notice, \
                patch.object(self.app, '_choose_markdown_files') as choose:
            self.c.start()
            self.app.manual_llm_check()
            choose.assert_not_called()
            self.assertEqual(notice.call_count, 2)
        self.assertIsNone(self.c.thread)
        self.app.background_jobs.clear()

    def test_stop_ocr_review_from_translation_page_during_response_cleanup(self):
        for name in ('first.pdf', 'second.pdf'):
            (self.directory / name).write_bytes(b'fixture')
        output = self.directory / 'ocr'
        self.app.input_var.set(str(self.directory))
        self.app.output_var.set(str(output))
        self.app.config.token = 'ocr-token'
        self.app.llm_review_var.set(True)
        self.app.llm_api_key_var.set('fixture-key')
        self.app.llm_model_var.set('fixture-model')
        entered, release, closed = (threading.Event() for _ in range(3))

        def close():
            entered.set()
            release.wait(5)
            closed.set()

        response = Mock(ok=True, close=close, headers={'Content-Type': 'application/json'})
        response.json.return_value = {'choices': [{'message': {'content': '{"has_problem": false}'}}]}
        markdown = 'Readable OCR text. ' * 160
        done = {'data': {'state': 'done', 'pageCount': 1, 'markdown': {'text': markdown}}}
        try:
            with patch.object(application, 'submit_document_job_with_retry',
                              return_value={'data': {'jobId': 'fixture-job'}}) as submit, \
                    patch.object(application, 'poll_job_with_retries', return_value=done), \
                    patch.object(application.requests.Session, 'post', return_value=response), \
                    patch.object(application.messagebox, 'askyesno', return_value=True):
                self.app.start_btn.invoke()
                self.pump(entered.is_set)
                response.json.assert_called_once()
                self.app.notebook.select(1)
                self.root.update()
                self.assertTrue(self.app.stop_btn.winfo_ismapped())
                worker = self.app.worker_thread
                self.app.stop_btn.invoke()
                worker.join(timeout=1)
                self.assertFalse(worker.is_alive())
                with patch.object(application.messagebox, 'showwarning') as warning, \
                        patch.object(self.app, '_choose_markdown_files') as choose:
                    self.app.manual_llm_check()
                    warning.assert_called_once()
                    choose.assert_not_called()
                self.pump(lambda: self.app.worker_thread is None and self.app.log_queue.empty(), timeout=1)
                self.assertFalse(closed.is_set())
                self.assertEqual(str(self.app.stop_btn.cget('state')), 'disabled')
                self.assertIn('已停止', self.app.status_var.get())
                self.assertIn(markdown.strip(), (output / 'first.md').read_text(encoding='utf-8'))
                self.assertFalse((output / 'first.llm-review.json').exists())
                submit.assert_called_once()
        finally:
            release.set()
            if self.app.worker_thread:
                self.app.worker_thread.join(timeout=1)
        self.assertTrue(closed.wait(1))
        self.assertFalse((output / 'first.llm-review.json').exists())

    def test_force_automatic_settings_are_shared_saved_bilingual_and_snapshotted(self):
        self.c.force_auto.set(True)
        self.assertTrue(self.c.proofreading.get())
        self.assertTrue(self.c.allow_arbiter_revision.get())
        self.assertEqual(self.c.arbitration.get(), '大模型裁决')
        snapshot = self.c.make_snapshot()
        self.assertTrue(self.c.config_data()['force_auto'])
        self.assertTrue(snapshot['options'].force_auto)
        self.assertTrue(self.c.quality_panel.automatic_button.instate(['selected']))
        self.assertTrue(self.c.quality_panel.arbitration_combo.instate(['disabled']))
        self.app.change_ui_language('en')
        self.root.update()
        self.assertEqual(self.c.quality_panel.automatic_button.cget('text'), 'Fully automatic (no manual decisions)')
        self.c.force_auto.set(False)
        self.assertTrue(snapshot['force_auto'])
        self.assertTrue(snapshot['options'].force_auto)

    def test_event_flood_and_one_invalid_event_do_not_kill_the_queue_pump(self):
        self.app.log_queue.put(('page_progress', ('malformed',)))
        for index in range(2000):
            self.app.log_queue.put(('status', str(index)))
        self.app._poll_log_queue()
        self.assertGreater(self.app.log_queue.qsize(), 1900)
        self.heartbeat()
        self.app.log_queue.put(('status', 'still alive'))
        self.pump(lambda: self.app.status_var.get()=='still alive', timeout=6)

    def test_large_logs_bound_tk_text_and_history_without_idle_reentry(self):
        huge = 'x' * 100000
        with patch.object(self.root, 'update_idletasks', side_effect=AssertionError('log must not reenter Tk')):
            self.app.log(huge)
        self.assertEqual(self.app.log_history[-1][1], huge)
        self.assertLess(len(self.app.log_text.get('1.0','end')), 20000)
        for index in range(1100):
            self.app.log(str(index)+'\nline\nline')
        self.assertLessEqual(len(self.app.log_history), 1000)
        self.assertLessEqual(int(self.app.log_text.index('end-1c').split('.')[0]), 2001)
        for _ in range(30):
            self.app.log(huge)
        self.assertLessEqual(len(self.app.log_text.get('1.0','end-1c')), 250000)
        self.app.refresh_log_language()
        self.assertLessEqual(len(self.app.log_text.get('1.0','end-1c')), 250000)
        self.heartbeat()

    def test_language_refresh_only_renders_visible_tail_of_retained_history(self):
        for index in range(140):
            self.app.log(str(index) + "x" * 14000)
        original = self.app.copyable_log_text()
        self.assertGreater(len(original), 1900000)
        with patch.object(self.app.log_text, "insert", wraps=self.app.log_text.insert) as insert:
            self.app.refresh_log_language()
        inserted = sum(len(call.args[1]) for call in insert.call_args_list)
        self.assertLess(inserted, 267000)
        self.assertLessEqual(len(self.app.log_text.get("1.0", "end-1c")), 250000)
        self.assertEqual(self.app.copyable_log_text(), original)
        self.heartbeat()

    def test_direct_event_pump_replaces_its_timer_and_close_cancels_it(self):
        original = self.app._log_poll_id
        self.app._poll_log_queue()
        timers = self.root.tk.call("after", "info")
        self.assertNotIn(original, timers)
        current = self.app._log_poll_id
        self.assertIn(current, timers)
        self.root.destroy()
        self.destroyed = True
        self.assertTrue(self.app.closed)
        self.assertIsNone(self.app._log_poll_id)
        self.assertFalse(self.app.run_background("closed", Mock(), Mock()))

    def test_update_handoff_blocks_local_tool_entry_points(self):
        self.app.updates.handoff = True
        with patch.object(self.app, "run_background") as work, \
                patch.object(application.filedialog, "askopenfilenames") as choose, \
                patch.object(self.app, "save_current_config") as save:
            for action in (self.app.scan_pdfs, self.app.manual_wordcount_check,
                           self.app.repair_json_to_md, self.app.fetch_llm_models,
                           self.app.test_llm_api, self.app.check_api_key):
                action()
            work.assert_not_called()
            choose.assert_not_called()
            save.assert_not_called()
        self.app.updates.handoff = False

    def test_github_table_inserts_in_batches_and_allows_interleaved_events(self):
        manual = self.app.workspace_layout.github_manual
        manual.candidates = [lp.UploadCandidate(self.directory/'x.md', f'paper-{i}.md','original','ready','hash') for i in range(2000)]
        manual.render(auto_select=True)
        self.assertLessEqual(len(manual.tree.get_children()), 100)
        self.heartbeat()
        self.pump(lambda: len(manual.tree.get_children())==2000)
        self.assertEqual(len(manual.tree.selection()), 2000)

    def test_closing_root_releases_a_worker_waiting_for_a_user_decision(self):
        finished = threading.Event()
        def work():
            try:
                self.c.decide({'source':'source','first':'draft','filename':'paper.md','problem':'check'})
            except lp.ProcessingCancelled:
                finished.set()
        worker = threading.Thread(target=work, daemon=True)
        worker.start()
        self.pump(lambda: not self.c.events.empty())
        self._destroy_root()
        self.assertTrue(finished.wait(.6))
        worker.join(timeout=.2)
        self.assertFalse(worker.is_alive())


if __name__ == '__main__':
    unittest.main()
