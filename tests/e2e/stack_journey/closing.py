calls = st.orchestrator_calls()
kinds = [c["kind"] for c in calls]
if compute == "orchestrator":
    check("the app never asked the orchestrator to destroy the container", "destroy" not in kinds, kinds)
    check("the app polled the container status and spawned/reused through the orchestrator",
          kinds.count("status") >= 3 and kinds.count("spawn") >= 1, kinds)
else:
    check(f"compute {compute}: no orchestrator was involved", not calls and "orchestrator" not in st.procs, list(st.procs))
    check(f"compute {compute}: the executor process " + ("was not started (the kernel ran here)" if compute == "local" else "was the one named in .env"),
          ("executor" not in st.procs) if compute == "local" else ("executor" in st.procs), list(st.procs))
page_errors = [l for l in logs if l.startswith(("[pageerror]", "[window.error]"))] + [f"[window.error] {e}" for e in errs]
check("no page errors during the whole walk", not page_errors, page_errors[:3])
http_errors = [l for l in logs if l.startswith("[http 5")]
check("no 5xx answers from the app during the walk", not http_errors, http_errors[:3])
print(f"  (the first run took {elapsed:.0f}s end to end; stack workdir {workdir})")
