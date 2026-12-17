use rust_tbox::log::{Record, Sink};
use rust_tbox::record;

struct Console;

impl Sink for Console {
    fn write(&mut self, r: Record<'_>) {
        println!(
            "{}|{}|{}|{}|{}|{}",
            r.module.unwrap_or("<none>"),
            r.function,
            r.file,
            r.line,
            r.level as u8,
            r.message
        );
    }
}

fn relay() {
    record!(Console, "demo", relay, Info, "value={}", 7);
}

fn origin() {
    record!(Console, "demo", origin, Info, "value={}", 7);
    relay();
}

fn main() {
    match std::env::args().nth(1).as_deref() {
        Some("levels") => {
            record!(Console, "demo", main, Info, "info");
            record!(Console, "demo", main, Debug, "debug");
            record!(Console, "demo", main, Trace, "trace");
        }
        Some("unnamed") => record!(Console, None, main, Info, "info"),
        Some("marks") => {
            rust_tbox::tag!(Console, "demo", main);
            rust_tbox::undo!(Console, "demo", main);
        }
        _ => origin(),
    }
}
