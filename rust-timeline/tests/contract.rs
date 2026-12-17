use rust_tbox::log::{Level, Record, Sink};
use rust_tbox::record;

#[derive(Default)]
struct Memory(Vec<(Level, String)>);

impl Sink for Memory {
    fn write(&mut self, r: Record<'_>) {
        self.0.push((r.level, r.message.to_string()));
    }
}

#[test]
fn positions_and_text() {
    let mut rows = Memory::default();
    record!(rows, "demo", positions_and_text, Info, "value={}", 7);
    assert_eq!(rows.0, [(Level::Info, "value=7".into())]);
    assert_eq!(
        [
            Level::Fatal,
            Level::Error,
            Level::Warn,
            Level::Info,
            Level::Debug,
            Level::Trace
        ]
        .map(|v| v as u8),
        [0, 1, 2, 3, 4, 5]
    );
}

#[test]
fn source_location() {
    struct Check(u32);
    impl Sink for Check {
        fn write(&mut self, r: Record<'_>) {
            assert_eq!(r.file, file!());
            assert_eq!(r.line, self.0);
            assert_eq!(r.function, "source_location");
            assert_eq!(r.module, Some("demo"));
            self.0 = 0;
        }
    }
    let mut check = Check(line!() + 1);
    record!(check, "demo", source_location, Info, "hello");
    assert_eq!(check.0, 0);
}

#[test]
fn filtered_arguments_are_not_evaluated() {
    let mut rows = Memory::default();
    let calls = std::cell::Cell::new(0u8);
    record!(
        rows,
        None,
        filtered_arguments_are_not_evaluated,
        Info,
        "keep"
    );
    record!(
        rows,
        None,
        filtered_arguments_are_not_evaluated,
        Debug,
        "{:?}",
        calls.set(calls.get() + 1)
    );
    record!(
        rows,
        None,
        filtered_arguments_are_not_evaluated,
        Trace,
        "{:?}",
        calls.set(calls.get() + 1)
    );
    let extra = u8::from(cfg!(feature = "debug-log")) + u8::from(cfg!(feature = "trace-log"));
    assert_eq!(calls.get(), extra);
    assert_eq!(rows.0.len(), 1 + usize::from(extra));
}

#[test]
fn trace_marker_follows_trace_feature_but_undo_is_always_a_warning() {
    let mut rows = Memory::default();
    rust_tbox::tag!(
        rows,
        None,
        trace_marker_follows_trace_feature_but_undo_is_always_a_warning
    );
    rust_tbox::undo!(
        rows,
        None,
        trace_marker_follows_trace_feature_but_undo_is_always_a_warning
    );
    if cfg!(feature = "trace-log") {
        assert_eq!(rows.0.remove(0), (Level::Trace, "==> Run Here <==".into()));
    }
    assert_eq!(rows.0, [(Level::Warn, "!!! Undo !!!".into())]);
}
