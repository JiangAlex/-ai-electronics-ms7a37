"""Apply the fake-QA guard to the baton mode as well.

The guard was first added to the stage mode (run_stages). The baton mode
(qa_loop) still accepted any QA report whose result was "pass", so a QA
review produced by the fake agent could mark a baton as passed - exactly the
hole that let ms7a37-bom-parts-1 and ms7a37-ds-migrate-1 be reported as
finished with nothing but placeholder output.

The baton mode now refuses a fake QA report the same way the stage mode
does: the QA step is recorded as invalid, the baton is not marked as passed,
and the queue stops instead of pretending the work was reviewed.

A genuine QA report is untouched: it names the real checks it ran, so
qa_report_is_fake() returns False and nothing changes.
"""
from pathlib import Path

RQ = Path("/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/relay_queue.py")
src = RQ.read_text(encoding="utf-8")

OLD = """        reasons = [str(r) for r in rv.get("reasons", [])][:10]
        if rv["result"] == "pass":
            sb.update(qa="pass")
            st.save()
            notify(target, f"【佇列 {q['name']}】{b['id']} QA 檢驗通過（{report.name}）", args.dry_run)
            return True
        attempt += 1"""

NEW = """        reasons = [str(r) for r in rv.get("reasons", [])][:10]
        # a review produced by the fake agent is not a review: it must not
        # pass the baton, otherwise a placeholder output looks approved
        if qa_report_is_fake(report):
            sb.update(status="failed", qa="invalid",
                      note="QA 報告由假代理產生（FAKE_QA_PASS），不算檢驗通過")
            st.save()
            notify(target, f"【佇列 {q['name']}】{b['id']} QA 報告是假代理產生的，不算通過，佇列停止", args.dry_run)
            return False
        if rv["result"] == "pass":
            sb.update(qa="pass")
            st.save()
            notify(target, f"【佇列 {q['name']}】{b['id']} QA 檢驗通過（{report.name}）", args.dry_run)
            return True
        attempt += 1"""

assert src.count(OLD) == 1, f"anchor count={src.count(OLD)}"
src = src.replace(OLD, NEW)
print("ok: baton-mode fake QA guard")

compile(src, str(RQ), "exec")
print("SYNTAX OK")
RQ.write_text(src, encoding="utf-8")
print("written", len(src))
